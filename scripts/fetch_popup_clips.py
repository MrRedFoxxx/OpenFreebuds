"""
Download popup clips for every model OpenFreebuds supports, for every colourway,
and convert them into the animated WebP files the connect card plays.

Source: HUAWEI's own device resource packs on a public CDN (no auth):

    GET {host}/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}.json      model config
    GET {host}/device/guide/AAM001/{MODEL_ID}/{MODEL_ID}_{SUB}.zip resource pack

Each pack carries the "earbuds appeared" clips:

    ear_connected_success_overlap_repeat.mp4   buds + case loop   -> connected

Usage (from the repo root, inside the app venv):

    python scripts/fetch_popup_clips.py --list
    python scripts/fetch_popup_clips.py --all --jobs 8
    python scripts/fetch_popup_clips.py --models freebudspro5,freebudspro2 --colors 01,0e
    python scripts/fetch_popup_clips.py --all --convert-only

Requires: ffmpeg + ffprobe on PATH, Pillow. Downloads are cached, so re-running
only converts what is missing.
"""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

try:
    from PIL import Image
    import numpy as np
except ImportError:
    sys.exit("Pillow and numpy are required: pip install pillow numpy")

HOST_CN = "smarthome-drcn.dbankcdn.cn"
PREFIX_CN = "/device/guide/AAM001"

# slug -> MODEL_ID (from HUAWEI's device_whitelist; see docs)
MODELS = {
    "freebuds3": "000027",
    "freebuds4i": "000124",
    "freebuds5i": "000145",
    "freebuds6i": "000153",
    "freebudspro": "00003C",
    "freebudspro2": "000131",
    "freebudspro3": "000149",
    "freebudspro4": "000157",
    "freebudspro5": "00016D",
    "freebudsse": "00012B",
    "freebudsse2": "000147",
    "freebudsse4": "000169",
    "freebudsstudio": "00003B",
    "freeclip2": "000167",
    "freelacepro": "000117",
    "freelacepro2": "00014D",
}

# clip file name -> (state name, loop count for WebP)
# state -> candidate files in order of preference. `_dark` variants are rendered
# for dark UI: black background, which keys cleanly and matches our card.
CLIP_STATES = {
    "connected": (
        "ear_connected_success_overlap_repeat_dark.mp4",
        "ear_connected_success_overlap_repeat.mp4",
    ),
}

# Models whose popup clip cannot be used as-is: FreeBuds 3 / Pro / Studio are
# rendered on white with a white product (and a black letterbox), so chroma keying
# either eats the product or keeps a white box. They fall back to the static
# render from the same pack, which is a clean transparent PNG.
SKIP_CLIPS: set = set()

# FreeClip 2 is deliberately not animated: 14 submodels share only 6 unique videos,
# the art is a glassy case that chroma keying turns semi-transparent, and the
# per-colour static render from the same pack looks better. Empty set = use chroma.
MASK_ALPHA_MODELS: set = set()

# (model_id, colour) pairs that keep the static render: the clip keys badly or the
# art is glassy (FreeClip 2 red renders semi-transparent).
SKIP_COLOURS = {("000167", "03")}

# model_id -> (frames to drop at start, at end). Only needed when a clip is not
# loop-ready; `ear_connected_success_overlap_repeat.mp4` is authored for looping.
TRIM_FRAMES: dict = {}

# model_id -> frames blended at the loop seam, for clips whose start and end
# do not match (Pro 4 ends on a different pose than it starts with)
CROSSFADE_FRAMES: dict = {}

# model_id -> bool: play forward then backward, for clips whose start and end
# poses differ (not needed for `_repeat` clips, they loop natively)
PINGPONG_MODELS: set = set()

# model_id -> output fps. The sources are 30 fps; keeping that for fast-moving
# clips (Pro 4) avoids the judder of resampling down to 20.
FPS_OVERRIDE = {"000157": 30}

REPO = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_ASSETS = REPO / "openfreebuds_qt" / "assets" / "popup"
DEFAULT_CACHE = REPO / "build" / "clips_cache"
CONVERTER = REPO / "scripts" / "video_to_webp.py"


def log(message: str):
    print(message, flush=True)


def fetch_url(url: str, destination: pathlib.Path) -> bool:
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=120) as response, \
                open(destination, "wb") as out:
            shutil.copyfileobj(response, out)
        return True
    except Exception as exc:  # noqa: BLE001
        log(f"    download failed: {exc}")
        if destination.exists():
            destination.unlink()
        return False


def load_config(cache: pathlib.Path, model_id: str, refresh: bool = False) -> Optional[dict]:
    path = cache / "configs" / f"{model_id}.json"
    if refresh or not path.exists():
        url = f"https://{HOST_CN}{PREFIX_CN}/{model_id}/{model_id}.json"
        if not fetch_url(url, path):
            return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return None


