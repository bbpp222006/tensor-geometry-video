from math import cos, pi, sin
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
LOGO_PATH = ROOT.parent / "logo.png"
OUT_PATH = ROOT / "ep2_part1_cover_16x9.png"

W, H = 1280, 720
BG = (11, 15, 26, 255)
CYAN = (56, 189, 248, 255)
GOLD = (251, 191, 36, 255)
GREEN = (52, 211, 153, 255)
CORAL = (248, 113, 113, 255)
WHITE = (243, 248, 255, 255)
SLATE = (148, 163, 184, 255)


def load_font(size, bold=True):
    paths = (
        [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"]
        if bold
        else [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"]
    )
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def load_mono(size):
    for p in [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return load_font(size, bold=True)


def main():
    img = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # 1. Subtle 3B1B technical grid
    step = 48
    for x in range(0, W, step):
        draw.line([(x, 0), (x, H)], fill=(29, 49, 74, 115), width=1)
    for y in range(0, H, step):
        draw.line([(0, y), (W, y)], fill=(29, 49, 74, 115), width=1)

    # 2. Soft radial ambient glow behind right-side triangle & left-side title
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([700, 70, 1240, 610], fill=(56, 189, 248, 36))
    gdraw.ellipse([780, 180, 1180, 560], fill=(251, 191, 36, 30))
    gdraw.ellipse([-80, 120, 560, 640], fill=(248, 113, 113, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    # 3. Right visual centerpiece: Glowing equilateral triangle + parallel rays + coral laser cut + sparks
    tcx, tcy = 965, 355
    r = 215
    angles = [-pi / 2 + 0.14 + k * 2 * pi / 3 for k in range(3)]
    # Top vertex UP (in image coords y grows down, so -pi/2 is UP)
    pts = [(tcx + r * cos(a), tcy + r * sin(a)) for a in angles]
    A, B, C = pts[0], pts[1], pts[2]

    # Parallel cyan light rays from top
    for rx in range(745, 1195, 55):
        draw.line([(rx, 65), (rx, 555)], fill=(56, 189, 248, 55), width=2)
        draw.polygon([(rx, 565), (rx - 5, 552), (rx + 5, 552)], fill=(56, 189, 248, 70))

    # Glow layer for triangle & laser cut
    neon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ndraw = ImageDraw.Draw(neon)
    ndraw.polygon(pts, fill=(251, 191, 36, 28), outline=(251, 191, 36, 160))
    for i in range(3):
        ndraw.line([pts[i], pts[(i + 1) % 3]], fill=GOLD if i != 1 else CYAN, width=14)
    # Coral diagonal laser cut slicing right through the triangle!
    l0, l1 = (845, 75), (1055, 625)
    ndraw.line([l0, l1], fill=(248, 113, 113, 210), width=14)
    neon = neon.filter(ImageFilter.GaussianBlur(12))
    img = Image.alpha_composite(img, neon)
    draw = ImageDraw.Draw(img)

    # Crisp triangle edges
    draw.polygon(pts, fill=(15, 27, 45, 140))
    draw.line([A, B], fill=GOLD, width=7)
    draw.line([A, C], fill=GOLD, width=7)
    draw.line([B, C], fill=CYAN, width=7)

    # Crisp dashed coral laser beam
    dx, dy = l1[0] - l0[0], l1[1] - l0[1]
    segs = 26
    for i in range(0, segs, 2):
        t0, t1 = i / segs, min(1.0, (i + 1.15) / segs)
        draw.line(
            [(l0[0] + dx * t0, l0[1] + dy * t0), (l0[0] + dx * t1, l0[1] + dy * t1)],
            fill=CORAL, width=5
        )

    # Vertices A, B, C
    f_v = load_mono(30)
    for (vx, vy), name, (ox, oy) in [(A, "A", (-12, -46)), (B, "B", (18, -6)), (C, "C", (-38, -6))]:
        draw.ellipse([vx - 13, vy - 13, vx + 13, vy + 13], fill=GOLD)
        draw.ellipse([vx - 6, vy - 6, vx + 6, vy + 6], fill=WHITE)
        draw.text((vx + ox, vy + oy), name, font=f_v, fill=GOLD)

    # Glowing cut sparks on the two intersected edges
    for sx, sy in [(914, 256), (998, 476)]:
        draw.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=(248, 113, 113, 120))
        draw.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=GOLD)
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=WHITE)

    # Bottom projection bar under triangle
    xmin = min(p[0] for p in pts)
    xmax = max(p[0] for p in pts)
    draw.line([(xmin, 592), (xmax, 592)], fill=GREEN, width=8)
    f_small = load_font(22, bold=True)
    draw.text((tcx - 102, 608), "平均影子 = 3 / π", font=f_small, fill=GREEN)

    # 4. Left typography block (high-impact YouTube/Bilibili thumbnail hierarchy)
    # Top series badge
    draw.rounded_rectangle([58, 52, 468, 108], radius=14, fill=(16, 36, 60, 240), outline=CYAN, width=2)
    draw.text((80, 64), "当信息有了长度 · EP02（上）", font=load_font(25, bold=True), fill=CYAN)

    # Giant punchy headline
    draw.text((54, 146), "随机切一刀！", font=load_font(86, bold=True), fill=WHITE)
    draw.text((58, 258), "为什么极限恰好是", font=load_font(54, bold=True), fill=(215, 228, 245, 255))

    # Giant glowing 1.5 bit·m hero badge
    draw.rounded_rectangle([56, 342, 636, 466], radius=22, fill=(33, 27, 16, 245), outline=GOLD, width=4)
    draw.text((92, 358), "1.5", font=load_mono(88), fill=GOLD)
    draw.text((274, 376), "bit·m ?", font=load_mono(58), fill=WHITE)

    # Subtitle / hook pills
    draw.rounded_rectangle([56, 502, 344, 560], radius=12, fill=(42, 18, 22, 235), outline=CORAL, width=2)
    draw.text((80, 515), "柯西投影 × 海关激光刀", font=load_font(23, bold=True), fill=CORAL)

    draw.rounded_rectangle([364, 502, 636, 560], radius=12, fill=(13, 38, 32, 235), outline=GREEN, width=2)
    draw.text((388, 515), "零黑盒锁死绝对下界", font=load_font(23, bold=True), fill=GREEN)

    draw.text((60, 594), "哪怕对手藏满中转路由器，也绝不可能压到 1.5 以下！", font=load_font(22, bold=False), fill=SLATE)

    # 5. Bottom-right logo.png + powered by 425powerai watermark
    if LOGO_PATH.exists():
        logo = Image.open(LOGO_PATH).convert("RGBA")
        bbox = logo.getbbox()
        if bbox:
            logo = logo.crop(bbox)
        lh = 26
        lw = int(round(logo.width * (lh / max(1, logo.height))))
        logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)
        f_wm = load_font(16, bold=True)
        wm_txt = "powered by 425powerai"
        tb = draw.textbbox((0, 0), wm_txt, font=f_wm)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pw, ph = 12 * 2 + lw + 10 + tw, max(lh, th) + 12
        px, py = W - pw - 24, H - ph - 18
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=10, fill=(11, 15, 26, 215), outline=(43, 67, 97, 220), width=2)
        img.alpha_composite(logo, (px + 12, py + (ph - lh) // 2))
        draw = ImageDraw.Draw(img)
        draw.text((px + 12 + lw + 10, py + (ph - th) // 2 - tb[1]), wm_txt, font=f_wm, fill=(226, 232, 240, 240))

    img.convert("RGB").save(OUT_PATH, quality=95)
    print(f"Saved cover: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
