#!/usr/bin/env python3
"""Composite the Nano Banana original headphone black cat onto our 4x-supersampled
warm Japanese hand-drawn cream wall + honey-oak desk (1280x452) and bake into
angry_cat_assets.c.
"""
import math
import pathlib
import random
import sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS_C = ROOT / "firmware" / "codex_pet" / "components" / "codex_pet" / "src" / "generated" / "angry_cat_assets.c"
CW, CH = 1280, 452
BG_BYTES = CW * CH * 2
S = 4


def sc(v):
    return int(round(v * S))


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def draw_sparkle(d, cx, cy, r, fill):
    poly = []
    for i in range(8):
        ang = i * math.pi / 4.0
        rad = r if i % 2 == 0 else r * 0.34
        poly.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts(poly), fill=fill)


def render_desk_base(wall_rgb) -> Image.Image:
    W, H = CW * S, CH * S
    img = Image.new("RGB", (W, H), wall_rgb)
    d = ImageDraw.Draw(img)
    ink = (46, 34, 29)
    paper = (255, 248, 232)

    # Honey-oak wooden desk (y=300..452)
    for y in range(sc(300), H, 4):
        t = (y - sc(300)) / sc(152)
        r = int(239 - 18 * t)
        g = int(184 - 22 * t)
        b = int(116 - 20 * t)
        d.rectangle([0, y, W, y + 4], fill=(r, g, b))
    rng = random.Random(42)
    for _ in range(38):
        gy = rng.uniform(308, 446)
        gx0 = rng.uniform(-40, 1180)
        glen = rng.uniform(110, 340)
        gc = (212, 152, 86) if rng.random() > 0.35 else (246, 198, 134)
        gw = rng.uniform(1.4, 2.8)
        d.line(pts([(gx0, gy), (gx0 + glen, gy + rng.uniform(-1.5, 1.5))]), fill=gc, width=sc(gw))

    # Warm storybook sparkles on cream wall
    draw_sparkle(d, 56, 44, 15, (255, 156, 56))
    draw_sparkle(d, 456, 128, 13, (255, 214, 72))
    draw_sparkle(d, 424, 166, 7, (255, 214, 72))
    draw_sparkle(d, 1008, 72, 14, (255, 214, 72))

    # Left-wall hand-drawn UI accents (keyboard icon, divider, mouse icon, theme pill)
    d.rounded_rectangle([sc(62), sc(185), sc(102), sc(211)], radius=sc(6), fill=paper, outline=ink, width=sc(3))
    for kx in (70, 78, 86, 94):
        d.rectangle([sc(kx - 2), sc(192), sc(kx + 1), sc(195)], fill=ink)
        d.rectangle([sc(kx - 2), sc(199), sc(kx + 1), sc(202)], fill=ink)
    d.rectangle([sc(72), sc(205), sc(92), sc(207)], fill=ink)
    d.line(pts([(228, 184), (228, 212)]), fill=ink, width=sc(3))
    d.rounded_rectangle([sc(250), sc(183), sc(274), sc(213)], radius=sc(11), fill=paper, outline=ink, width=sc(3))
    d.line(pts([(251, 196), (273, 196)]), fill=ink, width=sc(2))
    d.line(pts([(262, 184), (262, 196)]), fill=ink, width=sc(2))
    d.rounded_rectangle([sc(60), sc(227), sc(362), sc(273)], radius=sc(23), fill=paper, outline=ink, width=sc(3))

    # Far-left desk props: Mint-green crescent coffee mug + tiny potted succulent (x=42..268)
    d.ellipse([sc(58), sc(412), sc(178), sc(436)], fill=(196, 136, 76))
    d.ellipse([sc(184), sc(414), sc(268), sc(434)], fill=(196, 136, 76))
    d.ellipse([sc(42), sc(348), sc(90), sc(404)], fill=(134, 194, 178), outline=ink, width=sc(4))
    d.ellipse([sc(54), sc(360), sc(80), sc(392)], fill=(230, 172, 106), outline=ink, width=sc(3))
    d.rounded_rectangle([sc(68), sc(326), sc(170), sc(424)], radius=sc(22), fill=(144, 206, 188), outline=ink, width=sc(4))
    d.rounded_rectangle([sc(146), sc(336), sc(166), sc(418)], radius=sc(10), fill=(118, 182, 165))
    d.ellipse([sc(68), sc(314), sc(170), sc(344)], fill=(166, 222, 206), outline=ink, width=sc(4))
    d.ellipse([sc(78), sc(321), sc(160), sc(339)], fill=(96, 56, 36), outline=ink, width=sc(2.5))
    d.ellipse([sc(104), sc(364), sc(136), sc(396)], fill=(255, 252, 242))
    d.ellipse([sc(114), sc(361), sc(142), sc(391)], fill=(144, 206, 188))
    draw_sparkle(d, 132, 372, 5.5, (255, 252, 242))

    pot_poly = [(194, 382), (256, 382), (248, 424), (202, 424)]
    d.polygon(pts(pot_poly), fill=(198, 118, 82), outline=ink)
    d.line(pts(pot_poly + [pot_poly[0]]), fill=ink, width=sc(3.5), joint="curve")
    d.rounded_rectangle([sc(188), sc(370), sc(262), sc(386)], radius=sc(5), fill=(214, 134, 96), outline=ink, width=sc(3.5))
    leaves = [
        (225, 368, -28, -14, (98, 168, 112)),
        (225, 368, 28, -14, (98, 168, 112)),
        (225, 366, -20, -26, (118, 188, 126)),
        (225, 366, 20, -26, (118, 188, 126)),
        (225, 364, 0, -34, (136, 204, 138)),
        (225, 368, -10, -16, (150, 214, 146)),
        (225, 368, 10, -16, (150, 214, 146)),
    ]
    for lx, ly, dx, dy, col in leaves:
        mx, my = lx + dx * 0.5, ly + dy * 0.5
        nx, ny = -dy * 0.28, dx * 0.28
        leaf = [(lx, ly), (mx + nx, my + ny), (lx + dx, ly + dy), (mx - nx, my - ny)]
        d.polygon(pts(leaf), fill=col)
        d.line(pts(leaf + [leaf[0]]), fill=ink, width=sc(3), joint="curve")

    return img.resize((CW, CH), Image.Resampling.LANCZOS)