def submodels(config: dict) -> dict:
    """Colourway key -> zip file name, skipping watch/TV/preset extras."""
    out = {}
    for key, value in (config.get("resourceMap") or {}).items():
        if re.search(r"audioAccessoryManager(Watch|TV)|preset", key):
            continue
        out[key.lower()] = value.get("resourceRemark") or f"{config['modelId']}_{key}.zip"
    return out


def download_pack(cache: pathlib.Path, model_id: str, zip_name: str) -> Optional[pathlib.Path]:
    path = cache / "packs" / zip_name
    if path.exists() and path.stat().st_size > 1024:
        return path
    url = f"https://{HOST_CN}{PREFIX_CN}/{model_id}/{zip_name}"
    log(f"  ↓ {zip_name}")
    return path if fetch_url(url, path) else None


def extract_pack(zip_path: pathlib.Path, target: pathlib.Path) -> list[pathlib.Path]:
    """Unpack only the clips and the static render from a resource pack."""
    wanted = re.compile(r"(^|/)(ear_[^/]*\.mp4|iv_device_logo\.png)$")
    found = []
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            if not wanted.search(member):
                continue
            name = pathlib.PurePosixPath(member).name
            destination = target / name
            if destination.exists():
                found.append(destination)
                continue
            with archive.open(member) as src, open(destination, "wb") as dst:
                shutil.copyfileobj(src, dst)
            found.append(destination)
    return found


def probe_duration(video: pathlib.Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out or 0)


def analyze_frame(video: pathlib.Path) -> Optional[tuple[tuple[int, int, int, int],
                                                            tuple[int, int, int]]]:
    """
    Measure the crop box around the earbuds and the background colour.

    The clips are 1920x1006 with two variants side by side: shaded render on the
    left, flat mask on the right. Older models are rendered on white, newer ones
    on black, so both the box and the key colour are measured from sample frames.
    """
    duration = probe_duration(video)
    if duration <= 0:
        return None

    workdir = pathlib.Path(tempfile.mkdtemp(prefix="ofb_bbox_"))
    try:
        for index, position in enumerate((0.25, 0.5, 0.75)):
            timestamp = duration * position
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{timestamp:.2f}",
                 "-i", str(video), "-frames:v", "1", str(workdir / f"{index}.png")],
                check=True,
            )

        boxes = []
        background = []
        for frame in sorted(workdir.glob("*.png")):
            image = Image.open(frame).convert("RGB")
            width, height = image.size
            arr = np.asarray(image).astype(np.int16)
            # landscape clips hold two variants side by side (shaded render on
            # the left, flat mask on the right); portrait clips are a single
            # render, so the whole frame is used
            half = width // 2 if width / height > 1.15 else width

            # dominant colour of the content area: some clips have a black
            # letterbox frame around a white card, so corners lie
            left_for_bg = arr[:, :half][::4, ::4]
            quantized = (left_for_bg // 16).reshape(-1, 3)
            codes, counts = np.unique(quantized, axis=0, return_counts=True)
            dominant = codes[counts.argmax()] * 16 + 8
            background.append(dominant.astype(int))

            left_half = arr[:, :half]
            mask = np.abs(left_half - background[-1]).sum(axis=2) > 45
            rows = np.where(mask.any(axis=1))[0]
            cols = np.where(mask.any(axis=0))[0]
            if len(rows) == 0 or len(cols) == 0:
                continue
            boxes.append((cols.min(), rows.min(), cols.max(), rows.max()))

        if not boxes:
            return None

        bg = tuple(int(v) for v in np.median(np.array(background), axis=0))

        x0 = min(b[0] for b in boxes)
        y0 = min(b[1] for b in boxes)
        x1 = max(b[2] for b in boxes)
        y1 = max(b[3] for b in boxes)

        # a letterboxed frame (black border around a white card) makes the mask
        # cover almost everything; such clips are unusable, fall back to static art
        if (x1 - x0) >= 0.95 * half and (y1 - y0) >= 0.95 * height and half < width:
            return None

        margin_x = int((x1 - x0) * 0.06) + 6
        margin_y = int((y1 - y0) * 0.08) + 6
        x0 = max(0, x0 - margin_x)
        y0 = max(0, y0 - margin_y)
        x1 = min(half, x1 + margin_x)
        y1 = min(height, y1 + margin_y)
        return (x0, y0, x1 - x0, y1 - y0), bg
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def mask_bbox(video: pathlib.Path) -> Optional[tuple[int, int, int, int]]:
    """Crop box measured from the flat mask half, shifted to the shaded half."""
    duration = probe_duration(video)
    if duration <= 0:
        return None

    workdir = pathlib.Path(tempfile.mkdtemp(prefix="ofb_maskbox_"))
    try:
        for index, position in enumerate((0.25, 0.5, 0.75)):
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{duration * position:.2f}",
                 "-i", str(video), "-frames:v", "1", str(workdir / f"{index}.png")],
                check=True,
            )

        boxes = []
        for frame in sorted(workdir.glob("*.png")):
            arr = np.asarray(Image.open(frame).convert("RGB")).astype(np.int16)
            height, width = arr.shape[:2]
            half = width // 2
            mask = arr[:, half:].mean(axis=2) > 40
            rows = np.where(mask.any(axis=1))[0]
            cols = np.where(mask.any(axis=0))[0]
            if len(rows) and len(cols):
                boxes.append((cols.min(), rows.min(), cols.max(), rows.max()))

        if not boxes:
            return None

        x0 = min(b[0] for b in boxes)
        y0 = min(b[1] for b in boxes)
        x1 = max(b[2] for b in boxes)
        y1 = max(b[3] for b in boxes)
        pad_x = int((x1 - x0) * 0.06) + 6
        pad_y = int((y1 - y0) * 0.08) + 6
        # the crop is applied to the combined RGBA whose RGB comes from the left
        # half, so coordinates stay relative to that half
        return (max(0, x0 - pad_x), max(0, y0 - pad_y),
                min(half, x1 + pad_x) - max(0, x0 - pad_x),
                min(height, y1 + pad_y) - max(0, y0 - pad_y))
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def convert_clip(video: pathlib.Path, state: str, loop: int, out_name: str,
                 assets: pathlib.Path, size: int, fps: int,
                 use_mask: bool = False, trim_start: int = 0, trim_end: int = 0,
                 crossfade: int = 0, ping_pong: bool = False) -> bool:
    output = assets / f"{out_name}.webp"
    if output.exists() and output.stat().st_size > 1024:
        log(f"    = {output.name} (exists)")
        return True

    if use_mask:
        box = mask_bbox(video)
        bg = (0, 0, 0)
    else:
        measured = analyze_frame(video)
        if measured is None:
            log(f"    ! {video.name}: empty frame, skipped")
            return False
        box, bg = measured
    if box is None:
        log(f"    ! {video.name}: empty frame, skipped")
        return False

    assets.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable, str(CONVERTER), str(video),
        "-o", str(assets), "--name", out_name,
        "--crop", ":".join(str(part) for part in box),
        "--size", str(size), "--fps", str(fps), "--loop", str(loop),
    ]
    if trim_start:
        command += ["--trim-start", str(trim_start)]
    if trim_end:
        command += ["--trim-end", str(trim_end)]
    if crossfade:
        command += ["--crossfade", str(crossfade)]
    if ping_pong:
        command.append("--ping-pong")
    if use_mask:
        command.append("--alpha-from-mask")
    else:
        command += ["--key-bg", f"{bg[0]},{bg[1]},{bg[2]}",
                    "--key-tolerance", "24" if max(bg) > 20 else "14"]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        log(f"    ! convert failed: {(result.stderr or '').strip().splitlines()[-1:]}")
        return False
    log(f"    + {output.name}")
    return True


