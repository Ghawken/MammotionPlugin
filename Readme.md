#    Mammotion Indigo Plugin
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/><img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="20"/>

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Mammation.indigoPlugin/Resources/icon.png?raw=true" alt="Mammotion Icon" width="35%"/>

Indigo Domo plugin for Mammotion mowers featuring:
- Built‑in WebRTC (Agora) viewer served by the plugin
- On‑screen joystick controls (forward/back/left/right with speed)
- One‑click Dock command
- Start any task saved in the Mammotion app from an Indigo Action
- Fast status updates (≈5 s while mowing, seconds after any job command)
- Human‑readable device states designed for Control Pages, triggers, and conditions
- Simple, robust async server and logging setup

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/Webrtc.png?raw=true" alt="WebRTC Player" width="100%"/>

## Features

- Cloud connectivity via the Mammotion Python libraries
- WebRTC player page (frameless) with:
  - Play / Stop
  - Fullscreen (button or press “F”)
  - Optional camera switch (if multiple tracks are published)
  - Optional Joystick overlay with speed slider and safety timeout
  - Dock button (return_to_dock)
- Movement pulses:
  - Forward/Back send linear speed
  - Left/Right send angular speed
  - Safety auto‑stop on connection loss
- Indigo‑style logging (Event Log + rotating file log) and a small async HTTP server (aiohttp) running on the plugin’s asyncio loop
- Human‑friendly states (status text, camera/stream info, power/charging, GPS/position, etc.)

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/>

## Requirements 

- Indigo 2024.2 or newer (Python 3.x)
- Network access from your Indigo Server Mac to Mammotion cloud endpoints
- A Mammotion mower that publishes its camera stream to Agora

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 

## Installation

**Download the latest release:** https://github.com/Ghawken/MammotionPlugin/releases/latest

1. Download the latest release (or clone this repository).
2. Open the Mammation.indigoPlugin bundle to install into Indigo.
3. Enable the plugin in Indigo (Plugins menu).
4. Configure your Mammotion account details in the device or plugin configuration.

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 

## WebRTC Viewer

- Player URL:
  - http://YOUR‑INDIGO‑HOST:8787/webrtc/player
  - Auto‑show joystick: http://YOUR‑INDIGO‑HOST:8787/webrtc/player?joystick=1
- Endpoints (for reference):
  - POST /webrtc/start — join channel and fetch tokens
  - POST /webrtc/stop — leave channel and clear tokens
  - GET  /webrtc/tokens.json — current token bundle (debug)
  - GET  /webrtc/player — HTML player
  - POST /webrtc/move — one‑shot move {dir: up|down|left|right, speed: float}
  - POST /webrtc/move_hold — begin continuous move (server/client safety‑limited)
  - POST /webrtc/move_release — stop continuous move
  - POST /webrtc/dock — return_to_dock

