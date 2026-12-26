#!/usr/bin/env python3
"""Bake the original AIRSKY headphone tuxedo-cat 1280x452 RGB565 background
into firmware/codex_pet/components/codex_pet/src/generated/angry_cat_assets.c.
"""
import pathlib
import sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS_C = ROOT / "firmware" / "codex_pet" / "components" / "codex_pet" / "src" / "generated" / "angry_cat_assets.c"
CW, CH = 1280, 452
BG_BYTES = CW * CH * 2


def seamless_fill_bg(src_strip: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Tile a clean wall+desk strip with alternating horizontal mirror for zero seams."""
    sw, sh = src_strip.size
    flipped = src_strip.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    out = Image.new("RGB", (target_w, target_h))
    x = 0
    idx = 0
    while x < target_w:
        tile = src_strip if (idx % 2 == 0) else flipped
        out.paste(tile, (x, 0))
        x += sw
        idx += 1
    return out


def blend_paste(canvas: Image.Image, patch: Image.Image, x0: int, y0: int, feather: int = 28) -> None:
    pw, ph = patch.size
    mask = Image.new("L", (pw, ph), 255)
    mpx = mask.load()
    for x in range(min(feather, pw // 2)):
        a = int(255 * (x + 1) / (feather + 1))
        for y in range(ph):
            mpx[x, y] = a
            mpx[pw - 1 - x, y] = a
    canvas.paste(patch, (x0, y0), mask)


def compose_1280x452(src_path: pathlib.Path) -> Image.Image:
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    px = im.load()
    desk_y = None
    for y in range(int(h * 0.55), int(h * 0.75)):
        dark = sum(1 for x in range(int(w * 0.28), int(w * 0.48)) if sum(px[x, y]) < 260)
        if dark > int(w * 0.14):
            desk_y = y
            break
    if desk_y is None:
        desk_y = int(h * 0.66)

    s = 296.0 / (desk_y * 0.94)
    nw, nh = int(round(w * s)), int(round(h * s))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    new_desk_y = int(round(desk_y * s))
    paste_y = 300 - new_desk_y

    # Extract a clean 140px-wide empty wall+desk strip from the open middle-left [260..400]
    clean_strip = res.crop((270, 0, 410, nh))
    canvas_tall = seamless_fill_bg(clean_strip, CW, nh)

    # 1. Paste mug + succulent cleanly at far-left (x=35..265), leaving x=340..460 completely open for mouse
    props_patch = res.crop((45, 0, 290, nh))
    blend_paste(canvas_tall, props_patch, 25, 0, feather=24)

    # 2. Paste the original headphone tuxedo cat centered at x=755
    cat_patch = res.crop((400, 0, nw - 110, nh))
    cat_x = 755 - int(round((nw * 0.655) - 400))
    blend_paste(canvas_tall, cat_patch, cat_x, 0, feather=28)

    # Crop vertically so new_desk_y lands at exact y=300
    canvas = Image.new("RGB", (CW, CH))
    canvas.paste(canvas_tall, (0, paste_y))

    # Draw crisp hand-drawn left-wall UI accents (matching angry_cat_scene.h coordinates)
    ink = (46, 34, 29)
    paper = (255, 248, 232)
    d = ImageDraw.Draw(canvas)
    # Keyboard icon at x=62..102, y=185..211
    d.rounded_rectangle([62, 185, 102, 211], radius=6, fill=paper, outline=ink, width=3)
    for kx in (70, 78, 86, 94):
        d.rectangle([kx - 2, 192, kx + 1, 195], fill=ink)
        d.rectangle([kx - 2, 199, kx + 1, 202], fill=ink)
    d.rectangle([72, 205, 92, 207], fill=ink)
    # Divider at x=228
    d.line([228, 184, 228, 212], fill=ink, width=3)
    # Mouse icon at x=250..274, y=183..213
    d.rounded_rectangle([250, 183, 274, 213], radius=11, fill=paper, outline=ink, width=3)
    d.line([251, 196, 273, 196], fill=ink, width=2)
    d.line([262, 184, 262, 196], fill=ink, width=2)
    # Theme selector pill outline at x=60..362, y=227..273
    d.rounded_rectangle([60, 227, 362, 273], radius=23, fill=paper, outline=ink, width=3)
    return canvas


def image_to_rgb565_le(img: Image.Image) -> bytes:
    px = img.load()
    out = bytearray(BG_BYTES)
    idx = 0
    for y in range(CH):
        for x in range(CW):
            r, g, b = px[x, y]
            v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            out[idx] = v & 0xFF
            out[idx + 1] = (v >> 8) & 0xFF
            idx += 2
    return bytes(out)


def patch_assets_c(assets_c: pathlib.Path, rgb565: bytes) -> None:
    lines = assets_c.read_text(encoding="latin1").splitlines(keepends=True)
    # Replace the first BG_BYTES encoded in C string literal lines after `cat_data[]`
    header_lines = []
    tail_lines = []
    seen = 0
    in_data = False
    for line in lines:
        if not in_data:
            header_lines.append(line)
            if "cat_data[]" in line:
                in_data = True
            continue
        if seen < BG_BYTES and line.startswith('"'):
            s = line.strip().strip('"').rstrip(";")
            raw = bytes.fromhex(s.replace("\\x", ""))
            if seen + len(raw) <= BG_BYTES:
                seen += len(raw)
                continue
            else:
                # Partial boundary line: keep remaining bytes after BG_BYTES
                rem = raw[BG_BYTES - seen :]
                seen = BG_BYTES
                enc = "".join(f"\\x{b:02x}" for b in rem)
                tail_lines.append(f'"{enc}"\n')
                continue
        tail_lines.append(line)

    assert seen == BG_BYTES, f"expected {BG_BYTES}, consumed {seen}"
    new_data_lines = []
    chunk = 128
    for i in range(0, BG_BYTES, chunk):
        part = rgb565[i : i + chunk]
        enc = "".join(f"\\x{b:02x}" for b in part)
        new_data_lines.append(f'"{enc}"\n')
    assets_c.write_text("".join(header_lines + new_data_lines + tail_lines), encoding="latin1")
    print(f"Patched {assets_c} with {BG_BYTES} bytes of original headphone cat RGB565 background")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: bake_airsky_cat.py <source_image> [--preview <out.png>] [--patch <assets.c>]")
        return 1
    src = pathlib.Path(sys.argv[1])
    img = compose_1280x452(src)
    if "--preview" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--preview") + 1])
        img.save(out)
        print("Saved preview:", out)
    if "--patch" in sys.argv:
        target = pathlib.Path(sys.argv[sys.argv.index("--patch") + 1])
        patch_assets_c(target, image_to_rgb565_le(img))
    elif "--preview" not in sys.argv:
        patch_assets_c(ASSETS_C, image_to_rgb565_le(img))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
