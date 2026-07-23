from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"


def sharpen_rgba(src: Path, dst: Path) -> None:
    img = Image.open(src).convert("RGBA")
    r, g, b, a = img.split()
    rgb = Image.merge("RGB", (r, g, b))

    # Mild local-contrast pass: enough to clarify pet-size facial lines without
    # changing atlas geometry or alpha edges.
    sharpened = rgb.filter(ImageFilter.UnsharpMask(radius=0.8, percent=165, threshold=2))
    sharpened = ImageEnhance.Contrast(sharpened).enhance(1.06)
    sharpened = ImageEnhance.Sharpness(sharpened).enhance(1.18)

    out = Image.merge("RGBA", (*sharpened.split(), a))
    out.putalpha(a)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix.lower() == ".webp":
        out.save(dst, "WEBP", lossless=True, method=6, exact=True)
    else:
        out.save(dst, "PNG", optimize=True)


def main() -> None:
    pairs = [
        ("spritesheet-extended.png", "spritesheet-extended-clarity.png"),
        ("spritesheet-extended.png", "spritesheet-extended-clarity.webp"),
        ("spritesheet.png", "spritesheet-clarity.png"),
        ("spritesheet.png", "spritesheet-clarity.webp"),
    ]
    for src_name, dst_name in pairs:
        sharpen_rgba(FINAL / src_name, FINAL / dst_name)
        print(FINAL / dst_name)


if __name__ == "__main__":
    main()
