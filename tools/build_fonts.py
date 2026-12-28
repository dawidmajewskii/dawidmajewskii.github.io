"""Convert bundled full-character TTFs to WOFF2 for local web delivery."""
from pathlib import Path
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent


def main():
    for source in sorted((ROOT / "fonts").glob("*.ttf")):
        with TTFont(source) as font:
            font.flavor = "woff2"
            output = source.with_suffix(".woff2")
            font.save(output)
            print(output.name, output.stat().st_size)


if __name__ == "__main__":
    main()