def process_pack(args, slug: str, model_id: str, colour: str, zip_name: str) -> int:
    cache = pathlib.Path(args.cache)
    assets = pathlib.Path(args.assets)

    if args.download_only:
        return 1 if download_pack(cache, model_id, zip_name) else 0

    zip_path = cache / "packs" / zip_name
    if not zip_path.exists() and not args.convert_only:
        zip_path = download_pack(cache, model_id, zip_name)
    if zip_path is None or not zip_path.exists():
        log(f"  {slug}/{colour}: no archive")
        return 0

    unpacked = extract_pack(zip_path, cache / "unpacked" / f"{model_id}_{colour}")
    by_name = {path.name: path for path in unpacked}
    converted = 0
    if model_id in SKIP_CLIPS:
        by_name = {}
    for state, loop in (("connected", 0),):
        video = next((by_name[name] for name in CLIP_STATES[state] if name in by_name), None)
        if video is None:
            continue
        out_name = f"{state}_{slug}_{colour}"
        use_mask = model_id in MASK_ALPHA_MODELS
        fps = FPS_OVERRIDE.get(model_id, args.fps)
        trim_start, trim_end = TRIM_FRAMES.get(model_id, (0, 0))
        crossfade = CROSSFADE_FRAMES.get(model_id, 0)
        ping_pong = model_id in PINGPONG_MODELS
        if convert_clip(video, state, loop, out_name, assets, args.size, fps,
                        use_mask, trim_start, trim_end, crossfade, ping_pong):
            converted += 1

    static = cache / "unpacked" / f"{model_id}_{colour}" / "iv_device_logo.png"
    if static.exists() and not args.no_static:
        target = assets / f"{slug}_{colour}.png"
        if not target.exists():
            shutil.copy(static, target)
            log(f"    + {target.name}")
    return converted


