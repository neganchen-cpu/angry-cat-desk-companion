#!/usr/bin/env python3
"""Render the 100% original AIRSKY Futuristic Cyber Cat 1280x452 RGB565 background
at 4x supersampling (5120x1808 -> Lanczos 1280x452).

Design:
- Midnight cyber-tech cockpit wall (#0B1020 -> #131D35) with subtle perspective grid & neon rim glow
- Brushed dark-carbon desk (y=300..452) with glowing neon-cyan edge strip
- Left wall: glowing cyber HUD accents for clock, key/click counters, theme selector
- Bottom-left desk: futuristic glowing energy tumbler + mini holo-crystal cube
- Hero center (cx=755, width ~440px): bold obsidian-navy mecha/cyber cat head & armored shoulders,
  glowing cyan cyber-ears, sleek dark visor faceplate (firmware renders 5-stage live LED eyes & mouth!),
  wide armored shoulders covering x=600..910 for natural short cyber-paws.
"""
import math
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS_C = ROOT / "firmware" / "codex_pet" / "components" / "codex_pet" / "src" / "generated" / "angry_cat_assets.c"
CW, CH = 1280, 452
BG_BYTES = CW * CH * 2
S = 4


def sc(v):
    return int(round(v * S))


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def cubic_bezier(p0, p1, p2, p3, steps=40):
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def draw_glow_layer(base_img: Image.Image, draw_fn, blur_r: float) -> Image.Image:
    layer = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    layer = layer.filter(ImageFilter.GaussianBlur(radius=blur_r * S))
    out = base_img.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def render_cyber_cat() -> Image.Image:
    W, H = CW * S, CH * S
    img = Image.new("RGB", (W, H), (11, 16, 32))
    d = ImageDraw.Draw(img)

    # 1. Deep midnight sci-fi gradient wall (y=0..300)
    for y in range(0, sc(300), 4):
        t = y / sc(300)
        r = int(10 + 11 * t)
        g = int(15 + 17 * t)
        b = int(30 + 28 * t)
        d.rectangle([0, y, W, y + 4], fill=(r, g, b))

    # Subtle cyber tech grid lines on wall
    grid_col = (24, 42, 72)
    for gx in range(0, CW, 48):
        d.line([(sc(gx), 0), (sc(gx), sc(300))], fill=grid_col, width=sc(1))
    for gy in range(0, 300, 48):
        d.line([(0, sc(gy)), (W, sc(gy))], fill=grid_col, width=sc(1))

    # Ambient cyber backlight halos behind cat & desk
    def ambient_glow(gd):
        gd.ellipse([sc(490), sc(20), sc(1020), sc(320)], fill=(0, 210, 255, 58))
        gd.ellipse([sc(580), sc(70), sc(930), sc(280)], fill=(128, 60, 255, 52))
        gd.ellipse([sc(30), sc(270), sc(250), sc(420)], fill=(0, 230, 255, 42))
        gd.rectangle([0, sc(294), W, sc(308)], fill=(0, 225, 255, 95))

    img = draw_glow_layer(img, ambient_glow, blur_r=26)
    d = ImageDraw.Draw(img)

    # 2. Sleek dark-carbon metallic desk (y=300..452)
    for y in range(sc(300), H, 4):
        t = (y - sc(300)) / sc(152)
        r = int(20 + 10 * t)
        g = int(28 + 12 * t)
        b = int(46 + 18 * t)
        d.rectangle([0, y, W, y + 4], fill=(r, g, b))

    # Perspective cyber floor/desk grid lines
    for i in range(-8, 12):
        x_top = 640 + i * 95
        x_bot = 640 + i * 165
        d.line(pts([(x_top, 302), (x_bot, 452)]), fill=(34, 52, 82), width=sc(1.5))
    for gy in (336, 378, 426):
        d.line([(0, sc(gy)), (W, sc(gy))], fill=(30, 46, 74), width=sc(1.5))

    # Glowing neon-cyan desk horizon edge strip at y=300
    d.rectangle([0, sc(298), W, sc(302.5)], fill=(0, 232, 255))
    d.rectangle([0, sc(299.2), W, sc(301.0)], fill=(205, 252, 255))

    # 3. Left-wall sleek cyber HUD frame accents (for Clock / Key-Click / Theme Pill)
    cyan = (0, 230, 255)
    cyan_dim = (38, 118, 164)
    hud_bg = (16, 26, 48)
    # Keyboard icon at x=62..102, y=185..211
    d.rounded_rectangle([sc(62), sc(185), sc(102), sc(211)], radius=sc(6), fill=hud_bg, outline=cyan, width=sc(2.5))
    for kx in (70, 78, 86, 94):
        d.rectangle([sc(kx - 2), sc(192), sc(kx + 1), sc(195)], fill=cyan)
        d.rectangle([sc(kx - 2), sc(199), sc(kx + 1), sc(202)], fill=cyan)
    d.rectangle([sc(72), sc(205), sc(92), sc(207)], fill=cyan)
    # Divider at x=228
    d.line(pts([(228, 184), (228, 212)]), fill=cyan_dim, width=sc(2.5))
    # Mouse icon at x=250..274, y=183..213
    d.rounded_rectangle([sc(250), sc(183), sc(274), sc(213)], radius=sc(11), fill=hud_bg, outline=cyan, width=sc(2.5))
    d.line(pts([(251, 196), (273, 196)]), fill=cyan, width=sc(2))
    d.line(pts([(262, 184), (262, 196)]), fill=cyan, width=sc(2))
    # Theme selector pill outline at x=60..362, y=227..273
    d.rounded_rectangle([sc(60), sc(227), sc(362), sc(273)], radius=sc(23), fill=hud_bg, outline=cyan_dim, width=sc(2.5))

    # 4. Far-left desk prop: Futuristic Cyber Energy Mug + Floating Holo-Core (x=48..258)
    d.ellipse([sc(58), sc(412), sc(172), sc(434)], fill=(8, 14, 28))
    d.ellipse([sc(184), sc(414), sc(258), sc(432)], fill=(8, 14, 28))
    # Sleek matte-dark cyber tumbler mug
    d.ellipse([sc(44), sc(350), sc(86), sc(402)], fill=(24, 34, 56), outline=cyan_dim, width=sc(3))
    d.ellipse([sc(56), sc(361), sc(78), sc(391)], fill=(24, 34, 56))
    d.rounded_rectangle([sc(68), sc(326), sc(166), sc(422)], radius=sc(18), fill=(26, 36, 58), outline=cyan_dim, width=sc(3))
    d.ellipse([sc(68), sc(314), sc(166), sc(342)], fill=(38, 52, 80), outline=cyan, width=sc(2.5))
    d.ellipse([sc(78), sc(321), sc(156), sc(337)], fill=(0, 178, 210))
    # Glowing cyan energy level bars on mug
    for i, by in enumerate((356, 372, 388)):
        d.rounded_rectangle([sc(94), sc(by), sc(140), sc(by + 8)], radius=sc(4), fill=(0, 232, 255) if i < 2 else (255, 62, 152))

    # Mini futuristic holo-dock + glowing geometric crystal on desk (x=190..252)
    d.rounded_rectangle([sc(190), sc(402), sc(252), sc(422)], radius=sc(6), fill=(26, 38, 62), outline=cyan_dim, width=sc(2.5))
    d.rectangle([sc(198), sc(400), sc(244), sc(404)], fill=cyan)
    crystal = [(221, 342), (242, 370), (221, 394), (200, 370)]
    d.polygon(pts(crystal), fill=(22, 196, 232), outline=(190, 252, 255))
    d.line(pts([(221, 342), (221, 394)]), fill=(180, 250, 255), width=sc(2))
    d.line(pts([(200, 370), (242, 370)]), fill=(140, 238, 255), width=sc(1.8))

    # =========================================================================
    # 5. HERO CHARACTER: FUTURISTIC CYBER CAT (cx=755, width ~440px, y=18..300)
    #    - Sleek obsidian-titanium armor head & wide shoulders (x=598..912)
    #    - Glowing cyan cyber-ears + sleek side audio pods
    #    - Curved glossy dark visor screen (x=602..908, y=106..234)
    #      where firmware renders 5-stage live expressive neon LED eyes & mouth!
    # =========================================================================
    cx = 755
    shell_dark = (22, 28, 44)
    shell_mid = (34, 44, 68)
    shell_hi = (56, 72, 108)
    outline = (8, 12, 22)
    neon_pink = (255, 46, 147)

    # 5a. Wide Futuristic Armored Shoulders / Tech Collar (x=596..914, y=224..299)
    torso = [(596, 299), (608, 240), (664, 222), (846, 222), (902, 240), (914, 299)]
    d.polygon(pts(torso), fill=shell_dark)
    d.line(pts(torso), fill=outline, width=sc(4), joint="curve")
    # Armored shoulder pauldrons with neon cyan trim
    pauldron_l = [(604, 288), (614, 246), (674, 238), (682, 296)]
    pauldron_r = [(906, 288), (896, 246), (836, 238), (828, 296)]
    d.polygon(pts(pauldron_l), fill=shell_mid, outline=outline)
    d.polygon(pts(pauldron_r), fill=shell_mid, outline=outline)
    d.line(pts([(618, 252), (668, 246)]), fill=cyan, width=sc(3.5))
    d.line(pts([(892, 252), (842, 246)]), fill=cyan, width=sc(3.5))
    # Glowing chest reactor core V-badge
    core = [(724, 258), (786, 258), (755, 292)]
    d.polygon(pts(core), fill=(12, 20, 36), outline=cyan)
    d.polygon(pts([(738, 265), (772, 265), (755, 284)]), fill=cyan)

    # 5b. Pointed Futuristic Cyber-Cat Ears with Glowing Inner LED Fins
    ear_l = [(574, 134), (552, 28), (666, 74)]
    ear_r = [(936, 134), (958, 28), (844, 74)]
    d.polygon(pts(ear_l), fill=shell_dark)
    d.polygon(pts(ear_r), fill=shell_dark)
    d.line(pts(ear_l + [ear_l[0]]), fill=outline, width=sc(4.5), joint="curve")
    d.line(pts(ear_r + [ear_r[0]]), fill=outline, width=sc(4.5), joint="curve")
    # Metallic outer ear edge highlight
    d.line(pts([(558, 36), (578, 128)]), fill=shell_hi, width=sc(3))
    d.line(pts([(952, 36), (932, 128)]), fill=shell_hi, width=sc(3))
    # Glowing neon-cyan inner ear triangles + equalizer bars
    iear_l = [(584, 118), (570, 50), (642, 80)]
    iear_r = [(926, 118), (940, 50), (868, 80)]
    d.polygon(pts(iear_l), fill=(10, 44, 74), outline=cyan)
    d.polygon(pts(iear_r), fill=(10, 44, 74), outline=cyan)
    d.polygon(pts([(590, 108), (582, 66), (626, 84)]), fill=(0, 210, 255))
    d.polygon(pts([(920, 108), (928, 66), (884, 84)]), fill=(0, 210, 255))

    # 5c. Sleek Rounded-Hex Cyber Cat Helmet/Head (x=554..956, y=54..258)
    d.ellipse([sc(554), sc(54), sc(956), sc(258)], fill=shell_dark, outline=outline, width=sc(4.5))
    # Upper armor crown highlight plate + tech seam lines
    d.arc([sc(574), sc(62), sc(936), sc(220)], start=205, end=335, fill=shell_hi, width=sc(5))
    # Center forehead cyber-crest (3 sleek glowing chevron bars)
    d.rounded_rectangle([sc(743), sc(68), sc(767), sc(76)], radius=sc(3), fill=cyan)
    d.rounded_rectangle([sc(748), sc(81), sc(762), sc(87)], radius=sc(3), fill=neon_pink)

    # 5d. Sleek Cyber Audio Pods on both sides of helmet (x=522..566 & x=944..988)
    for sx0, sx1, ledx in ((524, 566, 532), (944, 986, 968)):
        d.rounded_rectangle([sc(sx0), sc(126), sc(sx1), sc(212)], radius=sc(16), fill=shell_mid, outline=outline, width=sc(4))
        d.rounded_rectangle([sc(ledx), sc(142), sc(ledx + 10), sc(196)], radius=sc(5), fill=cyan)

    # 5e. Glossy Dark Curved Cyber Visor Screen (x=598..912, y=102..236)
    #     Firmware dynamically paints live glowing LED eyes + mouth + expressions here!
    d.rounded_rectangle([sc(594), sc(98), sc(916), sc(240)], radius=sc(64), fill=(36, 52, 82), outline=outline, width=sc(4))
    d.rounded_rectangle([sc(602), sc(106), sc(908), sc(232)], radius=sc(58), fill=(8, 14, 28), outline=cyan_dim, width=sc(3))
    # Subtle glass reflection arc at top-left of visor
    d.arc([sc(618), sc(114), sc(892), sc(210)], start=200, end=255, fill=(38, 76, 118), width=sc(4))
    # Subtle neon-cyan cyber whisker circuit traces on cheeks
    for side in (-1, 1):
        d.line(pts([(cx + side * 158, 174), (cx + side * 184, 168)]), fill=cyan, width=sc(3))
        d.line(pts([(cx + side * 160, 190), (cx + side * 190, 190)]), fill=cyan, width=sc(3))
        d.line(pts([(cx + side * 156, 206), (cx + side * 180, 212)]), fill=neon_pink, width=sc(2.5))

    # Add soft neon bloom around glowing cyan/pink accents
    def neon_bloom(gd):
        gd.polygon(pts([(590, 108), (582, 66), (626, 84)]), fill=(0, 225, 255, 110))
        gd.polygon(pts([(920, 108), (928, 66), (884, 84)]), fill=(0, 225, 255, 110))
        gd.rounded_rectangle([sc(532), sc(142), sc(542), sc(196)], radius=sc(5), fill=(0, 235, 255, 150))
        gd.rounded_rectangle([sc(968), sc(142), sc(978), sc(196)], radius=sc(5), fill=(0, 235, 255, 150))
        gd.polygon(pts([(738, 265), (772, 265), (755, 284)]), fill=(0, 235, 255, 150))
        gd.polygon(pts(crystal), fill=(0, 230, 255, 120))

    img = draw_glow_layer(img, neon_bloom, blur_r=8)
    return img.resize((CW, CH), Image.Resampling.LANCZOS)


