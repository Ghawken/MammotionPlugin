import asyncio
from collections.abc import Awaitable, Callable
import json
import logging
import ssl
import time
from typing import Any
from urllib.parse import urlparse

import jwt as pyjwt
import paho.mqtt.client as mqtt
from paho.mqtt.properties import Properties
from paho.mqtt.reasoncodes import ReasonCode

from pymammotion import MammotionHTTP
from pymammotion.http.model.http import DeviceRecord, MQTTConnection, Response, UnauthorizedException
from pymammotion.utility.datatype_converter import DatatypeConverter

logger = logging.getLogger(__name__)

# Renew the broker JWT this long before its `exp` (upstream TokenManager uses 30 min).
_JWT_REFRESH_LEAD = 1800.0
# Assume this TTL when the JWT carries no usable `exp` (upstream default: 24h).
_JWT_DEFAULT_TTL = 86400.0
# Minimum spacing between credential refreshes triggered by broker auth rejections,
# so a broker that keeps refusing us can't drive a refresh storm against the API.
_AUTH_REFRESH_MIN_INTERVAL = 300.0
# CONNACK / DISCONNECT reason codes meaning "your credentials are no good":
# v3.1.1 4 bad user/password, 5 not authorised; v5 134 / 135 equivalents.
_AUTH_REJECT_CODES = (4, 5, 134, 135)


def _jwt_expiry(token: str | None) -> float:
    """Absolute expiry (unix seconds) of a JWT, falling back to a default TTL."""
    try:
        exp = pyjwt.decode(token or "", options={"verify_signature": False}).get("exp")
        if isinstance(exp, (int, float)) and exp > time.time():
            return float(exp)
    except Exception:
        pass
    return time.time() + _JWT_DEFAULT_TTL


