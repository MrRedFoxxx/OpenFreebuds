"""
Lottie -> animated WebP converter for OpenFreebuds.

Qt 6.9+ dropped the QtLottieAnimation module, so the app can't play .json Lottie
directly. Instead we pre-render the animation into an animated WebP, which QMovie
plays natively (verified on PyQt6 6.12 with the bundled qwebp plugin).

Usage (needs network once):
    pip install rlottie-python
    python scripts/lottie_to_webp.py <dir-or-file> -o openfreebuds_qt/assets/lottie
    python scripts/lottie_to_webp.py <dir-or-file> -o out/ --size 192 --fps 30

Notes:
- Transparent background is preserved.
- Huawei's own Lottie files (ANC mode icons) live in the Audio Connect APK under
  assets/json_image/*.json: 160x160, 60 fps, 31 frames each.
- --fps 30 halves the file size and is visually fine for 160px icons.
"""
import argparse
import pathlib
import sys

try:
    from PIL import Image  # noqa: F401  (rlottie returns PIL images)
except ImportError:
    sys.exit("Pillow is required: pip install pillow")

try:
    from rlottie_python import LottieAnimation
except ImportError:
    sys.exit(
        "rlottie-python is required to rasterize Lottie:\n"
        "    pip install rlottie-python"
    )


def describe(anim) -> tuple[int, int, int]:
    width, height = anim.lottie_animation_get_size()
    frames = anim.lottie_animation_get_totalframe()
    fps = int(round(anim.lottie_animation_get_framerate() or 60))
    return width, height, fps if frames else fps


def render_frames(anim, width: int, height: int, fps: int, target_width: int) -> list:
    """Fallback path for rlottie builds without save_animation()."""
    total = anim.lottie_animation_get_totalframe()
    source_fps = anim.lottie_animation_get_framerate() or 60
    step = max(1, round(source_fps / fps))
    frames = []
    for index in range(0, total, step):
        img = anim.render_pillow_frame(index, width=width, height=height).convert("RGBA")
        if target_width and img.width != target_width:
            ratio = target_width / img.width
            img = img.resize((target_width, max(1, round(img.height * ratio))), Image.LANCZOS)
        frames.append(img)
    return frames


def convert(src: pathlib.Path, dst: pathlib.Path, size: int, fps: int) -> str:
    anim = LottieAnimation.from_file(str(src))
    try:
        width, height, source_fps = describe(anim)
        target_w = size or width
        target_h = round(height * target_w / width) if width else target_w

        dst.parent.mkdir(parents=True, exist_ok=True)

        if hasattr(anim, "save_animation"):
            anim.save_animation(str(dst), fps=fps, width=target_w, height=target_h)
        else:
            frames = render_frames(anim, width, height, fps, target_w)
            if not frames:
                raise RuntimeError("renderer returned no frames")
            frames[0].save(
                dst, save_all=True, append_images=frames[1:],
                duration=max(10, round(1000 / fps)), loop=0, quality=90, method=6,
            )
        return f"{target_w}x{target_h}, src {width}x{height} @ {source_fps} fps, {dst.stat().st_size / 1024:.0f} KB"
    finally:
        anim.lottie_animation_destroy()


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Lottie JSON to animated WebP")
    parser.add_argument("source", help="Lottie .json file or a directory with them")
    parser.add_argument("-o", "--output", required=True, help="output directory")
    parser.add_argument("--glob", default="*.json", help="pattern for directory mode")
    parser.add_argument("--size", type=int, default=0, help="target width in px (0 = original)")
    parser.add_argument("--fps", type=int, default=30, help="output frame rate")
    args = parser.parse_args()

    source = pathlib.Path(args.source)
    out_dir = pathlib.Path(args.output)

    if source.is_dir():
        files = sorted(source.glob(args.glob))
    elif source.is_file():
        files = [source]
    else:
        print(f"not found: {source}", file=sys.stderr)
        return 1

    if not files:
        print(f"no files matched {args.glob} in {source}", file=sys.stderr)
        return 1

    failed = 0
    for path in files:
        try:
            info = convert(path, out_dir / f"{path.stem}.webp", args.size, args.fps)
            print(f"{path.name}: {info}")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failed += 1
            print(f"{path.name}: FAILED ({exc})", file=sys.stderr)

    print(f"\ndone: {len(files) - failed}/{len(files)} converted -> {out_dir}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
