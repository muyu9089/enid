from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
QA = ROOT / "qa"


def checker(size: tuple[int, int]) -> Image.Image:
    img = Image.new("RGBA", size, (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    tile = 12
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(224, 224, 224, 255))
    return img


def crop_cell(src: Path, row: int, col: int) -> Image.Image:
    img = Image.open(src).convert("RGBA")
    cell = img.crop((col * 192, row * 208, (col + 1) * 192, (row + 1) * 208))
    bg = checker(cell.size)
    bg.alpha_composite(cell)
    return bg.resize((384, 416), Image.Resampling.NEAREST)


def main() -> None:
    samples = [(0, 0), (3, 1), (9, 4), (10, 4)]
    before = FINAL / "spritesheet-extended.before-clarity.png"
    after = FINAL / "spritesheet-extended.png"
    margin = 24
    label_h = 32
    w = margin * 3 + 384 * 2
    h = margin * 2 + label_h + len(samples) * 416 + (len(samples) - 1) * margin
    out = Image.new("RGBA", (w, h), (250, 250, 250, 255))
    draw = ImageDraw.Draw(out)
    draw.text((margin, margin), "before", fill=(30, 30, 30, 255))
    draw.text((margin * 2 + 384, margin), "after", fill=(30, 30, 30, 255))
    y = margin + label_h
    for row, col in samples:
        out.alpha_composite(crop_cell(before, row, col), (margin, y))
        out.alpha_composite(crop_cell(after, row, col), (margin * 2 + 384, y))
        y += 416 + margin
    QA.mkdir(parents=True, exist_ok=True)
    out.save(QA / "clarity-comparison.png")
    print(QA / "clarity-comparison.png")


if __name__ == "__main__":
    main()
