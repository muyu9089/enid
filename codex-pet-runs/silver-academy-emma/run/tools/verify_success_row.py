import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
QA = ROOT / "qa"
CELL_W = 192
CELL_H = 208
ROW_INDEX = 8


def checker(size: tuple[int, int]) -> Image.Image:
    img = Image.new("RGBA", size, (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    tile = 16
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(224, 224, 224, 255))
    return img


def make_success_sheet() -> None:
    atlas = Image.open(FINAL / "spritesheet-extended.png").convert("RGBA")
    cells = []
    for col in range(6):
        cell = atlas.crop((col * CELL_W, ROW_INDEX * CELL_H, (col + 1) * CELL_W, (ROW_INDEX + 1) * CELL_H))
        bg = checker(cell.size)
        bg.alpha_composite(cell)
        cells.append(bg.resize((CELL_W * 2, CELL_H * 2), Image.Resampling.NEAREST))
    out = Image.new("RGBA", (CELL_W * 2 * 6, CELL_H * 2), (250, 250, 250, 255))
    for i, cell in enumerate(cells):
        out.alpha_composite(cell, (i * CELL_W * 2, 0))
    QA.mkdir(parents=True, exist_ok=True)
    out.save(QA / "success-row-contact.png")


def verify() -> dict:
    atlas = Image.open(FINAL / "spritesheet-extended.webp").convert("RGBA")
    result = {
        "file": str(FINAL / "spritesheet-extended.webp"),
        "size": atlas.size,
        "mode": atlas.mode,
        "transparent_rgb_residue_pixels": sum(
            1 for px in atlas.getdata() if px[3] == 0 and px[:3] != (0, 0, 0)
        ),
        "success_cells": [],
        "unused_success_cells_empty": True,
    }
    for col in range(8):
        cell = atlas.crop((col * CELL_W, ROW_INDEX * CELL_H, (col + 1) * CELL_W, (ROW_INDEX + 1) * CELL_H))
        nonempty = sum(1 for px in cell.getdata() if px[3] != 0)
        bbox = cell.getchannel("A").getbbox()
        result["success_cells"].append({"column": col, "nontransparent_pixels": nonempty, "bbox": bbox})
        if col >= 6 and nonempty:
            result["unused_success_cells_empty"] = False
    return result


def main() -> None:
    make_success_sheet()
    report = verify()
    (QA / "success-row-validation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
