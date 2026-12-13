# Device art for the connect card

Transparent PNGs (static) and animated WebPs (the reveal), used by
`openfreebuds_qt/app/widget/device_card_overlay.py`.

| Device slug | Static | Animated reveal |
| --- | --- | --- |
| `freebuds_pro_5` | `freebuds_pro_5.png` | `freebuds_pro_5_appear.webp` |
| `freebuds_pro_4` | `freebuds_pro_4.png` | `freebuds_pro_4_appear.webp` |
| `freebuds_pro_3` | `freebuds_pro_3.png` | `freebuds_pro_3_appear.webp` |
| `freebuds_pro_2` | `freebuds_pro_2.png` | `freebuds_pro_2_appear.webp` |
| `freeclip` | `freeclip.png` | `freeclip_appear.webp` |
| `default` | `default.png` | — (fallback) |

The card prefers the animated file and falls back to the static one. Art is
matched by device name (see `DeviceCardOverlay.ART_FILES`); a missing file is not
an error, the card just shows without a picture.

Sizes: animation 360x377 (fits the 268x150 art box, aspect preserved), static
796x573. Anything below ~540 px wide will look soft.

## Where this comes from

Official HUAWEI resource packs, downloaded anonymously from the audio CDN:

```
GET https://smarthome-drcn.dbankcdn.cn/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}.json
GET https://smarthome-drcn.dbankcdn.cn/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}_{SUBMODEL}.zip
```

`MODEL_ID` for FreeBuds Pro 5 is `00016D` (submodel `01` = white), for Pro 2 it is
`000131`. Inside the pack:

- `iv_device_logo.png` -> static render (transparent background)
- `ear_detect_overlap.mp4` -> case rotates and opens (2.0 s)
- `ear_connected_success_overlap.mp4` -> settles into the open case (use the first
  second), then the tutorial stages follow

The animation above is the first clip + the first second of the second clip,
cropped to the shaded half of the frame, black keyed out to alpha:

```
python scripts/video_to_webp.py appear_source.mp4 -o assets/devices \
    --name freebuds_pro_5_appear --crop 0:0:960:1006 \
    --key-bg 0,0,0 --key-tolerance 14 --size 360 --fps 30
```

Vendor art, HUAWEI copyright: fine for a private build, do not redistribute.
