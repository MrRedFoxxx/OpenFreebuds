# Popup clips for the connect card

> **These files are NOT distributed with the repository.** They are HUAWEI's
> copyrighted media; the folder in git only contains this README. Generate the
> files locally on your machine with `python scripts/fetch_popup_clips.py --all`.
> Generated `*.webp` / `*.png` files are ignored by git.

Animated WebP files played by `openfreebuds_qt/app/widget/device_card_overlay.py`
through `QMovie`. Qt 6.9+ has no QtLottieAnimation and no video decoding in the
widget stack, so the phone's MP4 clips are pre-rendered into animated WebP.

## File names

```
connected_<model>_<colour>.webp   exact match, e.g. connected_freebudspro5_0e.webp
connected_<model>.webp            per-model fallback
connected_<colour>.webp           per-colour fallback (unknown models only)
connected.webp                    generic fallback (unknown models only)
```

The card tries these in order of specificity, so a fork can ship one model, all
models, or just a generic clip — no code changes needed.

There is a single state: `connected`, sourced from
`ear_connected_success_overlap_repeat.mp4` and looped while the card is visible.
The first-pairing flow (scanning + Windows pairing + detect animation) was removed
on purpose: it took 15-30 seconds and made the app feel sluggish.

Model slugs match `MODEL_SLUGS` in `openfreebuds_qt/tray/main.py`
(`freebudspro5`, `freebudspro2`, `freebuds6i`, `freeclip2`, ...). The colour part
is the device-info submodel id in hex: `01` white, `07` purple, `0E` dark,
`14` special, `17` rose-gold for FreeBuds Pro 5; values differ per model.

The static render from the same pack is saved as `<model>_<colour>.png`.

## Generating everything

```
python scripts/fetch_popup_clips.py --all --jobs 8
```

It reads HUAWEI's public resource CDN, downloads every colourway pack of every
supported model, extracts the `connected` clip + `iv_device_logo.png`, measures
the content box automatically and converts to WebP.

Clips are used exactly as HUAWEI authored them: `ear_connected_success_overlap_repeat.mp4`
is already loop-ready, so it is converted frame for frame. Three escape hatches exist
for problem cases, all empty today:

- `TRIM_FRAMES` - drop frames at the start/end if a clip is not loop-ready;
- `PINGPONG_MODELS` - play forward then backward for non-cyclic clips;
- `SKIP_COLOURS` - keep the static render where the clip keys badly (FreeClip 2 red).

`FPS_OVERRIDE` keeps fast-moving clips at their native frame rate (Pro 4 is 30 fps;
everything else is resampled to 20 to keep the files small).

By default only **one animated colour per unique video** is produced: several
colourways reuse byte-identical clips (all six FreeClip 2 "mix" colours share one
video), so those keep the per-colour static render instead of shipping the same
animation eight times. Pass `--animate-duplicates` to convert them all.

Useful flags:

```
--list                     show what would be processed
--models freebudspro5      limit to models (comma separated slugs)
--colors 01,0e             limit to colourways
--size 620 --fps 20        output resolution / frame rate
--convert-only             use already downloaded archives
--download-only            only fetch archives
--cache DIR                archive cache location
```

Full set: 62 packs, ~0.9 GB of downloads, ~250 MB of WebP.

## Where the clips come from

```
GET https://smarthome-drcn.dbankcdn.cn/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}.json
GET https://smarthome-drcn.dbankcdn.cn/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}_{SUB}.zip
```

No authentication. `MODEL_ID` examples: `00016D` FreeBuds Pro 5, `000131` Pro 2,
`000149` Pro 3, `000167` FreeClip 2.

Vendor art, HUAWEI copyright: fine for a private build, do not redistribute.
