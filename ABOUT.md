# About this repository

**OpenFreebuds (fork)** — a community fork of the OpenFreebuds desktop app for
HUAWEI and HONOR wireless headphones.

| | |
| --- | --- |
| **Repository** | <https://github.com/MrRedFoxxx/OpenFreebuds> |
| **Fork author** | MrRedFoxxx ([GitHub](https://github.com/MrRedFoxxx)) |
| **Upstream project** | <https://github.com/melianmiko/OpenFreebuds> |
| **Upstream author** | MelianMiko ([mmk.pw](https://mmk.pw/en/)) |
| **Based on upstream version** | **0.18.1** (the fork started from the 0.18.1 source tree) |
| **License** | GPL-3.0 — see [LICENSE](./LICENSE) |
| **Current state** | Personal, experimental fork. Not an official OpenFreebuds release. |

## What this fork is

The fork keeps the complete upstream functionality (tray control, noise
cancelling, equalizer, gestures, auto-pause, dual connect, hotkeys, HTTP server,
device support for 15 HUAWEI/HONOR models) and adds:

1. A connect popup with the **real product animation** from HUAWEI's own
   resources, for every colourway (39 clips / 10 models), in three appearances:
   the original OpenFreebuds battery popup, a HUAWEI-mobile-app-style card, and
   a Dynamic Island notch attached to the top edge of the screen.
2. Automatic **colourway detection** of the connected device (submodel id from
   the device-info TLV, e.g. FreeBuds Pro 5 `0e` = dark).
3. **FreeBuds Pro 5 gestures**: pinch (press once/twice/thrice, in-call
   variants, press-and-hold per earbud), triple tap and "AI key" long-press
   actions, plus corrected equalizer preset mapping.
4. **Battery display fixes**: fixed per-object slots under the left earbud,
   right earbud and case, only real values shown, equal gauge sizes.
5. **Windows fixes**: Bluetooth address normalisation, Bluetooth Command Line
   Tools discovery in the user profile, duplicate protocol handler fix.

The full list with details is in [README.md](./README.md).

## What this fork is not

- It is **not** an official build of OpenFreebuds; do not report fork-specific
  problems to the upstream author;
- It is not affiliated with HUAWEI or HONOR; all trademarks belong to their
  owners;
- It does not provide any warranty, see GPL-3.0 sections 15–17.

## Reuse of the fork's changes

The fork author does not claim any additional rights on the changes made here.
**MelianMiko and anyone else may use, copy, modify, merge, publish and
redistribute any part of this fork under the terms of GPL-3.0, without asking
for permission.** Attribution is appreciated but not required beyond what the
license already says.

## Credits and third-party components

- **OpenFreebuds** by MelianMiko — the base application, Huawei SPP protocol
  implementation, drivers and UI. If you enjoy this app, support the original
  author: <https://mmk.pw/en/openfreebuds>
- **PyQt6 / Qt** — the UI toolkit;
- **qasync**, **aiohttp**, and the other Python dependencies listed in
  `pyproject.toml`;
- **HUAWEI device resources** — the connect-popup product renders and
  animaton clips are **not included in this repository**. They are copyright
  HUAWEI; users download them locally from HUAWEI's public CDN with
  `scripts/fetch_popup_clips.py`. They are not covered by GPL-3.0 and this fork
  does not redistribute or license them. See
  `openfreebuds_qt/assets/popup/README.md`.

## Reporting issues

Use the fork's issue tracker: <https://github.com/MrRedFoxxx/OpenFreebuds/issues>

When reporting a problem, please mention:

- the headphone model and its colourway (if known);
- the OpenFreebuds version (fork release or commit);
- whether the app was started from the installer, the portable build, or from
  sources;
- Windows/Linux version.

Bugs that also exist in upstream are better reported upstream:
<https://github.com/melianmiko/OpenFreebuds/issues>
