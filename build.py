"""
AstroBrowse photo builder.

Put your full-resolution JPGs in the  originals/  folder, then run:

    python build.py

For every new photo it creates a web-sized copy in photos/
(plus a small thumbnail in photos/thumbs/) and adds it to photos.json.
Your originals are never published: originals/ is excluded from git.

Options:
    python build.py --rebuild    re-make every web copy (e.g. after changing
                                 the watermark text or size below)

To change a photo's title or description, edit photos.json by hand.
To remove a photo, delete its entry from photos.json and its two files
from photos/ and photos/thumbs/.
"""

import json
import re
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

# ---- Settings you may want to change ------------------------------------
# Your photos already carry your own watermark, so none is added here.
# To add an extra one, put text in the quotes, e.g. "\u00a9 Your Name".
WATERMARK_TEXT = ""
WEB_MAX_SIZE = 1600      # longest side of the image people see, in pixels
THUMB_MAX_SIZE = 600     # longest side of the gallery thumbnails
JPEG_QUALITY = 80
# -------------------------------------------------------------------------

ROOT = Path(__file__).parent
ORIGINALS = ROOT / "originals"
PHOTOS = ROOT / "photos"
THUMBS = PHOTOS / "thumbs"
MANIFEST = ROOT / "photos.json"


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "photo"


def title_from_filename(stem: str) -> str:
    return re.sub(r"[_\-]+", " ", stem).strip().title()


def load_font(size: int):
    for candidate in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf",
                      "/System/Library/Fonts/Helvetica.ttc",
                      "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def watermark(img: Image.Image) -> Image.Image:
    """Corner mark plus a faint repeated diagonal pattern across the image."""
    img = img.convert("RGBA")
    w, h = img.size

    # Faint tiled diagonal text, hard to crop or clone out.
    tile_font = load_font(max(14, w // 40))
    layer = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    step_x = max(200, w // 4)
    step_y = max(120, h // 6)
    for y in range(0, h * 2, step_y):
        offset = (y // step_y % 2) * step_x // 2
        for x in range(-step_x, w * 2, step_x):
            d.text((x + offset, y), WATERMARK_TEXT, font=tile_font,
                   fill=(255, 255, 255, 28))
    layer = layer.rotate(30, resample=Image.BICUBIC)
    left, top = (layer.width - w) // 2, (layer.height - h) // 2
    img = Image.alpha_composite(img, layer.crop((left, top, left + w, top + h)))

    # Clear mark in the bottom-right corner.
    corner_font = load_font(max(16, w // 45))
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), WATERMARK_TEXT, font=corner_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    margin = max(10, w // 80)
    pos = (w - tw - margin, h - th - margin * 1.5)
    d.text((pos[0] + 2, pos[1] + 2), WATERMARK_TEXT, font=corner_font,
           fill=(0, 0, 0, 140))
    d.text(pos, WATERMARK_TEXT, font=corner_font, fill=(255, 255, 255, 170))
    return img.convert("RGB")


def make_copy(src: Path, dest: Path, max_size: int, mark: bool) -> tuple[int, int]:
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((max_size, max_size), Image.LANCZOS)
        if mark and WATERMARK_TEXT:
            im = watermark(im)
        # Saved without EXIF/metadata.
        im.save(dest, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
        return im.size


def main() -> None:
    rebuild = "--rebuild" in sys.argv
    ORIGINALS.mkdir(exist_ok=True)
    THUMBS.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else []
    by_source = {p["source"]: p for p in manifest}
    used_slugs = {p["file"].rsplit(".", 1)[0] for p in manifest}

    sources = sorted(p for p in ORIGINALS.iterdir()
                     if p.suffix.lower() in (".jpg", ".jpeg"))
    added = updated = 0

    for src in sources:
        entry = by_source.get(src.name)
        if entry and not rebuild:
            files_present = ((PHOTOS / entry["file"]).exists()
                             and (THUMBS / entry["file"]).exists())
            if files_present:
                continue

        if entry:
            filename = entry["file"]
        else:
            slug, n = slugify(src.stem), 2
            base = slug
            while slug in used_slugs:
                slug, n = f"{base}-{n}", n + 1
            used_slugs.add(slug)
            filename = f"{slug}.jpg"

        print(f"Processing {src.name} ...")
        width, height = make_copy(src, PHOTOS / filename, WEB_MAX_SIZE, mark=True)
        make_copy(src, THUMBS / filename, THUMB_MAX_SIZE, mark=True)

        if entry:
            entry.update(width=width, height=height)
            updated += 1
        else:
            manifest.append({
                "source": src.name,
                "file": filename,
                "title": title_from_filename(src.stem),
                "description": "",
                "added": date.today().isoformat(),
                "width": width,
                "height": height,
            })
            added += 1

    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"Done: {added} added, {updated} rebuilt, {len(manifest)} photos in gallery.")
    if not sources:
        print("No JPGs found in originals/. Copy your photos there and run again.")


if __name__ == "__main__":
    main()