def compose_nano_cat(cat_path: pathlib.Path) -> Image.Image:
    cat = Image.open(cat_path).convert("RGB")
    cw_src, ch_src = cat.size
    # Sample exact cream background color from top-left corner of Nano Banana image so blend is 100% invisible!
    wall_rgb = cat.getpixel((12, 12))
    canvas = render_desk_base(wall_rgb)

    # Crop tight around the cat horizontally/vertically:
    # In the 1:1 Nano Banana bust, top of headphone is ~12% down, bottom of image is 100% (shoulders).
    # We want the cat to sit from y=2 to y=300 (height=298px), stretched slightly wider (+14%)
    # to match the iconic wide-cheeked 1280x452 desk-pet silhouette (shoulders covering x=625..885)!
    crop_top = int(ch_src * 0.08)
    cat_crop = cat.crop((0, crop_top, cw_src, ch_src))
    target_h = 298
    target_w = int(round(target_h * (cat_crop.width / cat_crop.height) * 1.18))
    cat_res = cat_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Soft alpha mask removing only near-exact cream background pixels so sparkles/wall stay clean
    rgba = cat_res.convert("RGBA")
    px = rgba.load()
    wr, wg, wb = wall_rgb
    for y in range(target_h):
        for x in range(target_w):
            r, g, b, _ = px[x, y]
            dist = abs(r - wr) + abs(g - wg) + abs(b - wb)
            if dist < 24:
                px[x, y] = (r, g, b, 0)
            elif dist < 52:
                a = int(255 * (dist - 24) / 28)
                px[x, y] = (r, g, b, a)

    paste_x = 755 - target_w // 2
    paste_y = 300 - target_h
    base_rgba = canvas.convert("RGBA")
    base_rgba.alpha_composite(rgba, (paste_x, paste_y))
    out = base_rgba.convert("RGB")

    # Crisp dark-brown desk horizon line ON TOP at y=300 so cat sits cleanly behind desk!
    d = ImageDraw.Draw(out)
    d.rectangle([0, 299, CW, 301], fill=(46, 34, 29))
    print(f"Composed Nano Banana cat: target={target_w}x{target_h} at ({paste_x},{paste_y}), wall={wall_rgb}")
    return out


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
    header_lines, tail_lines = [], []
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
                rem = raw[BG_BYTES - seen :]
                seen = BG_BYTES
                enc = "".join(f"\\x{b:02x}" for b in rem)
                tail_lines.append(f'"{enc}"\n')
                continue
        tail_lines.append(line)
    assert seen == BG_BYTES, f"expected {BG_BYTES}, consumed {seen}"
    new_data_lines = [
        '"' + "".join(f"\\x{b:02x}" for b in rgb565[i : i + 128]) + '"\n'
        for i in range(0, BG_BYTES, 128)
    ]
    assets_c.write_text("".join(header_lines + new_data_lines + tail_lines), encoding="latin1")
    print(f"Patched {assets_c} with {BG_BYTES} bytes of Nano Banana warm desk cat")


def main() -> int:
    src = pathlib.Path(sys.argv[1])
    img = compose_nano_cat(src)
    if "--preview" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--preview") + 1])
        img.save(out)
        print("Saved preview:", out)
    if "--patch" in sys.argv:
        target = pathlib.Path(sys.argv[sys.argv.index("--patch") + 1])
        patch_assets_c(target, image_to_rgb565_le(img))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
