from dataclasses import dataclass

from mashumaro.mixins.orjson import DataClassORJSONMixin


@dataclass
class Camera(DataClassORJSONMixin):
    cameraId: int
    token: str


@dataclass
class StreamSubscriptionResponse(DataClassORJSONMixin):
    appid: str
    cameras: list[Camera]
    channelName: str
    token: str
    uid: int
    license: str | None = None
    availableTime: int | None = None
    # Agora channel encryption (synced with upstream pymammotion 0.12). When
    # openEncrypt is set the mower publishes AES_256_GCM2-encrypted media: `key` is
    # the secret used verbatim, `salt` is base64 and must be decoded to 32 bytes.
    # Before these fields existed they were silently dropped, so viewers joined
    # the encrypted channel keyless and rendered black video.
    openEncrypt: int = 0
    areaCode: str | None = None
    key: str | None = None
    salt: str | None = None


@dataclass
class VideoResourceResponse(DataClassORJSONMixin):
    id: str
    deviceId: str
    deviceName: str
    cycleType: int
    usageYearMonth: str
    totalTime: int
    availableTime: int