- Player options: `?auto=0` (don't auto‑play), `?joystick=1`, `?sdk=4.24.9` (Agora SDK version; default pinned).
- The player shows a small health line (codec, frames received/decoded) to help diagnose a black picture.

Video codec note
- Current mower firmware publishes the camera as **H.265 (HEVC)**. Desktop browsers and current iOS/iPadOS (18+) play it.
- **iPadOS/iOS 17 and older** cannot decode H.265 over WebRTC, so the picture stays black there (the health line shows `codec? rx=0`). This is a device limitation; use a device on iOS 18+ or a desktop browser.

Notes
- Use the Joystick button to toggle overlay. Hold a direction for continuous motion (auto‑stops after ~10s or on release).
- Preferred camera and joystick speed persist in localStorage.

## Indigo Actions and Commands

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 


Movement (Action Group actions, each takes a speed float 0.1–1.0):
- Move Forward — sends move_forward(linear=speed)
- Move Back — sends move_back(linear=speed)
- Move Left — sends move_left(angular=speed)
- Move Right — sends move_right(angular=speed)

Dock:
- Return to Dock — sends return_to_dock
  - Also available as the Dock button in the WebRTC viewer.
- Leave Dock

Jobs / tasks:
- **Start Task (saved in app)** — choose any task/schedule saved in the Mammotion app (enabled or disabled) and run it now. If the list is incomplete, close and reopen the dialog after a few seconds while the plugin reads all tasks from the mower.
- Start Mowing (Advanced) — choose areas and mowing parameters
- Pause Mowing, Cancel Task
- Select Work Area — writes the chosen area to the area_name / zone_hash states
- Refresh Area List

Settings:
- Blade height, cutter speed mode, mowing speed, traversal / turning mode
- Rain detection, sidelight, manual light, night light (set and read)

After any job command the plugin restarts the mower's live status reports and polls quickly for a few minutes, so states change within seconds.

Stream control (from viewer page):
- Play — refresh subscription, join channel, return tokens
- Stop — leave channel, clear tokens

Tips
- Some mower firmwares ignore very low speeds; try 0.4–0.8 for testing.
- Movement pulses deliberately skip heavy sync/map refresh to keep the queue responsive.
- Movements are ignored by firmware in non‑interactive modes (docked/charging/locked).

## Device States (accessible in Indigo)

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 


Connection and Stream
- connected (bool)
- status_text (string)
- last_update (string)
- stream_status (string)
- stream_app_id (string)
- stream_channel (string)
- stream_uid (string)
- stream_expire (int)

Mower Status
- onOffState (bool)
- mowing (bool)
- docked (bool)
- charging (bool)
- error_text (string)
- model_name (string)
- fw_version (string)
- work_mode (string/enum)
- speed_mode (string/enum)
- state_summary (string)
- status_combined (string) — e.g. "Mowing Front Lawn, remaining 40%, battery 78%", "Returning to Dock", "Docked and Charging"
- progress_percent / progress_remaining (int)

Power / Blades
- battery_percent (number)
- blades_on (bool)
- blade_rpm (int)
- blade_height_mm (int)
- blade_mode (string)

Position / GPS (when available)
- pos_x (number)
- pos_y (number)
- pos_type (int)
- pos_level (int)
- toward (int)
- gps_lat (float)
- gps_lon (float)

Environment / Radio
- rain_detected (bool)
- wifi_rssi (int)
- satellites_total (int)
- satellites_l2 (int)

Zones / Areas
- zone_hash (int)
- area_name (string)

Notes
- State availability varies by model/firmware and connection mode.


## Security

<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 


The viewer is served over plain HTTP for LAN use. If exposing externally, use an authenticated reverse proxy with TLS.

## Troubleshooting

- Tokens but no video: Press Play, wait up to ~15s for a publisher. Try Stop then Play.
- Movement logs but no motion:
  - Try a higher speed (0.6–0.8).
  - Ensure the mower isn’t docked/locked/returning.
  - Confirm forward/back use linear and left/right use angular (this plugin does).
- Connection loss: Movement auto‑stops. Press Play to reconnect.
- Black video on an older iPad/iPhone (iOS 17 or earlier): the mower streams H.265, which these devices can't play over WebRTC — see the video codec note above.
- Account locked / "account deactivated" (Mammotion code 40212): too many failed logins. The plugin backs off for an hour; check your password in the Mammotion app first.
- The plugin keeps the cloud connection alive by itself (token refresh and MQTT watchdog); no restart should be needed after long uptimes.

## Recent changes

- **2025.1.163** — Much faster status updates after job commands and while mowing; docked detection while charging.
- **2025.1.162** — All saved tasks now appear in Start Task (tasks were dropped while the map was loading).
- **2025.1.161** — New Start Task action; fixed empty Select Work Area menu.
- **2025.1.155–160** — Connection persistence (MQTT credential refresh, watchdog), WebRTC player robustness and diagnostics, Agora SDK pinned.
- **2025.1.154** — Commands work on mowers migrated to Mammotion MQTT (fixes error 29004 "device is unbind").

## Credits

- Many thanks to the authors and maintainers of the Mammotion Python libraries used by this plugin.

## License

MIT (see LICENSE)
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
<img src="https://raw.githubusercontent.com/Ghawken/MammotionPlugin/refs/heads/main/Images/icon_mowing_1.png?raw=true" width="50"/> 
