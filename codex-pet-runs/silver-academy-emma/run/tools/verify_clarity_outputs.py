import json
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parents[1] / "final"


def check(original_name: str, output_name: str) -> dict:
    original = Image.open(ROOT / original_name).convert("RGBA")
    output = Image.open(ROOT / output_name).convert("RGBA")
    alpha_same = ImageChops.difference(
        original.getchannel("A"), output.getchannel("A")
    ).getbbox() is None
    transparent_residue = sum(
        1 for pixel in output.getdata() if pixel[3] == 0 and pixel[:3] != (0, 0, 0)
    )
    return {
        "file": output_name,
        "size": output.size,
        "bytes": (ROOT / output_name).stat().st_size,
        "alpha_same": alpha_same,
        "transparent_rgb_residue_pixels": transparent_residue,
    }


def main() -> None:
    pairs = [
        ("spritesheet-extended.png", "spritesheet-extended-clarity.png"),
        ("spritesheet-extended.png", "spritesheet-extended-clarity.webp"),
        ("spritesheet.png", "spritesheet-clarity.png"),
        ("spritesheet.png", "spritesheet-clarity.webp"),
    ]
    print(json.dumps([check(*pair) for pair in pairs], indent=2))


if __name__ == "__main__":
    main()
