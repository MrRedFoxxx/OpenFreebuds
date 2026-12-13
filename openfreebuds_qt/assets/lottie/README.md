# Lottie animations

Pre-rendered animations (animated WebP) for the UI. Qt 6.9+ has no
`QtLottieAnimation` module, so `.json` Lottie can't be played at runtime; these
files are produced once by `scripts/lottie_to_webp.py` and played by
`openfreebuds_qt/app/widget/lottie_view.py` through `QMovie`.

Source: HUAWEI Audio Connect APK, `assets/json_image/*.json` (160x160, 60 fps).
Four source files in that set are empty placeholders and have no counterpart here:
`noise_awarene_thin_lines`, `noise_on_thin_lines`, `spatial_audio_close`,
`spatial_audio_follow`.

| File | Meaning |
| --- | --- |
| `noise_on` | ANC on |
| `noise_off` | ANC off |
| `noise_awarene` | awareness / transparency mode |
| `follow` | head tracking, follow mode |
| `fixed` | head tracking, fixed mode |
| `spatial_audio_fixed` | spatial audio, fixed |
| `close` | close / dismiss badge |

Files with the `dark` suffix are tuned for dark UI; `new_*` are the newer artwork.

Regenerate:

```
python scripts/lottie_to_webp.py <apk-dir>/assets/json_image -o openfreebuds_qt/assets/lottie --size 160 --fps 30
```
