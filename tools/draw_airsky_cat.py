#!/usr/bin/env python3
"""Render the 100% original AIRSKY Headphone Black Cat 1280x452 RGB565 background
at 4x supersampling (5120x1808 -> Lanczos 1280x452) for razor-sharp Japanese
flat-vector ink aesthetics and exact pixel alignment with firmware arms/eyes/desk.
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
S = 4  # 4x supersampling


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


def draw_thick_curve(d, points, width, fill):
    sp = pts(points)
    w = sc(width)
    d.line(sp, fill=fill, width=w, joint="curve")
    r = w // 2
    for x, y in (sp[0], sp[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def draw_sparkle(d, cx, cy, r, fill):
    poly = []
    for i in range(8):
        ang = i * math.pi / 4.0
        rad = r if i % 2 == 0 else r * 0.34
        poly.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts(poly), fill=fill)


def render_scene_image() -> Image.Image:
    W, H = CW * S, CH * S
    img = Image.new("RGB", (W, H), (255, 246, 229))
    d = ImageDraw.Draw(img)

    ink = (30, 22, 19)
    fur = (34, 27, 24)
    fur_hi = (52, 42, 38)
    paper = (255, 248, 232)

    # 1. Warm cream paper wall (top y=0..300) with subtle warm vignette
    for y in range(0, sc(300), 4):
        t = y / sc(300)
        r = int(255 - 3 * t)
        g = int(246 - 7 * t)
        b = int(229 - 13 * t)
        d.rectangle([0, y, W, y + 4], fill=(r, g, b))

    # 2. Honey-oak wooden desk (y=300..452)
    for y in range(sc(300), H, 4):
        t = (y - sc(300)) / sc(152)
        r = int(239 - 18 * t)
        g = int(184 - 22 * t)
        b = int(116 - 20 * t)
        d.rectangle([0, y, W, y + 4], fill=(r, g, b))
    # Subtle horizontal wood grain streaks
    rng = random.Random(42)
    for _ in range(38):
        gy = rng.uniform(308, 446)
        gx0 = rng.uniform(-40, 1180)
        glen = rng.uniform(110, 340)
        gc = (212, 152, 86) if rng.random() > 0.35 else (246, 198, 134)
        gw = rng.uniform(1.4, 2.8)
        d.line(pts([(gx0, gy), (gx0 + glen, gy + rng.uniform(-1.5, 1.5))]), fill=gc, width=sc(gw))
    # Crisp dark-brown desk top edge line at y=300
    d.rectangle([0, sc(298.5), W, sc(302.0)], fill=ink)

    # 3. Left wall sparkles (matching warm storybook vibe)
    draw_sparkle(d, 56, 44, 15, (255, 156, 56))
    draw_sparkle(d, 456, 128, 13, (255, 214, 72))
    draw_sparkle(d, 424, 166, 7, (255, 214, 72))
    draw_sparkle(d, 1018, 72, 14, (255, 214, 72))

    # 4. Left-wall hand-drawn UI accents (keyboard icon, divider, mouse icon, theme pill)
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

    # 5. Far-left desk props: Mint-green crescent coffee mug + tiny potted succulent (x=42..268)
    # Soft desk contact shadows
    d.ellipse([sc(58), sc(412), sc(178), sc(436)], fill=(196, 136, 76))
    d.ellipse([sc(184), sc(414), sc(268), sc(434)], fill=(196, 136, 76))
    # Mug handle
    d.ellipse([sc(42), sc(348), sc(90), sc(404)], fill=(134, 194, 178), outline=ink, width=sc(4))
    d.ellipse([sc(54), sc(360), sc(80), sc(392)], fill=(230, 172, 106), outline=ink, width=sc(3))
    # Mug body
    d.rounded_rectangle([sc(68), sc(326), sc(170), sc(424)], radius=sc(22), fill=(144, 206, 188), outline=ink, width=sc(4))
    # Mug shading on right
    d.rounded_rectangle([sc(146), sc(336), sc(166), sc(418)], radius=sc(10), fill=(118, 182, 165))
    # Mug rim & rich coffee
    d.ellipse([sc(68), sc(314), sc(170), sc(344)], fill=(166, 222, 206), outline=ink, width=sc(4))
    d.ellipse([sc(78), sc(321), sc(160), sc(339)], fill=(96, 56, 36), outline=ink, width=sc(2.5))
    # Cute white crescent moon emblem on mug
    d.ellipse([sc(104), sc(364), sc(136), sc(396)], fill=(255, 252, 242))
    d.ellipse([sc(114), sc(361), sc(142), sc(391)], fill=(144, 206, 188))
    draw_sparkle(d, 132, 372, 5.5, (255, 252, 242))

    # Tiny terracotta succulent pot at x=190..260
    pot_poly = [(194, 382), (256, 382), (248, 424), (202, 424)]
    d.polygon(pts(pot_poly), fill=(198, 118, 82), outline=ink)
    d.line(pts(pot_poly + [pot_poly[0]]), fill=ink, width=sc(3.5), joint="curve")
    d.rounded_rectangle([sc(188), sc(370), sc(262), sc(386)], radius=sc(5), fill=(214, 134, 96), outline=ink, width=sc(3.5))
    # Succulent leaves (layered rosette)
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

    # =========================================================================
    # 6. HERO CHARACTER: BIG, BOLD ORIGINAL HEADPHONE BLACK CAT
    #    Centered at cx=755, head width ~430px (x=540..970), y=14..300
    #    Shoulders span x=605..905 at y=240..300 (covering arm roots 636 & 876!)
    # =========================================================================
    cx = 755

    # 6a. Oversized Studio Headphone Band (arching snugly over the head between ears)
    band_outer = cubic_bezier((542, 162), (546, 20), (964, 20), (968, 162), 60)
    band_inner = cubic_bezier((944, 162), (940, 44), (570, 44), (566, 162), 60)
    d.polygon(pts(band_outer + band_inner), fill=(48, 54, 68))
    draw_thick_curve(d, band_outer, 4.5, ink)
    draw_thick_curve(d, band_inner, 4.0, ink)
    # Coral-orange top headband cushion strip seated snugly ON the gunmetal arch
    pad_top = cubic_bezier((664, 52), (720, 42), (790, 42), (846, 52), 30)
    draw_thick_curve(d, pad_top, 10, (255, 102, 58))
    draw_thick_curve(d, pad_top, 2.5, (255, 204, 118))

    # 6b. Wide Dark Torso + Dark Charcoal-Navy Streetwear Hoodie Collar (x=602..908, y=220..299)
    #     Rich dark color so it NEVER blends into cream wall, and directly anchors the black paws!
    torso = [
        (602, 299),
        (612, 242),
        (660, 224),
        (850, 224),
        (898, 242),
        (908, 299),
    ]
    d.polygon(pts(torso), fill=(36, 42, 56))
    d.line(pts(torso), fill=ink, width=sc(4.5), joint="curve")
    # Hood rim folds around neck (rich slate-navy with bold coral accent stripe)
    hood_l = [(628, 232), (695, 250), (755, 286), (668, 298), (618, 274)]
    hood_r = [(882, 232), (815, 250), (755, 286), (842, 298), (892, 274)]
    d.polygon(pts(hood_l), fill=(48, 56, 74))
    d.polygon(pts(hood_r), fill=(48, 56, 74))
    d.line(pts(hood_l + [hood_l[0]]), fill=ink, width=sc(4), joint="curve")
    d.line(pts(hood_r + [hood_r[0]]), fill=ink, width=sc(4), joint="curve")
    # Dark cat chest V inside hoodie neckline
    chest_v = [(708, 244), (802, 244), (755, 294)]
    d.polygon(pts(chest_v), fill=fur)
    d.line(pts([(708, 244), (755, 294), (802, 244)]), fill=ink, width=sc(4), joint="curve")
    # Coral-orange streetwear drawstrings + tiny gold aglets
    draw_thick_curve(d, cubic_bezier((716, 260), (712, 276), (714, 286), (712, 297), 16), 5.5, (255, 102, 58))
    draw_thick_curve(d, cubic_bezier((794, 260), (798, 276), (796, 286), (798, 297), 16), 5.5, (255, 102, 58))
    d.ellipse([sc(707), sc(290), sc(717), sc(299)], fill=(255, 210, 74), outline=ink, width=sc(2))
    d.ellipse([sc(793), sc(290), sc(803), sc(299)], fill=(255, 210, 74), outline=ink, width=sc(2))

    # 6c. BIG Iconic Chubby Cat Head + Perky Pointed Ears (x=554..956, y=38..264)
    # Left & Right pointed ears
    ear_l = [(578, 128), (560, 42), (656, 76)]
    ear_r = [(932, 128), (950, 42), (854, 76)]
    d.polygon(pts(ear_l), fill=fur)
    d.polygon(pts(ear_r), fill=fur)
    d.line(pts(ear_l + [ear_l[0]]), fill=ink, width=sc(4.5), joint="curve")
    d.line(pts(ear_r + [ear_r[0]]), fill=ink, width=sc(4.5), joint="curve")
    # Inner ear warm dusty-coral tint
    iear_l = [(586, 114), (576, 60), (636, 82)]
    iear_r = [(924, 114), (934, 60), (874, 82)]
    d.polygon(pts(iear_l), fill=(116, 76, 78))
    d.polygon(pts(iear_r), fill=(116, 76, 78))

    # Wide mochi-round head silhouette (400px wide, 200px tall!)
    d.ellipse([sc(558), sc(60), sc(952), sc(258)], fill=fur, outline=ink, width=sc(4.5))
    # Subtle soft highlight on top-left crown so fur feels velvety, not flat
    d.arc([sc(590), sc(70), sc(920), sc(210)], start=205, end=335, fill=fur_hi, width=sc(6))
    # Cute messy hair tuft on crown
    tuft1 = [(732, 64), (744, 34), (756, 62)]
    tuft2 = [(750, 62), (768, 30), (776, 64)]
    tuft3 = [(770, 65), (788, 42), (792, 68)]
    for tf in (tuft1, tuft2, tuft3):
        d.polygon(pts(tf), fill=fur)
        d.line(pts(tf), fill=ink, width=sc(3.5), joint="curve")

    # 6d. Oversized Chunky Coral-Orange Studio Headphone Earcups (clamping sides of head!)
    # Left earcup (x=518..576, y=118..224)
    d.rounded_rectangle([sc(542), sc(122), sc(576), sc(222)], radius=sc(16), fill=(255, 240, 214), outline=ink, width=sc(4))
    d.rounded_rectangle([sc(518), sc(126), sc(556), sc(218)], radius=sc(18), fill=(255, 102, 58), outline=ink, width=sc(4.5))
    d.rounded_rectangle([sc(526), sc(142), sc(540), sc(202)], radius=sc(7), fill=(255, 210, 74), outline=ink, width=sc(2.5))
    # Right earcup (x=934..992, y=118..224)
    d.rounded_rectangle([sc(934), sc(122), sc(968), sc(222)], radius=sc(16), fill=(255, 240, 214), outline=ink, width=sc(4))
    d.rounded_rectangle([sc(954), sc(126), sc(992), sc(218)], radius=sc(18), fill=(255, 102, 58), outline=ink, width=sc(4.5))
    d.rounded_rectangle([sc(970), sc(142), sc(984), sc(202)], radius=sc(7), fill=(255, 210, 74), outline=ink, width=sc(2.5))

    # 6e. HUGE Expressive Cool Half-Lidded Golden-Amber Eyes (x=690 & x=820, y=166)
    # Left eye: big almond-oval golden iris with cool flat-slanted upper eyelid
    for side in (-1, 1):
        ex = cx + side * 66  # 689 and 821
        ey = 166
        ew, eh = 48, 28
        # Bright golden sclera/iris
        d.ellipse([sc(ex - ew), sc(ey - eh), sc(ex + ew), sc(ey + eh)], fill=(255, 222, 42), outline=ink, width=sc(4))
        # Sharp vertical cat slit pupil (slightly inward-looking cool attitude)
        px = ex - side * 4
        d.ellipse([sc(px - 8), sc(ey - 22), sc(px + 8), sc(ey + 20)], fill=ink)
        # Bright white catchlight dot
        d.ellipse([sc(px - 16), sc(ey - 12), sc(px - 6), sc(ey - 2)], fill=(255, 255, 255))
        # Cool half-lidded upper eyelid cut across the top third of the eye!
        lid_y_out = ey - 14
        lid_y_in = ey - 5
        if side < 0:
            lid_poly = [(ex - ew - 8, ey - eh - 14), (ex + ew + 8, ey - eh - 14),
                        (ex + ew + 8, lid_y_in), (ex - ew - 8, lid_y_out)]
            d.polygon(pts(lid_poly), fill=fur)
            d.line(pts([(ex - ew - 4, lid_y_out), (ex + ew + 4, lid_y_in)]), fill=ink, width=sc(5))
        else:
            lid_poly = [(ex - ew - 8, ey - eh - 14), (ex + ew + 8, ey - eh - 14),
                        (ex + ew + 8, lid_y_out), (ex - ew - 8, lid_y_in)]
            d.polygon(pts(lid_poly), fill=fur)
            d.line(pts([(ex - ew - 4, lid_y_in), (ex + ew + 4, lid_y_out)]), fill=ink, width=sc(5))

    # Cute tiny coral-pink triangle nose + crisp white "^" grumpy mouth
    nose = [(cx - 9, 198), (cx + 9, 198), (cx, 208)]
    d.polygon(pts(nose), fill=(255, 138, 128))
    draw_thick_curve(d, [(cx - 16, 220), (cx, 211), (cx + 16, 220)], 3.8, (255, 246, 232))

    # Crisp white whiskers (3 on each cheek, cleanly framed inside the dark face silhouette)
    for side in (-1, 1):
        draw_thick_curve(d, [(cx + side * 116, 186), (cx + side * 158, 178)], 3.8, (255, 246, 232))
        draw_thick_curve(d, [(cx + side * 120, 202), (cx + side * 162, 202)], 3.8, (255, 246, 232))
        draw_thick_curve(d, [(cx + side * 114, 218), (cx + side * 152, 224)], 3.8, (255, 246, 232))

    return img.resize((CW, CH), Image.Resampling.LANCZOS)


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
    print(f"Patched {assets_c} with {BG_BYTES} bytes of bold original headphone black cat")


def main() -> int:
    img = render_scene_image()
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
