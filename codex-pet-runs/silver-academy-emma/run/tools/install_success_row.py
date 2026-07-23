import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "final"
FRAMES = ROOT / "frames" / "review"
QA = ROOT / "qa"
SOURCE = ROOT / "decoded" / "success-source.png"

CELL_W = 192
CELL_H = 208
ROW_INDEX = 8
FRAME_COUNT = 6
KEY = np.array([0, 255, 255], dtype=np.int16)


def foreground_mask(img: Image.Image) -> np.ndarray:
    rgba = np.array(img.convert("RGBA"))
    rgb = rgba[:, :, :3].astype(np.int16)
    alpha = rgba[:, :, 3]
    dist = np.abs(rgb - KEY).sum(axis=2)
    return (alpha > 0) & (dist > 80)


def components(mask: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    seen = np.zeros(mask.shape, dtype=bool)
    h, w = mask.shape
    out = []
    for y in range(h):
        xs = np.flatnonzero(mask[y] & ~seen[y])
        for start_x in xs:
            if seen[y, start_x] or not mask[y, start_x]:
                continue
            q = deque([(start_x, y)])
            seen[y, start_x] = True
            min_x = max_x = start_x
            min_y = max_y = y
            area = 0
            while q:
                x, yy = q.popleft()
                area += 1
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, yy)
                max_y = max(max_y, yy)
                for nx, ny in ((x + 1, yy), (x - 1, yy), (x, yy + 1), (x, yy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((nx, ny))
            if area > 2000:
                out.append((min_x, min_y, max_x + 1, max_y + 1, area))
    return sorted(out, key=lambda item: item[0])


def key_to_alpha(crop: Image.Image) -> Image.Image:
    rgba = np.array(crop.convert("RGBA"))
    rgb = rgba[:, :, :3].astype(np.int16)
    dist = np.abs(rgb - KEY).sum(axis=2)
    alpha = np.where(dist <= 80, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = alpha
    rgba[alpha == 0, :3] = 0
    return Image.fromarray(rgba, "RGBA")


def extract_cells() -> list[Image.Image]:
    src = Image.open(SOURCE).convert("RGBA")
    comps = components(foreground_mask(src))
    if len(comps) != FRAME_COUNT:
        raise RuntimeError(f"Expected {FRAME_COUNT} poses, found {len(comps)}: {comps}")

    cells = []
    bottom_targets = [203, 190, 203, 203, 199, 203]
    for i, (x0, y0, x1, y1, _area) in enumerate(comps):
        pad = 10
        crop = src.crop(
            (
                max(0, x0 - pad),
                max(0, y0 - pad),
                min(src.width, x1 + pad),
                min(src.height, y1 + pad),
            )
        )
        sprite = key_to_alpha(crop)
        bbox = sprite.getchannel("A").getbbox()
        if bbox is None:
            raise RuntimeError(f"Empty extracted pose {i}")
        sprite = sprite.crop(bbox)
        max_w = 180
        max_h = 198
        scale = min(max_w / sprite.width, max_h / sprite.height)
        size = (max(1, round(sprite.width * scale)), max(1, round(sprite.height * scale)))
        sprite = sprite.resize(size, Image.Resampling.LANCZOS)

        cell = Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0))
        x = (CELL_W - sprite.width) // 2
        y = bottom_targets[i] - sprite.height
        y = max(0, min(CELL_H - sprite.height, y))
        cell.alpha_composite(sprite, (x, y))
        cells.append(cell)
    return cells


def save_review_assets(cells: list[Image.Image]) -> None:
    FRAMES.mkdir(parents=True, exist_ok=True)
    for i, cell in enumerate(cells):
        cell.save(FRAMES / f"{i:02d}.png")

    strip = Image.new("RGBA", (CELL_W * FRAME_COUNT, CELL_H), (0, 255, 255, 255))
    for i, cell in enumerate(cells):
        bg = Image.new("RGBA", (CELL_W, CELL_H), (0, 255, 255, 255))
        bg.alpha_composite(cell)
        strip.alpha_composite(bg, (i * CELL_W, 0))
    strip.save(ROOT / "decoded" / "review.png")

    preview_frames = []
    for cell in cells:
        bg = Image.new("RGBA", (CELL_W, CELL_H), (255, 255, 255, 255))
        bg.alpha_composite(cell)
        preview_frames.append(bg.resize((CELL_W * 2, CELL_H * 2), Image.Resampling.NEAREST))
    QA.mkdir(parents=True, exist_ok=True)
    preview_frames[0].save(
        QA / "previews" / "success.gif",
        save_all=True,
        append_images=preview_frames[1:],
        duration=417,
        loop=0,
        disposal=2,
    )
    preview_frames[0].save(
        QA / "previews" / "review.gif",
        save_all=True,
        append_images=preview_frames[1:],
        duration=417,
        loop=0,
        disposal=2,
    )


def replace_row(atlas_name: str, out_name: str, cells: list[Image.Image]) -> None:
    atlas = Image.open(FINAL / atlas_name).convert("RGBA")
    y = ROW_INDEX * CELL_H
    clear = Image.new("RGBA", (CELL_W * 8, CELL_H), (0, 0, 0, 0))
    atlas.paste(clear, (0, y))
    for i, cell in enumerate(cells):
        atlas.alpha_composite(cell, (i * CELL_W, y))
    target = FINAL / out_name
    if target.suffix.lower() == ".webp":
        atlas.save(target, "WEBP", lossless=True, method=6, exact=True)
    else:
        atlas.save(target, "PNG", optimize=True)


def update_metadata() -> None:
    request_path = ROOT / "pet_request.json"
    data = json.loads(request_path.read_text(encoding="utf-8"))
    for row in data.get("rows", []):
        if row.get("state") == "review":
            row["purpose"] = "success celebration after a completed task"
    request_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    cells = extract_cells()
    save_review_assets(cells)
    backups = [
        ("spritesheet.png", "spritesheet.before-success.png"),
        ("spritesheet.webp", "spritesheet.before-success.webp"),
        ("spritesheet-extended.png", "spritesheet-extended.before-success.png"),
        ("spritesheet-extended.webp", "spritesheet-extended.before-success.webp"),
    ]
    for src, dst in backups:
        dst_path = FINAL / dst
        if not dst_path.exists():
            Image.open(FINAL / src).save(dst_path)

    replace_row("spritesheet.png", "spritesheet.png", cells)
    replace_row("spritesheet.png", "spritesheet.webp", cells)
    replace_row("spritesheet-extended.png", "spritesheet-extended.png", cells)
    replace_row("spritesheet-extended.png", "spritesheet-extended.webp", cells)
    update_metadata()
    print(json.dumps({"installed_frames": FRAME_COUNT, "row": ROW_INDEX}, indent=2))


if __name__ == "__main__":
    main()
