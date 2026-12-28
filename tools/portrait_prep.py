"""Optionally export responsive portraits from a private, untracked original."""
import argparse
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "Img/Dawid_Majewski.jpg")
    parser.add_argument("--center-x", type=float, default=949 / 1834,
                        help="Horizontal face centre as a fraction of the image width")
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error("Private original not found. Pass --source PATH; existing exports already work.")
    if not 0 <= args.center_x <= 1:
        parser.error("--center-x must be between 0 and 1")
    with Image.open(args.source) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        width = min(image.width, round(image.height * 3 / 4))
        height = round(width * 4 / 3)
        left = min(max(round(args.center_x * image.width - width / 2), 0), image.width - width)
        image = image.crop((left, 0, left + width, min(height, image.height)))
        for size in (336, 672):
            portrait = image.resize((size, size * 4 // 3), Image.Resampling.LANCZOS)
            # Copy pixels to avoid carrying EXIF into public exports.
            clean = Image.new("RGB", portrait.size)
            clean.paste(portrait)
            for extension, options in (
                ("avif", {"quality": 62, "speed": 2}),
                ("webp", {"quality": 86, "method": 6}),
                ("jpg", {"quality": 86, "optimize": True, "progressive": True}),
            ):
                destination = ROOT / "Img" / f"dm-portrait-{size}.{extension}"
                clean.save(destination, **options)
                print(destination.name, destination.stat().st_size)


if __name__ == "__main__":
    main()
