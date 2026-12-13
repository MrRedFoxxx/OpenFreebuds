# HUAWEI FreeBuds Pro 5

Protocol: Huawei SPP, port 1

Also applies to HONOR buds sharing the `Sax` platform (`00016B`/`00016D`).

## Features

- Fetch device information and battery level: ✅
- Fetch in-ear status: ✅
- Sound quality preference: ✅
- Low-latency mode: ✅
- Control noise cancellation: ✅
  - With cancellation level
  - With dynamic cancellation
  - With voice boost
- Set double-tap action: ✅
- Set triple-tap action: ✅
- Pinch (light press) gestures: ✅
  - Press once / twice / three times
  - Press once / twice during a call
  - Press and hold, separate action for left and right earbud
- "AI key" long-press actions: ✅
  - Noise control cycle, voice assistant, quick audio
- Set swipe action: ✅
- Wear detection (aka auto-pause) configuration: ✅
- Change voice language: ✅
- Dual connect: ✅
- Equalizer: ✅
  - Built-in presets: Bass, Balanced, Voice, Classical (Hi-Fi)
  - Up to 3 custom presets in device memory
- Connect popup card with the device colourway (see `openfreebuds_qt/assets/popup`)

## Protocol notes

Pinch gestures live on service `0x2B`:

| Direction | Command | Parameters |
| --- | --- | --- |
| read | `0x2B 0x93` | `1` - gesture, `2` - scene |
| write | `0x2B 0x92` | `1` - gesture, `2` - scene, `3` - left action, `4` - right action |

Gestures: `0` press once, `1` press twice, `2` press three times, `3` press and hold.
Scenes: `2` outside a call, `1` during a call, `0` scene-less (press and hold).
Action codes: `0` answer/end call, `1` reject call, `2` play/pause, `3` previous track,
`4` next track, `5` voice assistant, `6` noise control cycle, `-1`/`255` disabled.

## Not planned features

- Firmware update
- Cloud features (AI agent, translation, smart recording)
