"""Convierte capturas PNG del editor a WebP para la página de producto."""
import argparse
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("atlas-mareas", "energia-solar", "creacion-guiada", "preferencias")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remove-source", action="store_true")
    args = parser.parse_args()
    for name in NAMES:
        source = ROOT / "site/assets" / (name + ".png")
        with Image.open(source) as image:
            image.save(source.with_suffix(".webp"), "WEBP", quality=92, method=6)
        if args.remove_source:
            source.unlink()


if __name__ == "__main__":
    main()