def dedupe_plan(cache: pathlib.Path, plan: list) -> tuple[list, list]:
    """
    Keep one animated colour per unique clip.

    Several colourways reuse byte-identical videos (FreeClip 2 mixes share nine
    colours). Animating one of them and showing the per-colour static render for
    the rest avoids both duplicated assets and "why are they all the same".
    """
    seen = {}
    kept = []
    skipped = []
    for slug, model_id, colour, zip_name in sorted(plan, key=lambda item: (item[0], item[2])):
        archive = cache / "packs" / zip_name
        digest = clip_digest(archive)
        if digest is None:
            kept.append((slug, model_id, colour, zip_name))
            continue
        key = (model_id, digest)
        if key in seen:
            skipped.append(f"{slug}/{colour}")
            continue
        seen[key] = colour
        kept.append((slug, model_id, colour, zip_name))
    return kept, skipped


def clip_digest(archive: pathlib.Path) -> Optional[str]:
    """md5 of the popup clip inside an archive, without extracting everything."""
    if not archive.exists():
        return None
    preferred = (
        "ear_connected_success_overlap_repeat_dark.mp4",
        "ear_connected_success_overlap_repeat.mp4",
        "ear_connected_success_overlap.mp4",
    )
    try:
        with zipfile.ZipFile(archive) as zf:
            names = {pathlib.PurePosixPath(n).name: n for n in zf.namelist()}
            for candidate in preferred:
                member = names.get(candidate)
                if member is not None:
                    return hashlib.md5(zf.read(member)).hexdigest()
    except (OSError, zipfile.BadZipFile):
        return None
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch and convert popup clips for all models")
    parser.add_argument("--all", action="store_true", help="every model and colourway")
    parser.add_argument("--models", default="", help="comma separated slugs, e.g. freebudspro5")
    parser.add_argument("--colors", default="", help="comma separated submodel ids, e.g. 01,0e")
    parser.add_argument("--assets", default=str(DEFAULT_ASSETS), help="output asset directory")
    parser.add_argument("--cache", default=str(DEFAULT_CACHE), help="download cache directory")
    parser.add_argument("--size", type=int, default=620, help="output width in px")
    parser.add_argument("--fps", type=int, default=20)
    parser.add_argument("--jobs", type=int, default=6, help="parallel conversions")
    parser.add_argument("--list", action="store_true", help="only print the plan")
    parser.add_argument("--refresh-config", action="store_true")
    parser.add_argument("--convert-only", action="store_true", help="use cached archives")
    parser.add_argument("--download-only", action="store_true")
    parser.add_argument("--no-static", action="store_true", help="skip iv_device_logo.png")
    parser.add_argument("--animate-duplicates", action="store_true",
                        help="animate every colourway, even when the video is shared")
    args = parser.parse_args()

    cache = pathlib.Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)

    wanted_models = [m.strip() for m in args.models.split(",") if m.strip()]
    if not args.all and not wanted_models:
        wanted_models = ["freebudspro5"]

    model_ids = MODELS if args.all else {
        slug: MODELS[slug] for slug in wanted_models if slug in MODELS
    }
    if not model_ids:
        log(f"unknown models, available: {', '.join(MODELS)}")
        return 1

    colours_filter = [c.strip().lower() for c in args.colors.split(",") if c.strip()]

    plan = []
    for slug, model_id in model_ids.items():
        config = load_config(cache, model_id, args.refresh_config)
        if config is None:
            log(f"{slug} ({model_id}): no config")
            continue
        for colour, zip_name in sorted(submodels(config).items()):
            if colours_filter and colour not in colours_filter:
                continue
            if (model_id, colour) in SKIP_COLOURS:
                continue
            plan.append((slug, model_id, colour, zip_name))

    if not args.animate_duplicates:
        plan, skipped = dedupe_plan(cache, plan)
        if skipped:
            log(f"duplicate colourways (static only): {', '.join(skipped)}")

    log(f"models: {len(model_ids)}, packs: {len(plan)}")
    if args.list:
        for slug, model_id, colour, zip_name in plan:
            log(f"  {slug:16} {model_id}  colour {colour}  {zip_name}")
        return 0

    converted = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [
            pool.submit(process_pack, args, slug, model_id, colour, zip_name)
            for slug, model_id, colour, zip_name in plan
        ]
        for future in futures:
            try:
                converted += future.result()
            except Exception as exc:  # noqa: BLE001
                log(f"  pack failed: {exc}")

    log(f"\ndone: {converted} clips in {args.assets}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
