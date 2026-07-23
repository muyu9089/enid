import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
QA = ROOT / "qa"
CELL_W = 192
CELL_H = 208
ROW = 4


def restore_row(target_name: str, source_name: str) -> None:
    target = Image.open(FINAL / target_name).convert("RGBA")
    source = Image.open(FINAL / source_name).convert("RGBA")
    row = source.crop((0, ROW * CELL_H, CELL_W * 8, (ROW + 1) * CELL_H))
    target.paste(row, (0, ROW * CELL_H))
    if target_name.endswith(".webp"):
        target.save(FINAL / target_name, "WEBP", lossless=True, method=6, exact=True)
    else:
        target.save(FINAL / target_name, "PNG", optimize=True)


def restore_metadata() -> None:
    path = ROOT / "pet_request.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for row in data.get("rows", []):
        if row.get("state") == "jumping":
            row["purpose"] = "hover or playful jump"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def restore_preview() -> None:
    frames = []
    for frame_path in sorted((ROOT / "frames" / "jumping").glob("*.png")):
        cell = Image.open(frame_path).convert("RGBA")
        bg = Image.new("RGBA", cell.size, (255, 255, 255, 255))
        bg.alpha_composite(cell)
        frames.append(bg.resize((CELL_W * 2, CELL_H * 2), Image.Resampling.NEAREST))
    if frames:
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
    restore_row("spritesheet.png", "spritesheet.before-clarity.png")
    restore_row("spritesheet.webp", "spritesheet.before-clarity.webp")
    restore_row("spritesheet-extended.png", "spritesheet-extended.before-clarity.png")
    restore_row("spritesheet-extended.webp", "spritesheet-extended.before-clarity.webp")
    restore_metadata()
    restore_preview()
    print(json.dumps({"restored": "jumping", "row": ROW}, indent=2))


if __name__ == "__main__":
    main()