class MammotionMQTT:
    """Mammotion MQTT Client."""

    converter = DatatypeConverter()

    def __init__(
        self, mqtt_connection: MQTTConnection, mammotion_http: MammotionHTTP, records: list[DeviceRecord]
    ) -> None:
        self.on_connected: Callable[[], Awaitable[None]] | None = None
        self.on_ready: Callable[[], Awaitable[None]] | None = None
        self.on_error: Callable[[str], Awaitable[None]] | None = None
        self.on_disconnected: Callable[[], Awaitable[None]] | None = None
        self.on_message: Callable[[str, bytes, str], Awaitable[None]] | None = None
        self.loop = asyncio.get_running_loop()
        self.mammotion_http = mammotion_http
        self.mqtt_connection = mqtt_connection
        self.records = records
        self.is_connected = False
        self.is_ready = False
        #: Wall-clock time of the last broker message — lets callers spot a stale link.
        self.last_message_at: float | None = None
        self._refresh_task: asyncio.Task | None = None
        self._refresh_lock = asyncio.Lock()
        self._last_auth_refresh = 0.0
        self.client = self._new_client(mqtt_connection)

    def _new_client(self, mqtt_connection: MQTTConnection) -> mqtt.Client:
        client = self.build(mqtt_connection)
        client.on_connect = self._on_connect
        client.on_message = self._on_message
        client.on_disconnect = self._on_disconnect
        return client

    # ------------------------------------------------------------------
    # Credential lifecycle
    #
    # The broker password is a JWT minted by /v1/mqtt/auth/jwt with a finite life
    # (~24h). paho's auto-reconnect keeps replaying the credentials it was built
    # with, so without renewal the link dies a day after login and then retries
    # a dead JWT forever while the plugin still shows "Connected". Renew ahead of
    # expiry, and on any broker auth rejection. A refresh can mint a new
    # client_id/username too, so the paho client is rebuilt, not just re-passworded.
    # ------------------------------------------------------------------

    def _cancel_pending_refresh(self) -> None:
        # Never cancel the task we're running in: a proactive refresh re-arms its
        # own successor from inside itself.
        task = self._refresh_task
        if task is not None and not task.done() and task is not asyncio.current_task():
            task.cancel()

    def _schedule_proactive_refresh(self) -> None:
        """(Re)arm the timer that renews credentials before the JWT expires. Loop thread only."""
        self._cancel_pending_refresh()
        delay = max(60.0, _jwt_expiry(self.mqtt_connection.jwt) - time.time() - _JWT_REFRESH_LEAD)
        logger.debug("MQTT JWT renewal scheduled in %.0fs", delay)

        async def _wait_then_refresh() -> None:
            await asyncio.sleep(delay)
            await self.refresh_credentials("JWT nearing expiry")

        self._refresh_task = self.loop.create_task(_wait_then_refresh())

    async def refresh_credentials(self, reason: str) -> bool:
        """Fetch fresh broker credentials and reconnect with them. True on success."""
        if self._refresh_lock.locked():
            return False
        async with self._refresh_lock:
            logger.info("Refreshing Mammotion MQTT credentials (%s)", reason)
            try:
                resp = await self.mammotion_http.get_mqtt_credentials()
            except Exception as ex:
                logger.warning("MQTT credential refresh failed: %s", ex)
                # Try again later rather than leaving the link to die at expiry.
                self._arm_retry(300.0)
                return False
            creds = self.mammotion_http.mqtt_credentials
            if getattr(resp, "code", 0) not in (0, 200) or not creds or not creds.jwt:
                logger.warning("MQTT credential refresh returned no credentials: %s", getattr(resp, "msg", resp))
                self._arm_retry(300.0)
                return False
            await self.loop.run_in_executor(None, self._swap_client, creds)
            self._schedule_proactive_refresh()
            return True

    def _arm_retry(self, delay: float) -> None:
        async def _retry() -> None:
            await asyncio.sleep(delay)
            await self.refresh_credentials("retry after failed refresh")

        self._cancel_pending_refresh()
        self._refresh_task = self.loop.create_task(_retry())

    def _swap_client(self, creds: MQTTConnection) -> None:
        """Tear down the current paho client and connect a new one. Runs in an executor."""
        old = self.client
        old.on_connect = None
        old.on_message = None
        old.on_disconnect = None
        try:
            old.disconnect()
        except Exception:
            pass
        try:
            old.loop_stop()
        except Exception:
            pass
        self.mqtt_connection = creds
        self.is_connected = False
        self.client = self._new_client(creds)
        self.connect_async()

    def _maybe_refresh_after_auth_reject(self, rc: ReasonCode, where: str) -> None:
        """Called from paho's network thread when the broker refuses our credentials."""
        value = getattr(rc, "value", rc)
        if value not in _AUTH_REJECT_CODES:
            return
        now = time.time()
        if now - self._last_auth_refresh < _AUTH_REFRESH_MIN_INTERVAL:
            logger.debug("MQTT auth rejected (%s rc=%s) — refresh suppressed (cooldown)", where, rc)
            return
        self._last_auth_refresh = now
        logger.warning("MQTT broker rejected credentials (%s rc=%s) — refreshing JWT", where, rc)
        asyncio.run_coroutine_threadsafe(self.refresh_credentials(f"broker auth rejection rc={rc}"), self.loop)

    def stop(self) -> None:
        """Cancel credential renewal (call on shutdown)."""
        if self._refresh_task is not None and not self._refresh_task.done():
            self.loop.call_soon_threadsafe(self._refresh_task.cancel)
        # client.on_subscribe = getattr(mqtt_service_obj, "on_subscribe", None)
        # client.on_publish = getattr(mqtt_service_obj, "on_publish", None)

    def __del__(self) -> None:
        if self.client.is_connected():
            for record in self.records:
                self.unsubscribe_all(record.product_key, record.device_name)
            self.client.disconnect()

    def connect_async(self) -> None:
        """Connect async to MQTT Server."""
        if not self.client.is_connected():
            logger.info("Connecting...")
            self.client.connect_async(host=self.client.host, port=self.client.port, keepalive=self.client.keepalive)
            self.client.loop_start()
            # connect_async is normally invoked via run_in_executor — hop to the loop.
            self.loop.call_soon_threadsafe(self._ensure_refresh_scheduled)

    def _ensure_refresh_scheduled(self) -> None:
        if self._refresh_task is None or self._refresh_task.done():
            self._schedule_proactive_refresh()

    def disconnect(self) -> None:
        """Disconnect from MQTT Server."""
        logger.info("Disconnecting...")
        self.client.disconnect()

    @staticmethod
    def build(mqtt_connection: MQTTConnection, keepalive: int = 60, timeout: int = 30) -> mqtt.Client:
        """get_jwt_response: object with attributes .client_id, .username, .jwt (password), .host (e.g. 'mqtts://broker:8883' or 'broker:1883' or 'broker').
        mqtt_service_obj: object that exposes callback methods (on_connect, on_message, on_disconnect, etc.)
        Returns: (client, connected_bool, rc)
        """
        host = mqtt_connection.host
        # Ensure urlparse can parse plain hosts
        parsed = urlparse(host if "://" in host else "tcp://" + host)
        scheme = parsed.scheme
        hostname = parsed.hostname
        port = parsed.port

        # decide TLS/ssl and default port
        use_ssl = scheme in ("mqtts", "ssl")
        if port is None:
            port = 8883 if use_ssl else 1883

        client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=mqtt_connection.client_id,
            clean_session=True,
            protocol=mqtt.MQTTv311,
        )

        client.username_pw_set(mqtt_connection.username, mqtt_connection.jwt)

        if use_ssl:
            # use system default CA certs; adjust tls_set() params if custom CA/client certs required
            client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
            client.tls_insecure_set(False)

        # automatic reconnect backoff
        client.reconnect_delay_set(min_delay=1, max_delay=120)

        # connect (synchronous connect attempt) and start background loop
        if hostname:
            client.host = hostname
            client.port = port
            client.keepalive = keepalive

        return client

    def _on_message(self, _client: mqtt.Client, _userdata: Any, message: mqtt.MQTTMessage) -> None:
        """Is called when message is received."""
        self.last_message_at = time.time()
        logger.debug("Message on topic %s", message.topic)
        logger.debug(message)

        if self.on_message is not None:
            iot_id = None
            # Parse the topic path to get product_key and device_name
            topic_parts = message.topic.split("/")
            if len(topic_parts) >= 4:
                product_key = topic_parts[2]
                device_name = topic_parts[3]

                # Filter records to find matching device
                filtered_records = [
                    record
                    for record in self.records
                    if record.product_key == product_key and record.device_name == device_name
                ]

                if filtered_records:
                    iot_id = filtered_records[0].iot_id
                    payload = json.loads(message.payload.decode("utf-8"))
                    payload["iot_id"] = iot_id
                    payload["product_key"] = product_key
                    payload["device_name"] = device_name
                    message.payload = json.dumps(payload).encode("utf-8")

            if iot_id:
                future = asyncio.run_coroutine_threadsafe(
                    self.on_message(message.topic, message.payload, iot_id), self.loop
                )
                asyncio.wrap_future(future, loop=self.loop)

    def _on_connect(
        self,
        _client: mqtt.Client,
        user_data: Any,
        session_flag: mqtt.ConnectFlags,
        rc: ReasonCode,
        properties: Properties | None,
    ) -> None:
        """Handle connection event and execute callback if set."""
        if getattr(rc, "is_failure", False):
            # paho reports a refused CONNACK here, not via on_disconnect. Treating it
            # as connected marked dead links healthy and subscribed into the void.
            self.is_connected = False
            logger.warning("MQTT connect refused: rc=%s", rc)
            self._maybe_refresh_after_auth_reject(rc, "connect")
            return
        self.is_connected = True
        for record in self.records:
            self.subscribe_all(record.product_key, record.device_name)
        if self.on_connected is not None:
            future = asyncio.run_coroutine_threadsafe(self.on_connected(), self.loop)
            asyncio.wrap_future(future, loop=self.loop)

        if self.on_ready:
            self.is_ready = True
            future = asyncio.run_coroutine_threadsafe(self.on_ready(), self.loop)
            asyncio.wrap_future(future, loop=self.loop)

        logger.debug("on_connect, session_flag:%s, rc:%s", session_flag, rc)

    def _on_disconnect(
        self,
        _client: mqtt.Client,
        user_data: Any | None,
        disconnect_flags: mqtt.DisconnectFlags,
        rc: ReasonCode,
        properties: Properties | None,
        **kwargs: Any,
    ) -> None:
        """Handle disconnection event and execute callback if set."""
        self.is_connected = False
        self._maybe_refresh_after_auth_reject(rc, "disconnect")
        if self.on_disconnected is not None:
            for record in self.records:
                self.unsubscribe_all(record.product_key, record.device_name)
            future = asyncio.run_coroutine_threadsafe(self.on_disconnected(), self.loop)
            asyncio.wrap_future(future, loop=self.loop)

        logger.debug("on_disconnect, rc:%s", rc)

    def subscribe_all(self, product_key: str, device_name: str) -> None:
        """Subscribe to all topics for the given device."""

        # "/sys/" + this.$productKey + "/" + this.$deviceName + "/thing/event/+/post"
        # "/sys/proto/" + this.$productKey + "/" + this.$deviceName + "/thing/event/+/post"
        # "/sys/" + this.$productKey + "/" + this.$deviceName + "/app/down/thing/status"
        self.client.subscribe(f"/sys/{product_key}/{device_name}/app/down/thing/status")
        self.client.subscribe(f"/sys/{product_key}/{device_name}/thing/event/+/post")
        self.client.subscribe(f"/sys/proto/{product_key}/{device_name}/thing/event/+/post")

    def unsubscribe_all(self, product_key: str, device_name: str) -> None:
        """Unsubscribe from all topics for the given device."""
        self.client.unsubscribe(f"/sys/{product_key}/{device_name}/app/down/thing/status")
        self.client.unsubscribe(f"/sys/{product_key}/{device_name}/thing/event/+/post")
        self.client.unsubscribe(f"/sys/proto/{product_key}/{device_name}/thing/event/+/post")

    async def send_cloud_command(self, iot_id: str, command: bytes) -> str:
        """Send command to cloud."""
        res: Response[dict] = await self.mammotion_http.mqtt_invoke(
            self.converter.printBase64Binary(command), "", iot_id
        )

        logger.debug("send_cloud_command: %s", res)

        if res.code == 500:
            return res.msg

        if res.code == 401:
            raise UnauthorizedException(res.msg)

        return str(res.data["result"])