def draw_preview_face(img: Image.Image) -> Image.Image:
    """Overlay Stage-0 cyber LED eyes & mouth on a copy so we can preview the full look."""
    out = img.copy()
    d = ImageDraw.Draw(out)
    cyan = (0, 240, 255)
    core = (210, 254, 255)
    # Glowing sleek cyber eyes at (688, 164) and (822, 164)
    for ex in (688, 822):
        d.rounded_rectangle([ex - 42, 146, ex + 42, 184], radius=18, fill=cyan)
        d.rounded_rectangle([ex - 30, 154, ex + 30, 176], radius=11, fill=core)
        # Cool slight half-lid slant
        d.polygon([(ex - 46, 140), (ex + 46, 140), (ex + 46, 154 if ex < 755 else 148), (ex - 46, 148 if ex < 755 else 154)], fill=(8, 14, 28))
    # Cute glowing cyber cat mouth ":3"
    d.arc([733, 194, 756, 212], start=10, end=170, fill=cyan, width=4)
    d.arc([754, 194, 777, 212], start=10, end=170, fill=cyan, width=4)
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
    print(f"Patched {assets_c} with {BG_BYTES} bytes of Futuristic Cyber Cat background")


def main() -> int:
    img = render_cyber_cat()
    if "--preview" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--preview") + 1])
        draw_preview_face(img).save(out)
        print("Saved preview:", out)
    if "--patch" in sys.argv:
        target = pathlib.Path(sys.argv[sys.argv.index("--patch") + 1])
        patch_assets_c(target, image_to_rgb565_le(img))
    elif "--preview" not in sys.argv:
        patch_assets_c(ASSETS_C, image_to_rgb565_le(img))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
