"""
Video -> animated WebP converter for OpenFreebuds popups.

Companion of scripts/lottie_to_webp.py: some sources (e.g. the popup clips from
LibreBuds) are plain MP4, not Lottie. Qt plays the resulting WebP through QMovie
(openfreebuds_qt/app/widget/lottie_view.py), no new runtime dependency.

Usage:
    python scripts/video_to_webp.py popup.mp4 -o openfreebuds_qt/assets/popup --size 304 --fps 30

Optional background keying for clips rendered on a solid colour:
    python scripts/video_to_webp.py popup.mp4 -o out/ --key-bg 0,0,0 --key-tolerance 10

Requires ffmpeg on PATH (only for conversion, not at runtime).
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import uuid

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: pip install pillow")


def probe(path: pathlib.Path) -> tuple[int, int, float]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip().split(",")
    width, height = int(out[0]), int(out[1])
    num, _, den = out[2].partition("/")
    fps = float(num) / float(den or 1)
    return width, height, fps


def extract(path: pathlib.Path, workdir: pathlib.Path, fps: int,
            start: float = 0.0, duration: float = 0.0,
            crop: tuple[int, int, int, int] | None = None) -> list[pathlib.Path]:
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(path)]
    if duration:
        cmd += ["-t", str(duration)]
    filters = [f"fps={fps}"]
    if crop:
        x, y, w, h = crop
        filters.append(f"crop={w}:{h}:{x}:{y}")
    cmd += ["-vf", ",".join(filters), str(workdir / "f_%04d.png")]
    subprocess.run(cmd, check=True)
    return sorted(workdir.glob("f_*.png"))


def key_background(img: Image.Image, color: tuple[int, int, int], tolerance: float,
                   softness: float = 40.0) -> Image.Image:
    """Turn a solid background into transparency with a soft edge matte."""
    import numpy as np

    rgba = np.asarray(img.convert("RGB")).astype(np.int16)
    distance = np.abs(rgba - np.array(color)).sum(axis=2)
    low = tolerance * 3
    alpha = np.clip((distance - low) / max(1.0, softness), 0.0, 1.0)
    return Image.fromarray(
        np.dstack([rgba.astype(np.uint8), (alpha * 255).astype(np.uint8)]), "RGBA"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a video into animated WebP")
    parser.add_argument("source")
    parser.add_argument("-o", "--output", required=True, help="output directory")
    parser.add_argument("--name", default=None, help="output file name (default: source stem)")
    parser.add_argument("--size", type=int, default=0, help="target width in px (0 = original)")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--key-bg", default=None, help="background colour to key out, e.g. 0,0,0")
    parser.add_argument("--key-tolerance", type=float, default=8.0)
    parser.add_argument("--crop", default=None, help="crop box x:y:w:h applied to every frame")
    parser.add_argument("--start", type=float, default=0.0, help="start time in seconds")
    parser.add_argument("--duration", type=float, default=0.0, help="clip length in seconds (0 = to the end)")
    parser.add_argument("--quality", type=int, default=90)
    parser.add_argument("--trim-start", type=int, default=0,
                        help="drop N frames from the start (removes loop transition)")
    parser.add_argument("--trim-end", type=int, default=0, help="drop N frames from the end")
    parser.add_argument("--crossfade", type=int, default=0,
                        help="blend the last N frames into the first N for a seamless loop")
    parser.add_argument("--ping-pong", action="store_true",
                        help="play forward then backward (perfect loop for non-cyclic clips)")
    parser.add_argument("--alpha-from-mask", action="store_true",
                        help="landscape clips: take alpha from the right half (flat mask)")
    parser.add_argument("--loop", type=int, default=0,
                        help="0 = loop forever, N = play N times then hold the last frame")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found on PATH")
    if shutil.which("ffprobe") is None:
        sys.exit("ffprobe not found on PATH (ships with ffmpeg)")

    source = pathlib.Path(args.source)
    if not source.is_file():
        sys.exit(f"not found: {source}")

    out_dir = pathlib.Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.name or source.stem}.webp"

    crop_box = None
    if args.crop:
        parsed = tuple(int(part) for part in args.crop.split(":"))
        if len(parsed) != 4:
            sys.exit("--crop expects x:y:w:h")
        crop_box = parsed

    width, height, source_fps = probe(source)
    frames_dir = out_dir / f"._video_frames_{os.getpid()}_{uuid.uuid4().hex[:8]}"
    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    try:
        frame_paths = extract(source, frames_dir, args.fps, args.start, args.duration, crop_box)
        if args.trim_start:
            frame_paths = frame_paths[args.trim_start:]
        if args.trim_end:
            frame_paths = frame_paths[:-args.trim_end] if args.trim_end < len(frame_paths) else []
        if not frame_paths:
            sys.exit("ffmpeg produced no frames")

        frames = []
        target = args.size or width
        for frame_path in frame_paths:
            if args.alpha_from_mask:
                import numpy as np

                rgb = np.asarray(Image.open(frame_path).convert("RGB")).astype(np.float32)
                half = rgb.shape[1] // 2
                alpha = np.clip(rgb[:, half:].mean(axis=2), 0, 255)
                frame = np.dstack([rgb[:, :half], alpha]).astype(np.uint8)
                img = Image.fromarray(frame, "RGBA")
            else:
                img = Image.open(frame_path).convert("RGBA")
            if args.key_bg:
                color = tuple(int(part) for part in args.key_bg.split(","))
                img = key_background(img, color, args.key_tolerance)
            if target != img.width:
                ratio = target / img.width
                img = img.resize((target, max(1, round(img.height * ratio))), Image.LANCZOS)
            frames.append(img)

        if args.crossfade and args.crossfade * 2 < len(frames):
            # blend the tail into the head so the loop point stops jumping
            count = args.crossfade
            for index in range(count):
                tail = frames[len(frames) - count + index]
                head = frames[index]
                weight = (index + 1) / (count + 1)
                frames[len(frames) - count + index] = Image.blend(tail, head, weight)

        if args.ping_pong and len(frames) > 2:
            frames = frames + frames[-2:0:-1]

        frames[0].save(
            out_path, save_all=True, append_images=frames[1:],
            duration=max(10, round(1000 / args.fps)), loop=args.loop,
            quality=args.quality, method=6,
        )
        print(f"{source.name}: {width}x{height} @ {source_fps:.0f} fps -> {out_path} "
              f"({len(frames)} frames, {out_path.stat().st_size / 1024:.0f} KB)")
        return 0
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
