<div align="center">
<img src="docs/logo.png" width="192px" alt="" />
<h1>OpenFreebuds <small>(fork)</small></h1>
<p>Desktop application to manage wireless headphones from HUAWEI/Honor<br/>
with a richer connect popup and extra support for newer models</p>
<p>
<img src="https://img.shields.io/github/v/release/MrRedFoxxx/OpenFreebuds" alt="Fork release"/>
<img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="License"/>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml">
<img src="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml/badge.svg" alt="Build status"/>
</a>
</p>
<p>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/releases"><b>💿 Download binaries</b></a>
| <a href="https://github.com/melianmiko/OpenFreebuds"><b>Upstream project</b></a>
</p>
<p>
<b>🇬🇧 English</b> | <a href="./README.ru.md">🇷🇺 Русский</a>
</p>
</div>

## What is this

This is a **personal fork** of the excellent
[OpenFreebuds](https://github.com/melianmiko/OpenFreebuds) desktop app by
[MelianMiko](https://mmk.pw/en/).

- **Based on:** upstream release **0.18.1** (source at that tag);
- **Original author:** MelianMiko — all credit for the core application,
  Bluetooth protocol implementation, drivers and UI belongs to them;
- **License:** GPL-3.0, same as upstream;
- **Status:** personal/experimental. It is not an official OpenFreebuds release,
  upstream does not support it, bugs in the fork are mine.

The fork keeps the whole upstream feature set and adds the things below,
mostly around the "device connected" experience and FreeBuds Pro 5.

## Fork additions

### 1. Connect popup with real HUAWEI product animations

When headphones connect, the app can show a popup with the actual product
render from HUAWEI's own resources, animated, in the colourway of your device.

- **39 animation clips** for 10 models / all colourways (FreeBuds Pro 5 / 4 / 3 / 2 / Pro,
  FreeBuds 6i / 3, FreeBuds Studio, FreeLace Pro 2, FreeClip 2), plus
  **67 static renders** for models without a video in HUAWEI's resources.
- **Three appearances** (Settings → Interface → *Connect popup card*):
  - **OpenFreebuds style** — the original battery-only popup, no product image;
  - **HUAWEI style** — the big card from the HUAWEI Audio mobile app: product
    render with charging-case and earbud battery gauges under each object;
  - **Dynamic Island** — a black notch-shaped pill attached to the top edge of
    the screen (shape copied from the mock-up, screen corners are transparent);
- Popup position: **bottom** or **top** of the screen;
- Colourway is detected automatically from the device-info TLV `0x19`
  (submodel id), e.g. FreeBuds Pro 5: `01` white, `07` purple, `0e` dark,
  `14` special, `17` rose-gold. If a device does not report it, the card falls
  back to any available render of the model instead of showing nothing;
- All animations are 30 fps WebP, played with `QMovie`; the card stays on screen
  for exactly one full loop instead of a fixed timeout;
- The legacy low-battery popup is suppressed for 20 s after the connect popup
  so the two do not appear one after another.

> **The animation assets are not distributed with this repository.** They are
> HUAWEI's copyrighted media. Generate them locally from HUAWEI's public CDN with
> `python scripts/fetch_popup_clips.py --all` (see below). Without them the app
> still works — the card simply shows no product render.

### 2. FreeBuds Pro 5 extras

- **Pinch (light press) gestures:** press once / twice / three times,
  press once / twice during a call, and press-and-hold with separate actions
  for left and right earbud;
- **Triple tap** actions;
- **"AI key" long-press actions:** noise control cycle, voice assistant,
  quick audio (`0x2B 0x92 / 0x93` and `0x2B 0x16`, verified on a live device);
- **Corrected equalizer presets:** Bass, Balanced, Voice, Classical
  (previously some ids were mapped to wrong labels);
- Protocol details are documented in
  [docs/devices/HUAWEI_FreeBuds_Pro_5.md](./docs/devices/HUAWEI_FreeBuds_Pro_5.md).

### 3. Battery display fixes

- HUAWEI-style card draws **three fixed slots**: under the left earbud, under
  the right earbud and under the charging case. Slots are measured from the
  render, never shifted, and only levels actually reported by the device are
  drawn (a missing value just leaves its slot empty);
- non-TWS devices (Studio, FreeLace) get a single centred gauge — they only
  report an aggregate battery level;
- all gauges are the same size, battery icon above the percentage.

### 4. Windows / driver fixes

- Bluetooth addresses are normalised (WinRT sometimes reports `(aa:bb:…)`,
  older configs could store braces) — this used to break driver startup;
- Bluetooth Command Line Tools are looked up in
  `%LOCALAPPDATA%\openfreebuds\tools\bin` in addition to the system location,
  so the portable build can connect/disconnect devices without a system-wide
  installation;
- fixed a duplicate `StateInEar` handler in the FreeBuds Pro driver;
- fixed model-name → asset matching (`FreeLace Pro 2` used to be resolved as
  `FreeBuds Pro 2`, HONOR Earbuds 2/2 SE/2 Lite now map to FreeBuds 4i art).

### 5. Tools for regenerating the assets

The popup art is not hand-made; everything can be regenerated from HUAWEI's
public CDN:

| Script | Purpose |
| --- | --- |
| `scripts/fetch_popup_clips.py` | download every colourway pack, measure the content box, convert clips to WebP |
| `scripts/video_to_webp.py` | crop, chroma-key and convert a single MP4 to animated WebP |
| `scripts/lottie_to_webp.py` | render Lottie JSON into animated WebP |

```bash
# all models, all colourways (requires ffmpeg, Pillow, numpy)
python scripts/fetch_popup_clips.py --all --jobs 8
```

## Features inherited from upstream

- Dynamic tray icon with current noise control mode and battery level;
- Tray menu with battery levels and noise control;
- Optional numeric tray icons for left earbud, right earbud and case;
- Device settings dialog: equalizer, gestures, auto-pause, dual connect,
  low-latency mode, voice language, sound quality;
- Built-in HTTP server for remote control and scripting;
- Global hotkeys (Windows and Xorg-Linux).

![Settings preview](docs/preview_1.png)

## Device compatibility

Same as upstream 0.18.1. See the per-device pages for the exact feature list;
if your model is not listed, try a profile of a similar one.

- [HUAWEI FreeBuds 3](./docs/devices/HUAWEI_FreeBuds_3.md)
- [HUAWEI FreeBuds 4i](./docs/devices/HUAWEI_FreeBuds_4i.md)
  - **HONOR Earbuds 2 / 2 SE / 2 Lite** is same
- [HUAWEI FreeBuds 5i](./docs/devices/HUAWEI_FreeBuds_5i.md)
- [HUAWEI FreeBuds 6i](./docs/devices/HUAWEI_FreeBuds_6i.md)
- [HUAWEI FreeBuds Pro](./docs/devices/HUAWEI_FreeBuds_Pro.md)
- [HUAWEI FreeBuds Pro 2](./docs/devices/HUAWEI_FreeBuds_Pro_2.md)
- [HUAWEI FreeBuds Pro 3](./docs/devices/HUAWEI_FreeBuds_Pro_3.md)
  - **HUAWEI FreeBuds Pro 4** is same
- [HUAWEI FreeBuds Pro 5](./docs/devices/HUAWEI_FreeBuds_Pro_5.md)
- [HUAWEI FreeBuds SE](./docs/devices/HUAWEI_FreeBuds_SE.md)
- [HUAWEI FreeBuds SE 2](./docs/devices/HUAWEI_FreeBuds_SE_2.md)
- [HUAWEI FreeBuds SE 4 ANC](./docs/devices/HUAWEI_FreeBuds_SE_4.md)
- [HUAWEI FreeBuds Studio](./docs/devices/HUAWEI_FreeBuds_Studio.md)
- [HUAWEI FreeClip](./docs/devices/HUAWEI_FreeClip.md)
- [HUAWEI FreeClip 2](./docs/devices/HUAWEI_FreeClip_2.md)
- [HUAWEI FreeLace Pro](./docs/devices/HUAWEI_FreeLace_Pro.md)
- [HUAWEI FreeLace Pro 2](./docs/devices/HUAWEI_FreeLace_Pro_2.md)

Notes specific to this fork:

- **FreeBuds Pro 5** has the extra pinch/triple-tap/AI-key support described above;
- **FreeBuds 3** popup art is dark on dark, so the card looks low-contrast —
  known cosmetic issue;
- **FreeClip (1st generation)** has no popup art yet (only FreeClip 2 assets are
  included), so its card shows no product image.

## Download & install

Built by this fork, available on the fork's releases page:

| File | Description |
| --- | --- |
| `openfreebuds_<version>_x86_64_windows.exe` | Windows x86_64 installer (requires administrator) |
| `openfreebuds_<version>_x86_64_windows_portable.exe` | Windows x86_64 portable, no installation needed |
| `openfreebuds-<version>-py3-none-any.whl` | Python wheel (`pip install`), any OS |
| `openfreebuds-<version>.tar.gz` | Source distribution |

The source repository does not contain HUAWEI media. Release archives built by
the fork owner may include the popup animations if they generated them locally;
that is the responsibility of whoever builds and publishes them.

Ready-to-paste release description:
[docs/RELEASE_NOTES.md](./docs/RELEASE_NOTES.md).

Not built by this fork (upstream builds them in CI on Linux/ARM runners):
aarch64 Windows binaries, `.deb`/`.rpm`/Flatpak packages. Linux users can try the
wheel, but this fork has not tested the Linux build.

The upstream download page (installers, Flatpak, APT/DNF/AUR) is still valid for
the original app: <https://mmk.pw/en/openfreebuds/download/>

## Build from sources

Standard upstream instructions still work:

1. Install Python 3.13+, [PDM](https://pdm-project.org/en/latest/) and
   [Just](https://github.com/casey/just);
2. `pdm install`;
3. `just start` to run, `just win32` to build Windows installer + portable.

Notes for this fork:

- Popup assets are **not committed** (they are HUAWEI's media, see the note in
  "Fork additions"). Generate them before building a release with animations:
  `python scripts/fetch_popup_clips.py --all --jobs 8` (needs `ffmpeg` on PATH,
  `Pillow`, `numpy`). The app builds and runs without them;
- This fork was also built with a plain virtual environment:
  `python -m venv .venv && .venv\Scripts\pip install -r` deps, then
  `python -m pip install pyinstaller`, then
  `pyinstaller scripts/windows/openfreebuds_portable.spec` (portable) or
  `pyinstaller scripts/windows/openfreebuds.spec` + `makensis` for the installer;
- Tests: `python -m pytest openfreebuds/test openfreebuds/driver/huawei/test openfreebuds_qt/tray/test_battery.py`.

## License and credits

- The application is licensed under **GPL-3.0**, see [LICENSE](./LICENSE).
  The fork keeps the same license as upstream.
- **Original project:** <https://github.com/melianmiko/OpenFreebuds> by
  MelianMiko. If you like this app, support the original author.
- **Fork author:** [MrRedFoxxx](https://github.com/MrRedFoxxx).

### Reuse of this fork's changes

The fork author does **not** claim any additional rights on the changes made
here. MelianMiko (the original author) — and anyone else — is welcome to use,
copy, modify, merge, publish and redistribute any part of this fork under the
terms of GPL-3.0, without asking for permission. Attribution is appreciated but
not required beyond what the license says.

### Third-party assets

This repository does **not** contain HUAWEI product renders. The connect-popup
art is downloaded by the user from HUAWEI's publicly accessible device resource
CDN with `scripts/fetch_popup_clips.py`; the generated files are ignored by git
and stay on the user's machine (see
[assets/popup/README.md](./openfreebuds_qt/assets/popup/README.md)).

- Those files are **copyright HUAWEI** and are not covered by GPL-3.0;
- This fork neither redistributes nor licenses them — whoever downloads them is
  responsible for how they are used;
- All device names and trademarks belong to their respective owners.

`README_zh-CN.md` is the Chinese translation maintained by the upstream project.
