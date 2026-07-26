import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
FRAMES = ROOT / "frames" / "jumping"
DECODED = ROOT / "decoded"
QA = ROOT / "qa"

CELL_W = 192
CELL_H = 208
ROW_INDEX = 4
FRAME_COUNT = 5

# Frame intent: crouch, straighten into takeoff, airborne, landing, crouch settle.
BOTTOM_TARGETS = [203, 198, 185, 198, 203]
SOURCE_FRAME_INDEXES = [0, 1, 2, 3, 4]
TARGET_WIDTH = 75


def save_image(img: Image.Image, path: Path) -> None:
    if path.suffix.lower() == ".webp":
        img.save(path, "WEBP", lossless=True, method=6, exact=True)
    else:
        img.save(path, "PNG", optimize=True)


def normalize_and_move(cell: Image.Image, target_bottom: int) -> Image.Image:
    cell = cell.convert("RGBA")
    bbox = cell.getchannel("A").getbbox()
    if bbox is None:
        raise RuntimeError("Empty jumping frame")

    sprite = cell.crop(bbox)
    if sprite.width != TARGET_WIDTH:
        scale = TARGET_WIDTH / sprite.width
        sprite = sprite.resize(
            (TARGET_WIDTH, max(1, round(sprite.height * scale))),
            Image.Resampling.LANCZOS,
        )

    x = (CELL_W - sprite.width) // 2
    y = target_bottom - sprite.height
    y = max(0, min(CELL_H - sprite.height, y))

    out = Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0))
    out.alpha_composite(sprite, (x, y))
    return out


def adjust_frames() -> list[Image.Image]:
    backups = FRAMES / "before-light-jump-adjust"
    backups.mkdir(exist_ok=True)
    current_frame_paths = sorted(path for path in FRAMES.glob("*.png") if path.parent == FRAMES)
    if len(current_frame_paths) != FRAME_COUNT:
        raise RuntimeError(f"Expected {FRAME_COUNT} jumping frames, found {len(current_frame_paths)}")

    source_frame_paths = sorted(backups.glob("*.png"))
    if len(source_frame_paths) != FRAME_COUNT:
        source_frame_paths = current_frame_paths

    adjusted = []
    for frame_path in current_frame_paths:
        backup = backups / frame_path.name
        if not backup.exists():
            Image.open(frame_path).save(backup)

    for i, frame_path in enumerate(current_frame_paths):
        source_path = source_frame_paths[SOURCE_FRAME_INDEXES[i]]
        cell = normalize_and_move(Image.open(source_path), BOTTOM_TARGETS[i])
        cell.save(frame_path)
        adjusted.append(cell)

    return adjusted


def write_decoded_strip(cells: list[Image.Image]) -> None:
    strip = Image.new("RGBA", (CELL_W * FRAME_COUNT, CELL_H), (0, 255, 255, 255))
    for i, cell in enumerate(cells):
        bg = Image.new("RGBA", (CELL_W, CELL_H), (0, 255, 255, 255))
        bg.alpha_composite(cell)
        strip.alpha_composite(bg, (i * CELL_W, 0))
    strip.save(DECODED / "jumping.png")


def write_preview(cells: list[Image.Image]) -> None:
    preview_dir = QA / "previews"
    preview_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    for cell in cells:
        bg = Image.new("RGBA", (CELL_W, CELL_H), (255, 255, 255, 255))
        bg.alpha_composite(cell)
        frames.append(bg.resize((CELL_W * 2, CELL_H * 2), Image.Resampling.NEAREST))

    frames[0].save(
        preview_dir / "jumping.gif",
        save_all=True,
        append_images=frames[1:],
        duration=417,
        loop=0,
        disposal=2,
    )


def replace_row(atlas_name: str, cells: list[Image.Image]) -> None:
    atlas_path = FINAL / atlas_name
    atlas = Image.open(atlas_path).convert("RGBA")
    y = ROW_INDEX * CELL_H
    atlas.paste(Image.new("RGBA", (CELL_W * 8, CELL_H), (0, 0, 0, 0)), (0, y))
    for i, cell in enumerate(cells):
        atlas.alpha_composite(cell, (i * CELL_W, y))
    save_image(atlas, atlas_path)


def update_prompt() -> None:
    prompt_path = ROOT / "prompts" / "rows" / "jumping.md"
    retry_path = ROOT / "prompts" / "row-retries" / "jumping.md"
    for path in (prompt_path, retry_path):
        text = path.read_text(encoding="utf-8")
        old = "State action: Hover jump loop: anticipation, lift, airborne peak, descent, and settle through body height."
        new = (
            "State action: In-place jump loop: knees bend for anticipation, legs gradually "
            "straighten into takeoff, airborne peak, landing, then knees bend again to absorb "
            "impact. Keep the character scale consistent; pose changes should come from the "
            "legs, not from resizing the model."
        )
        text = text.replace(old, new)
        old_retry = "Action: Hover jump loop: anticipation, lift, airborne peak, descent, and settle through body height."
        new_retry = (
            "Action: In-place jump loop: knees bend for anticipation, legs gradually "
            "straighten into takeoff, airborne peak, landing, then knees bend again to absorb "
            "impact. Keep the character scale consistent; pose changes should come from the "
            "legs, not from resizing the model."
        )
        text = text.replace(old_retry, new_retry)
        path.write_text(text, encoding="utf-8")


def main() -> None:
    cells = adjust_frames()
    write_decoded_strip(cells)
    write_preview(cells)
    for name in (
        "spritesheet.png",
        "spritesheet.webp",
        "spritesheet-extended.png",
        "spritesheet-extended.webp",
    ):
        replace_row(name, cells)
    update_prompt()

    report = []
    for i, cell in enumerate(cells):
        bbox = cell.getchannel("A").getbbox()
        report.append({"frame": i, "bbox": bbox, "bottom": bbox[3] if bbox else None})
    print(json.dumps({"adjusted": "jumping", "row": ROW_INDEX, "frames": report}, indent=2))


if __name__ == "__main__":
    main()
