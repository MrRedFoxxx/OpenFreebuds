<div align="center">
<img src="docs/logo.png" width="192px" alt="" />
<h1>OpenFreebuds <small>(fork)</small></h1>
<p>Desktop application to manage HUAWEI/Honor wireless headphones<br/>
with a richer connect popup and support for newer models</p>
<p>
<img src="https://img.shields.io/github/v/release/MrRedFoxxx/OpenFreebuds" alt="Fork release"/>
<img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="License"/>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml">
<img src="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml/badge.svg" alt="Build status"/>
</a>
</p>
<p>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/releases"><b>💿 Download</b></a>
| <a href="https://github.com/melianmiko/OpenFreebuds"><b>Original project</b></a>
</p>
<p>
<a href="./README.ru.md">🇷🇺 Русский</a> | <b>🇬🇧 English</b> | <a href="./README_zh-CN.md">🇨🇳 中文</a>
</p>
</div>

## What is this

This is a **personal fork** of the wonderful
[OpenFreebuds](https://github.com/melianmiko/OpenFreebuds) application by
[MelianMiko](https://mmk.pw/en/).

- **Based on:** upstream release **0.18.1** (source at that tag);
- **Original author:** MelianMiko — all credit for the main application,
  the Bluetooth protocol implementation, drivers and UI belongs to them;
- **License:** GPL-3.0, same as upstream;
- **Status:** personal/experimental fork. This is not an official OpenFreebuds
  release, upstream does not support it, and fork bugs are mine.

The fork keeps all upstream features and adds what is described below, mostly
around the connect popup and FreeBuds Pro 5.

## What's added in this fork

### 1. Connect popup with real HUAWEI animations

When headphones connect, the app can show a popup with the real device render
from HUAWEI's resources — animated and in the colour of your earbuds.

- **39 animations** for 10 models / all colourways (FreeBuds Pro 5 / 4 / 3 / 2 / Pro,
  FreeBuds 6i / 3, FreeBuds Studio, FreeLace Pro 2, FreeClip 2) plus
  **67 static renders** for models without video in HUAWEI's resources.
- **Three appearances** (Settings → Interface → *Connect popup*):
  - **OpenFreebuds style** — the original battery-only popup, no picture;
  - **HUAWEI style** — a big card like in the HUAWEI Audio mobile app:
    device render and battery indicators under each object;
  - **Dynamic Island** — a black "pill" at the top edge of the screen;
- Popup position: **bottom** or **top** of the screen;
- Colourway is detected automatically from the device-info TLV;
- All animations are WebP at 30 fps, played via `QMovie`;

> **The animations are not distributed with this repository** — they are
> HUAWEI media protected by copyright. Generate them locally from HUAWEI's
> public CDN: `python scripts/fetch_popup_clips.py --all` (see below). The app
> works without them too — the card simply shows no device render.

### 2. Extra FreeBuds Pro 5 features

- **Pinch gestures:** one / two / three pinches, in-call variants, and
  press-and-hold with separate actions for the left and right earbud;
- **Triple tap**;
- **"AI key" long-press actions:** noise control cycle, voice assistant,
  quick audio (`0x2B 0x92 / 0x93` and `0x2B 0x16`, verified on a live device);
- **Fixed equalizer presets:** Bass, Balanced, Voice, Classical
  (previously some ids were mapped incorrectly);
- Protocol details — in
  [docs/devices/HUAWEI_FreeBuds_Pro_5.md](./docs/devices/HUAWEI_FreeBuds_Pro_5.md).


### 3. Windows and driver fixes

- Removed the duplicate `StateInEar` handler in the FreeBuds Pro driver;

### 4. Tools to rebuild the assets

The popup art is not hand-made — everything can be rebuilt from HUAWEI's
public CDN:

| Script | Purpose |
| --- | --- |
| `scripts/fetch_popup_clips.py` | download packs of all colourways, find content bounds, convert to WebP |
| `scripts/video_to_webp.py` | crop, cut out the background and convert a single MP4 to animated WebP |
| `scripts/lottie_to_webp.py` | render Lottie JSON into animated WebP |

```bash
# all models, all colourways (needs ffmpeg, Pillow, numpy)
python scripts/fetch_popup_clips.py --all --jobs 8
```

## Features inherited from upstream

- Dynamic tray icon: current noise control mode and battery level;
- Tray menu with battery levels and noise control settings;
- Separate numeric icons for the left earbud, right earbud and case;
- Device settings dialog: equalizer, gestures, auto-pause, dual connect,
  low-latency mode, voice prompt language, sound quality;
- Built-in HTTP server for remote control and scripting;
- Global hotkeys (Windows and Xorg-Linux).

![Settings preview](docs/preview_1.png)

## Device compatibility

Same as upstream 0.18.1. The exact feature list is on the device pages;
if your model is not listed, try a profile of a similar one.

- [HUAWEI FreeBuds 3](./docs/devices/HUAWEI_FreeBuds_3.md)
- [HUAWEI FreeBuds 4i](./docs/devices/HUAWEI_FreeBuds_4i.md)
  - **HONOR Earbuds 2 / 2 SE / 2 Lite** — is the same
- [HUAWEI FreeBuds 5i](./docs/devices/HUAWEI_FreeBuds_5i.md)
- [HUAWEI FreeBuds 6i](./docs/devices/HUAWEI_FreeBuds_6i.md)
- [HUAWEI FreeBuds Pro](./docs/devices/HUAWEI_FreeBuds_Pro.md)
- [HUAWEI FreeBuds Pro 2](./docs/devices/HUAWEI_FreeBuds_Pro_2.md)
- [HUAWEI FreeBuds Pro 3](./docs/devices/HUAWEI_FreeBuds_Pro_3.md)
  - **HUAWEI FreeBuds Pro 4** — is the same
- [HUAWEI FreeBuds Pro 5](./docs/devices/HUAWEI_FreeBuds_Pro_5.md)
- [HUAWEI FreeBuds SE](./docs/devices/HUAWEI_FreeBuds_SE.md)
- [HUAWEI FreeBuds SE 2](./docs/devices/HUAWEI_FreeBuds_SE_2.md)
- [HUAWEI FreeBuds SE 4 ANC](./docs/devices/HUAWEI_FreeBuds_SE_4.md)
- [HUAWEI FreeBuds Studio](./docs/devices/HUAWEI_FreeBuds_Studio.md)
- [HUAWEI FreeClip](./docs/devices/HUAWEI_FreeClip.md)
- [HUAWEI FreeClip 2](./docs/devices/HUAWEI_FreeClip_2.md)
- [HUAWEI FreeLace Pro](./docs/devices/HUAWEI_FreeLace_Pro.md)
- [HUAWEI FreeLace Pro 2](./docs/devices/HUAWEI_FreeLace_Pro_2.md)

## Download and installation

Built in this fork, available on the releases page:

| File | Description |
| --- | --- |
| `openfreebuds_<version>_x86_64_windows.exe` | Windows x86_64 installer (administrator rights required) |
| `openfreebuds_<version>_x86_64_windows_portable.exe` | Windows x86_64 portable version, no installation needed |
| `openfreebuds-<version>-py3-none-any.whl` | wheel for `pip install`, any OS |
| `openfreebuds-<version>.tar.gz` | source archive |

The repository sources **do not contain HUAWEI media**. Release archives built
by the fork owner may include the popup animations if they generated them
locally; whoever builds and publishes a build is responsible for it.

## Building from sources

The standard upstream instructions work:

1. Install Python 3.13+, [PDM](https://pdm-project.org/en/latest/) and
   [Just](https://github.com/casey/just);
2. `pdm install`;
3. `just start` — run, `just win32` — build the Windows installer and portable.

Fork notes:

- The popup animations **are not in the repository** (they are HUAWEI media).
  Before building a release with animations, generate them:
  `python scripts/fetch_popup_clips.py --all --jobs 8` (requires `ffmpeg` in
  PATH, `Pillow`, `numpy`). The app builds and runs without them too;
- The fork was also built in a plain virtual environment:
  `python -m venv .venv`, install dependencies, then
  `python -m pip install pyinstaller`, then
  `pyinstaller scripts/windows/openfreebuds_portable.spec` (portable) or
  `pyinstaller scripts/windows/openfreebuds.spec` + `makensis` for the installer;
- Tests: `python -m pytest openfreebuds/test openfreebuds/driver/huawei/test openfreebuds_qt/tray/test_battery.py`.

## License and credits

- The application is distributed under **GPL-3.0**, see [LICENSE](./LICENSE).
  The fork keeps the same license as upstream.
- **Original project:** <https://github.com/melianmiko/OpenFreebuds>,
  author MelianMiko. If you like the app — support the original author.
- **Fork author:** [MrRedFoxxx](https://github.com/MrRedFoxxx).

### Reuse of the fork changes

The fork author **does not claim** any additional rights on the changes made
here. MelianMiko (the original author) — and anyone else — may use, copy,
modify, merge, publish and distribute any part of this fork under the terms of
GPL-3.0 without separate permission. Attribution is appreciated but not
required beyond what the license says.
