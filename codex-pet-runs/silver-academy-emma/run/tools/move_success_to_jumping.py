import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
QA = ROOT / "qa"
CELL_W = 192
CELL_H = 208
SUCCESS_FRAMES = ROOT / "frames" / "review"
SOURCE_BASE = FINAL / "spritesheet-extended.before-clarity.png"
SOURCE_STANDARD_BASE = FINAL / "spritesheet.before-clarity.png"


def copy_row(src: Image.Image, dst: Image.Image, row: int) -> None:
    box = (0, row * CELL_H, CELL_W * 8, (row + 1) * CELL_H)
    dst.paste(src.crop(box), (0, row * CELL_H))


def write_success_row(dst: Image.Image, row: int) -> None:
    clear = Image.new("RGBA", (CELL_W * 8, CELL_H), (0, 0, 0, 0))
    dst.paste(clear, (0, row * CELL_H))
    for i in range(6):
        frame = Image.open(SUCCESS_FRAMES / f"{i:02d}.png").convert("RGBA")
        dst.alpha_composite(frame, (i * CELL_W, row * CELL_H))


def save_atlas(img: Image.Image, name: str) -> None:
    target = FINAL / name
    if target.suffix.lower() == ".webp":
        img.save(target, "WEBP", lossless=True, method=6, exact=True)
    else:
        img.save(target, "PNG", optimize=True)


def make_outputs() -> None:
    extended = Image.open(SOURCE_BASE).convert("RGBA")
    standard = Image.open(SOURCE_STANDARD_BASE).convert("RGBA")

    # Restore review from the original-brightness source, then put success on jumping.
    copy_row(Image.open(SOURCE_BASE).convert("RGBA"), extended, 8)
    copy_row(Image.open(SOURCE_STANDARD_BASE).convert("RGBA"), standard, 8)
    write_success_row(extended, 4)
    write_success_row(standard, 4)

    save_atlas(extended, "spritesheet-extended.png")
    save_atlas(extended, "spritesheet-extended.webp")
    save_atlas(standard, "spritesheet.png")
    save_atlas(standard, "spritesheet.webp")


def update_metadata() -> None:
    request_path = ROOT / "pet_request.json"
    data = json.loads(request_path.read_text(encoding="utf-8"))
    for row in data.get("rows", []):
        if row.get("state") == "jumping":
            row["purpose"] = "success celebration after a completed task"
        if row.get("state") == "review":
            row["purpose"] = "ready or completed output review"
    request_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def make_jumping_preview() -> None:
    frames = []
    for i in range(6):
        cell = Image.open(SUCCESS_FRAMES / f"{i:02d}.png").convert("RGBA")
        bg = Image.new("RGBA", cell.size, (255, 255, 255, 255))
        bg.alpha_composite(cell)
        frames.append(bg.resize((CELL_W * 2, CELL_H * 2), Image.Resampling.NEAREST))
    preview_dir = QA / "previews"
    preview_dir.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        preview_dir / "jumping.gif",
        save_all=True,
        append_images=frames[1:],
        duration=417,
        loop=0,
        disposal=2,
    )


def main() -> None:
    make_outputs()
    update_metadata()
    make_jumping_preview()
    print(json.dumps({"success_row": "jumping", "row": 4, "frames": 6}, indent=2))


if __name__ == "__main__":
    main()
