from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
QA = ROOT / "qa"
CELL_W = 192
CELL_H = 208
ROWS = 11
COLS = 8


def checker(size: tuple[int, int]) -> Image.Image:
    img = Image.new("RGBA", size, (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    tile = 16
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(224, 224, 224, 255))
    return img


def main() -> None:
    atlas = Image.open(FINAL / "spritesheet-extended.png").convert("RGBA")
    out = Image.new("RGBA", (COLS * CELL_W, ROWS * CELL_H), (250, 250, 250, 255))
    for row in range(ROWS):
        for col in range(COLS):
            cell = atlas.crop((col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H))
            bg = checker((CELL_W, CELL_H))
            bg.alpha_composite(cell)
            out.alpha_composite(bg, (col * CELL_W, row * CELL_H))
    QA.mkdir(parents=True, exist_ok=True)
    out.save(QA / "contact-sheet-extended-success.png")
    print(QA / "contact-sheet-extended-success.png")


if __name__ == "__main__":
    main()
