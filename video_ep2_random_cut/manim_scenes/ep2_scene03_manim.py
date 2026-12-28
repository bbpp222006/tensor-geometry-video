from math import cos, pi, sin
import numpy as np
from manim import *

# Palette matching EP01/EP02 3B1B dark-grid aesthetic
BG_HEX = "#0B0F1A"
CYAN = "#38BDF8"
TEAL = "#2DD4BF"
GOLD = "#FBBF24"
AMBER = "#F59E0B"
GREEN = "#34D399"
VIOLET = "#A78BFA"
CORAL = "#F87171"
WHITE_TXT = "#F3F8FF"
SLATE = "#94A3B8"
CARD_FILL = "#0F1B2D"
CARD_STROKE = "#2B4361"


def zh(s, size=22, color=WHITE_TXT, weight=BOLD):
    return Text(s, font="Microsoft YaHei", font_size=size, color=color, weight=weight)


def build_base_frame(scene, panel_stroke=CYAN, left_title="", left_color=CYAN, right_title=""):
    scene.camera.background_color = BG_HEX
    grid = NumberPlane(
        x_range=[-10, 10, 1],
        y_range=[-6, 6, 1],
        background_line_style={
            "stroke_color": "#1D314A",
            "stroke_width": 1.0,
            "stroke_opacity": 0.45,
        },
        axis_config={"stroke_opacity": 0.0},
    )
    scene.add(grid)

    # Top header
    header_dot = Dot(radius=0.07, color=CYAN).move_to([-6.3, 3.55, 0])
    header_title = zh("海关边境线：每一刀的底线（EP02 · Scene 03）", size=23, color=WHITE_TXT).next_to(
        header_dot, RIGHT, buff=0.18
    )
    header_idx = Text("03 / 08", font="Consolas", font_size=20, color=SLATE).move_to([6.2, 3.55, 0])
    header_line = Line([-6.5, 3.22, 0], [6.5, 3.22, 0], color="#1E2D45", stroke_width=2)
    scene.add(header_dot, header_title, header_idx, header_line)

    # Unified full-width dual-pane panel
    panel = RoundedRectangle(
        corner_radius=0.20, width=12.6, height=5.8,
        fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=panel_stroke, stroke_width=2.2
    ).move_to([0.0, -0.15, 0])
    divider = Line([-0.25, 2.55, 0], [-0.25, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)
    scene.add(panel, divider)

    if left_title:
        scene.add(zh(left_title, size=20, color=left_color).move_to([-3.35, 2.38, 0]))
    if right_title:
        scene.add(zh(right_title, size=20, color=WHITE_TXT).move_to([3.15, 2.38, 0]))


def get_scene03_geometry(tc=np.array([-3.35, 0.25, 0]), r=1.42):
    """Equilateral triangle A (left), B (top-right), C (bottom-right) + routers + wires."""
    # Angles: A at 174 deg (leftmost), B at 54 deg (top-right), C at 294 deg (bottom-right)
    angles = [174 * pi / 180, 54 * pi / 180, 294 * pi / 180]
    A, B, C = [tc + np.array([r * cos(a), r * sin(a), 0]) for a in angles]

    # Hidden routers: R1, R2 on left side; R3, R4 on right side
    R1 = tc + np.array([-0.82, 0.92, 0])
    R2 = tc + np.array([-0.68, -0.88, 0])
    R3 = tc + np.array([0.45, 0.28, 0])
    R4 = tc + np.array([0.08, -0.58, 0])

    # Wires: (p0, p1, capacity_b, label)
    wires = [
        (A, R1, 0.55, "b_1"),
        (R1, B, 0.55, "b_2"),
        (A, R3, 0.45, "b_3"),
        (A, R2, 0.50, "b_4"),
        (R2, R4, 0.50, "b_5"),
        (R4, C, 0.50, "b_6"),
        (R3, B, 0.40, "b_7"),
        (R3, C, 0.40, "b_8"),
        (R1, R3, 0.35, "b_9"),
    ]
    return {"A": A, "B": B, "C": C, "routers": [R1, R2, R3, R4], "wires": wires}


def line_x_intersection(p0, p1, x_cut):
    if (p0[0] - x_cut) * (p1[0] - x_cut) <= 0 and abs(p1[0] - p0[0]) > 1e-6:
        t = (x_cut - p0[0]) / (p1[0] - p0[0])
        if 0.0 <= t <= 1.0:
            return p0 + t * (p1 - p0)
    return None


# =============================================================================
# STEP 1: ROUTING NETWORK, CUSTOMS BORDER & VARIABLE LEGEND
# =============================================================================
class Scene03Step1(Scene):
    def construct(self):
        build_base_frame(
            self,
            panel_stroke=CYAN,
            left_title="步骤 1：复杂路由网与海关边境线",
            left_color=CYAN,
            right_title="变量定义与单刀海关底线",
        )

        geo = get_scene03_geometry(tc=np.array([-3.35, 0.25, 0]), r=1.42)
        A, B, C = geo["A"], geo["B"], geo["C"]
        routers = geo["routers"]
        wires = geo["wires"]
        x_cut = -3.62

        # Subtle left/right room shading
        left_room = Rectangle(
            width=2.30, height=3.65,
            fill_color="#10243C", fill_opacity=0.35, stroke_width=0
        ).move_to([x_cut - 1.15, 0.15, 0])
        right_room = Rectangle(
            width=2.70, height=3.65,
            fill_color="#211B10", fill_opacity=0.28, stroke_width=0
        ).move_to([x_cut + 1.35, 0.15, 0])
        self.add(left_room, right_room)

        # Triangle outline (faint dashed gold so viewer sees A-B-C geometry)
        tri_outline = Polygon(A, B, C, color=GOLD, stroke_width=2.2, stroke_opacity=0.50)
        self.add(tri_outline)

        # Complex routing wires
        crossing_pts = []
        for idx, (p0, p1, cap, lbl) in enumerate(wires):
            ipt = line_x_intersection(p0, p1, x_cut)
            is_cross = ipt is not None
            col = CYAN if is_cross else "#3B5370"
            sw = 3.6 if is_cross else 2.2
            op = 0.95 if is_cross else 0.55
            self.add(Line(p0, p1, color=col, stroke_width=sw, stroke_opacity=op))
            if is_cross:
                crossing_pts.append((ipt, lbl))

        # Hidden routers (purple rounded squares)
        for i, rp in enumerate(routers):
            rbox = RoundedRectangle(
                corner_radius=0.07, width=0.38, height=0.38,
                fill_color="#241B40", fill_opacity=0.95, stroke_color=VIOLET, stroke_width=2.0
            ).move_to(rp)
            rlbl = Text(f"R{i+1}", font="Consolas", font_size=13, color=VIOLET, weight=BOLD).move_to(rp)
            self.add(rbox, rlbl)

        # Vertices A, B, C
        for pt, name, offset in [(A, "A", LEFT * 0.34), (B, "B", UR * 0.30), (C, "C", DR * 0.30)]:
            self.add(Dot(pt, radius=0.13, color=GOLD).set_z_index(8))
            self.add(Dot(pt, radius=0.06, color=WHITE_TXT).set_z_index(9))
            self.add(MathTex(name, color=GOLD, font_size=30).move_to(pt + offset).set_z_index(10))

        # Coral laser cut ("海关边境线")
        laser = DashedLine(
            [x_cut, 1.98, 0], [x_cut, -1.68, 0],
            color=CORAL, stroke_width=4.0, dash_length=0.14
        ).set_z_index(7)
        laser_glow = Line(
            [x_cut, 1.98, 0], [x_cut, -1.68, 0],
            color=CORAL, stroke_width=10.0, stroke_opacity=0.18
        ).set_z_index(6)
        cut_tag = VGroup(
            zh("海关边境线", size=15, color=CORAL),
            MathTex("x", font_size=24, color=CORAL),
        ).arrange(RIGHT, buff=0.08).move_to([x_cut, -1.94, 0])
        self.add(laser_glow, laser, cut_tag)

        # Sparks & b_e tags at crossing points
        for k, (ipt, lbl) in enumerate(crossing_pts):
            spark = VGroup(
                Dot(ipt, radius=0.11, color=CORAL, fill_opacity=0.45),
                Dot(ipt, radius=0.055, color=GOLD),
            ).set_z_index(11)
            tag_side = RIGHT * 0.34 if k % 2 == 0 else LEFT * 0.36
            b_tag = MathTex(lbl, color=CYAN, font_size=22).move_to(ipt + tag_side + UP * 0.08).set_z_index(12)
            self.add(spark, b_tag)

        # Room labels & router constraint note
        l_room_lbl = zh("左房间 L（含 A）", size=15, color=CYAN).move_to([-4.85, -2.36, 0])
        r_room_lbl = zh("右房间 R（含 B, C）", size=15, color=GOLD).move_to([-1.95, -2.36, 0])
        router_note = zh("紫色 R1~R4 隐藏路由器无法隔空传信", size=14, color=VIOLET).move_to([-3.35, -2.74, 0])
        self.add(l_room_lbl, r_room_lbl, router_note)

        # Right side: Variable Legend (5 crystal-clear rows)
        legend_rows = [
            (MathTex(r"x", color=CORAL, font_size=30), "激光刀当前切在桌面的水平位置（m）"),
            (MathTex(r"b_e", color=CYAN, font_size=30), "第 e 根导线的信息容量（bit）"),
            (MathTex(r"N", color=GOLD, font_size=30), "三顶点要求共享的目标信息量（bit）"),
            (MathTex(r"\mathbf{1}_e(x)", color=VIOLET, font_size=28), "导线开关：切中导线 e = 1，未切中 = 0"),
            (MathTex(r"\mathbf{1}_\triangle(x)", color=GREEN, font_size=28), "需求开关：切穿三角形 = 1，未切穿 = 0"),
        ]

        y_start = 1.65
        for i, (sym, desc) in enumerate(legend_rows):
            y = y_start - i * 0.62
            sym_box = RoundedRectangle(
                corner_radius=0.08, width=1.18, height=0.46,
                fill_color="#13233A", fill_opacity=0.95, stroke_color="#2A4260", stroke_width=1.2
            ).move_to([0.78, y, 0])
            sym.move_to(sym_box)
            txt = zh(desc, size=16, color=WHITE_TXT, weight=NORMAL).next_to(sym_box, RIGHT, buff=0.18)
            self.add(sym_box, sym, txt)

        # Bottom highlighted inequality box
        ineq_tag = zh("单刀海关底线（对每个位置 x 均成立）：", size=16, color=SLATE).move_to([2.45, -1.42, 0])
        ineq_box = RoundedRectangle(
            corner_radius=0.14, width=5.75, height=1.02,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.4
        ).move_to([3.15, -2.20, 0])
        ineq_eq = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\mathbf{1}_e(x)",
            r"\;\ge\;", r"N", r"\cdot", r"\mathbf{1}_\triangle(x)",
            font_size=36
        )
        ineq_eq[0].set_color(WHITE_TXT)
        ineq_eq[1].set_color(CYAN)
        ineq_eq[2].set_color(WHITE_TXT)
        ineq_eq[3].set_color(VIOLET)
        ineq_eq[4].set_color(WHITE_TXT)
        ineq_eq[5].set_color(GOLD)
        ineq_eq[6].set_color(WHITE_TXT)
        ineq_eq[7].set_color(GREEN)
        ineq_eq.move_to(ineq_box)
        self.add(ineq_tag, ineq_box, ineq_eq)


# =============================================================================
# STEP 2: DEMAND INTEGRAL (N * w_tri(theta))
# =============================================================================
class Scene03Step2(Scene):
    def construct(self):
        build_base_frame(
            self,
            panel_stroke=GOLD,
            left_title="步骤 2：锁死方向扫描 → 需求总账",
            left_color=GOLD,
            right_title="需求总账：切穿三角形才记账",
        )

        # Upper left: Triangle + scanning vertical laser
        geo = get_scene03_geometry(tc=np.array([-3.35, 0.92, 0]), r=1.08)
        A, B, C = geo["A"], geo["B"], geo["C"]
        xmin = min(A[0], B[0], C[0])
        xmax = max(A[0], B[0], C[0])
        x_scan = -3.30

        # Faint background wires so context stays continuous
        for p0, p1, _, _ in geo["wires"]:
            self.add(Line(p0, p1, color="#2C425C", stroke_width=1.6, stroke_opacity=0.35))

        tri = Polygon(A, B, C, color=GOLD, stroke_width=4.5, fill_color=GOLD, fill_opacity=0.14)
        self.add(tri)
        for pt, name, off in [(A, "A", LEFT * 0.26), (B, "B", UR * 0.24), (C, "C", DR * 0.24)]:
            self.add(Dot(pt, radius=0.09, color=GOLD))
            self.add(MathTex(name, color=GOLD, font_size=26).move_to(pt + off))

        # Scanning vertical laser + direction arrow
        laser = Line([x_scan, 2.08, 0], [x_scan, -0.32, 0], color=CORAL, stroke_width=3.6)
        laser_glow = Line([x_scan, 2.08, 0], [x_scan, -0.32, 0], color=CORAL, stroke_width=9.5, stroke_opacity=0.20)
        scan_arrow = Arrow([x_scan + 0.08, 1.85, 0], [x_scan + 0.85, 1.85, 0], buff=0, color=CORAL, stroke_width=3.2)
        scan_lbl = zh("匀速扫描", size=14, color=CORAL).next_to(scan_arrow, RIGHT, buff=0.08)
        self.add(laser_glow, laser, scan_arrow, scan_lbl)

        # Lower left: Demand Step-Function Axes (1:1 horizontally aligned with x!)
        axis_y0 = -2.12
        axis_x0 = -5.55
        axis_x1 = -1.05
        rect_h = 1.15

        x_axis = Arrow([axis_x0, axis_y0, 0], [axis_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        y_axis = Arrow([axis_x0, axis_y0, 0], [axis_x0, axis_y0 + 1.65, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        self.add(x_axis, y_axis)
        self.add(MathTex("x", color=CORAL, font_size=24).next_to(x_axis.get_end(), DOWN, buff=0.08))
        self.add(zh("需求(x)", size=15, color=GOLD).next_to(y_axis.get_end(), RIGHT, buff=0.10))

        # Vertical dashed projection lines from xmin & xmax straight down to axes!
        self.add(
            DashedLine(A, [xmin, axis_y0, 0], color=GOLD, stroke_width=1.6, stroke_opacity=0.55),
            DashedLine(B, [xmax, axis_y0, 0], color=GOLD, stroke_width=1.6, stroke_opacity=0.55),
        )

        # Demand rectangle (height N, width w_tri)
        dem_rect = Rectangle(
            width=xmax - xmin, height=rect_h,
            fill_color=GOLD, fill_opacity=0.28, stroke_color=GOLD, stroke_width=2.6
        ).move_to([(xmin + xmax) / 2, axis_y0 + rect_h / 2, 0])
        y_tick_N = MathTex("N", color=GOLD, font_size=26).move_to([axis_x0 - 0.25, axis_y0 + rect_h, 0])
        y_guide_N = DashedLine([axis_x0, axis_y0 + rect_h, 0], [xmin, axis_y0 + rect_h, 0],
                               color=GOLD, stroke_width=1.4, stroke_opacity=0.50)
        area_lbl = MathTex(r"N \cdot w_\triangle(\theta)", color=GOLD, font_size=28).move_to(dem_rect)
        self.add(dem_rect, y_tick_N, y_guide_N, area_lbl)

        # Brace for w_tri(theta)
        brace = Brace(Line([xmin, axis_y0, 0], [xmax, axis_y0, 0]), DOWN, color=GREEN, buff=0.10)
        brace_lbl = MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=28).next_to(brace, DOWN, buff=0.06)
        self.add(brace, brace_lbl)

        # Right side: Step-by-step demand integral
        t1 = zh("① 三角形开关：仅影子区间内为 1", size=17, color=SLATE).move_to([2.45, 1.65, 0])
        eq1 = VGroup(
            MathTex(r"\mathbf{1}_\triangle(x) =", color=GREEN, font_size=30),
            VGroup(
                VGroup(MathTex("1", color=GOLD, font_size=28), zh("（落在三角形影子内）", size=15, color=SLATE)).arrange(RIGHT, buff=0.10),
                VGroup(MathTex("0", color=SLATE, font_size=28), zh("（落在影子之外）", size=15, color=SLATE)).arrange(RIGHT, buff=0.10),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.14),
        ).arrange(RIGHT, buff=0.18).move_to([3.15, 0.96, 0])
        self.add(t1, eq1)

        t2 = zh("② 把所有位置的刀累加（对 x 积分）：", size=17, color=SLATE).move_to([2.55, -0.02, 0])
        eq2 = MathTex(
            r"\int", r"N", r"\cdot", r"\mathbf{1}_\triangle(x)", r"\,dx",
            r"=", r"N", r"\cdot", r"\int", r"\mathbf{1}_\triangle(x)", r"\,dx",
            font_size=32
        )
        eq2[1].set_color(GOLD)
        eq2[3].set_color(GREEN)
        eq2[6].set_color(GOLD)
        eq2[9].set_color(GREEN)
        eq2.move_to([3.15, -0.68, 0])
        self.add(t2, eq2)

        # Final Demand Box
        res_box = RoundedRectangle(
            corner_radius=0.14, width=5.65, height=1.22,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.6
        ).move_to([3.15, -2.05, 0])
        res_eq = MathTex(
            r"\text{Demand} \;\Rightarrow\;", r"N", r"\cdot", r"w_\triangle(\theta)",
            font_size=36
        )
        res_row = VGroup(
            zh("需求总账 =", size=21, color=GOLD),
            MathTex(r"N", color=GOLD, font_size=40),
            MathTex(r"\cdot", color=WHITE_TXT, font_size=40),
            MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=40),
        ).arrange(RIGHT, buff=0.14).move_to([3.15, -1.85, 0])
        res_sub = zh("几何意义：高 N bit × 宽 w_△(θ) m 的矩形面积", size=14, color=SLATE).move_to([3.15, -2.42, 0])
        self.add(res_box, res_row, res_sub)


# =============================================================================
# STEP 3: SUPPLY INTEGRAL (SINGLE WIRE SPOTLIGHT -> SUM b_e * w_e(theta))
# =============================================================================
class Scene03Step3(Scene):
    def construct(self):
        build_base_frame(
            self,
            panel_stroke=CYAN,
            left_title="步骤 3：单根导线特写 → 供给总账",
            left_color=CYAN,
            right_title="供给总账：改按“导线”逐根累加",
        )

        geo = get_scene03_geometry(tc=np.array([-3.35, 0.92, 0]), r=1.08)
        A, B, C = geo["A"], geo["B"], geo["C"]

        # Dimmed triangle & other wires
        self.add(Polygon(A, B, C, color=GOLD, stroke_width=1.8, stroke_opacity=0.25))
        for idx, (p0, p1, _, _) in enumerate(geo["wires"]):
            if idx != 2:  # highlight wire #2 (A -> R3)
                self.add(Line(p0, p1, color="#2C425C", stroke_width=1.6, stroke_opacity=0.35))

        # Highlighted single wire e: from p0 to p1
        w_p0, w_p1, _, _ = geo["wires"][2]
        # Make it slightly longer & cleaner for visual clarity
        w_p0 = np.array([-4.42, 0.62, 0])
        w_p1 = np.array([-2.38, 1.32, 0])
        wire_e = Line(w_p0, w_p1, color=CYAN, stroke_width=7.0).set_z_index(6)
        wire_dots = VGroup(Dot(w_p0, radius=0.09, color=WHITE_TXT), Dot(w_p1, radius=0.09, color=WHITE_TXT)).set_z_index(8)
        wire_lbl = VGroup(
            zh("导线 e", size=16, color=CYAN),
            MathTex(r"(b_e)", color=CYAN, font_size=24),
        ).arrange(RIGHT, buff=0.06).next_to(wire_e.get_center(), UL, buff=0.14).set_z_index(9)
        self.add(wire_e, wire_dots, wire_lbl)

        # Scanning vertical laser cutting wire e with spark
        x_scan = -3.35
        ipt = line_x_intersection(w_p0, w_p1, x_scan)
        laser = Line([x_scan, 2.08, 0], [x_scan, -0.32, 0], color=CORAL, stroke_width=3.6).set_z_index(7)
        laser_glow = Line([x_scan, 2.08, 0], [x_scan, -0.32, 0], color=CORAL, stroke_width=9.5, stroke_opacity=0.20)
        spark = VGroup(
            Dot(ipt, radius=0.14, color=CORAL, fill_opacity=0.45),
            Dot(ipt, radius=0.065, color=GOLD),
        ).set_z_index(10)
        self.add(laser_glow, laser, spark)

        # Lower left: Single Wire Supply Axes (1:1 horizontally aligned with wire e!)
        axis_y0 = -2.12
        axis_x0 = -5.55
        axis_x1 = -1.05
        rect_h = 0.92

        x_axis = Arrow([axis_x0, axis_y0, 0], [axis_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        y_axis = Arrow([axis_x0, axis_y0, 0], [axis_x0, axis_y0 + 1.65, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        self.add(x_axis, y_axis)
        self.add(MathTex("x", color=CORAL, font_size=24).next_to(x_axis.get_end(), DOWN, buff=0.08))
        self.add(zh("单线供给(x)", size=15, color=CYAN).next_to(y_axis.get_end(), RIGHT, buff=0.10))

        self.add(
            DashedLine(w_p0, [w_p0[0], axis_y0, 0], color=CYAN, stroke_width=1.6, stroke_opacity=0.60),
            DashedLine(w_p1, [w_p1[0], axis_y0, 0], color=CYAN, stroke_width=1.6, stroke_opacity=0.60),
        )

        sup_rect = Rectangle(
            width=w_p1[0] - w_p0[0], height=rect_h,
            fill_color=CYAN, fill_opacity=0.28, stroke_color=CYAN, stroke_width=2.6
        ).move_to([(w_p0[0] + w_p1[0]) / 2, axis_y0 + rect_h / 2, 0])
        y_tick_b = MathTex("b_e", color=CYAN, font_size=26).move_to([axis_x0 - 0.27, axis_y0 + rect_h, 0])
        y_guide_b = DashedLine([axis_x0, axis_y0 + rect_h, 0], [w_p0[0], axis_y0 + rect_h, 0],
                               color=CYAN, stroke_width=1.4, stroke_opacity=0.50)
        area_lbl = MathTex(r"b_e \cdot w_e(\theta)", color=CYAN, font_size=28).move_to(sup_rect)
        self.add(sup_rect, y_tick_b, y_guide_b, area_lbl)

        brace = Brace(Line([w_p0[0], axis_y0, 0], [w_p1[0], axis_y0, 0]), DOWN, color=CYAN, buff=0.10)
        brace_lbl = MathTex(r"w_e(\theta)", color=CYAN, font_size=28).next_to(brace, DOWN, buff=0.06)
        self.add(brace, brace_lbl)

        # Right side: Swap order of summation + single wire -> all wires
        tip_box = RoundedRectangle(
            corner_radius=0.12, width=5.65, height=0.62,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.5
        ).move_to([3.15, 1.56, 0])
        tip_txt = zh("关键技巧：不按“刀”数，改按“每根导线”单独算账", size=16, color=CYAN).move_to(tip_box)
        self.add(tip_box, tip_txt)

        t1 = zh("① 单根导线 e 被切中的总贡献：", size=17, color=SLATE).move_to([2.30, 0.72, 0])
        eq1 = MathTex(
            r"\int", r"b_e", r"\cdot", r"\mathbf{1}_e(x)", r"\,dx",
            r"=", r"b_e", r"\cdot", r"w_e(\theta)",
            font_size=34
        )
        eq1[1].set_color(CYAN)
        eq1[3].set_color(VIOLET)
        eq1[6].set_color(CYAN)
        eq1[8].set_color(CYAN)
        eq1.move_to([3.15, 0.08, 0])
        self.add(t1, eq1)

        t2 = zh("② 把网络里所有导线 e 全部累加：", size=17, color=SLATE).move_to([2.35, -0.78, 0])
        res_box = RoundedRectangle(
            corner_radius=0.14, width=5.65, height=1.22,
            fill_color="#10243C", fill_opacity=0.96, stroke_color=CYAN, stroke_width=2.6
        ).move_to([3.15, -1.96, 0])
        res_row = VGroup(
            zh("供给总账 =", size=21, color=CYAN),
            MathTex(r"\sum_e", color=WHITE_TXT, font_size=38),
            MathTex(r"b_e", color=CYAN, font_size=38),
            MathTex(r"\cdot", color=WHITE_TXT, font_size=38),
            MathTex(r"w_e(\theta)", color=CYAN, font_size=38),
        ).arrange(RIGHT, buff=0.12).move_to([3.15, -1.76, 0])
        res_sub = zh("导线越长（影子越宽），被激光切中的总贡献越大", size=14, color=SLATE).move_to([3.15, -2.34, 0])
        self.add(t2, res_box, res_row, res_sub)


# =============================================================================
# STEP 4: FULL INTEGRAL & SINGLE-DIRECTION MASTER INEQUALITY
# =============================================================================
class Scene03Step4(Scene):
    def construct(self):
        build_base_frame(
            self,
            panel_stroke=GREEN,
            left_title="步骤 4：总供给面积 ≥ 总需求面积",
            left_color=GREEN,
            right_title="整体积分：锁死单方向总不等式",
        )

        # Left side: Stacked Supply Skyline vs Golden Demand Rectangle on the same x-axis
        axis_x0 = -5.55
        axis_x1 = -0.95
        axis_y0 = -1.95
        y_unit = 1.65  # 1.0 * N = 1.65 units tall

        x_axis = Arrow([axis_x0, axis_y0, 0], [axis_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=2.2, tip_length=0.16)
        y_axis = Arrow([axis_x0, axis_y0, 0], [axis_x0, 1.85, 0], buff=0, color=SLATE, stroke_width=2.2, tip_length=0.16)
        self.add(x_axis, y_axis)
        self.add(MathTex("x", color=CORAL, font_size=24).next_to(x_axis.get_end(), DOWN, buff=0.08))
        self.add(zh("容量 (bit)", size=15, color=WHITE_TXT).next_to(y_axis.get_end(), RIGHT, buff=0.10))

        # Stacked individual wire rectangles (forming skyline >= N everywhere in [xmin, xmax])
        # Triangle shadow interval: [-4.85, -1.85]
        t_xmin, t_xmax = -4.85, -1.85
        # Define 4 clean stacked wire intervals so visually total height >= 1.0*N everywhere inside [t_xmin, t_xmax]
        # Base segments with (x_left, x_right, height_in_N, color)
        wire_blocks = [
            (-5.05, -3.50, 0.58, CYAN),
            (-4.85, -2.95, 0.52, TEAL),
            (-3.75, -1.85, 0.62, CYAN),
            (-3.10, -1.65, 0.55, TEAL),
            (-4.35, -2.25, 0.32, "#60A5FA"),
        ]
        # Compute exact stepped skyline at fine grid for clean filled polygon
        xs = np.linspace(axis_x0 + 0.15, axis_x1 - 0.25, 240)
        ys = np.zeros_like(xs)
        for xl, xr, h, _ in wire_blocks:
            ys += np.where((xs >= xl) & (xs <= xr), h, 0.0)

        poly_pts = [[xs[0], axis_y0, 0]]
        for xv, yv in zip(xs, ys):
            poly_pts.append([xv, axis_y0 + yv * y_unit, 0])
        poly_pts.append([xs[-1], axis_y0, 0])

        supply_poly = Polygon(
            *poly_pts,
            fill_color=CYAN, fill_opacity=0.28, stroke_color=CYAN, stroke_width=2.8
        )
        self.add(supply_poly)

        # Golden demand rectangle inside [t_xmin, t_xmax] of height N
        dem_rect = Rectangle(
            width=t_xmax - t_xmin, height=y_unit,
            fill_color=GOLD, fill_opacity=0.22, stroke_color=GOLD, stroke_width=3.0
        ).move_to([(t_xmin + t_xmax) / 2, axis_y0 + y_unit / 2, 0])
        y_tick_N = MathTex("N", color=GOLD, font_size=26).move_to([axis_x0 - 0.25, axis_y0 + y_unit, 0])
        y_guide_N = DashedLine([axis_x0, axis_y0 + y_unit, 0], [t_xmin, axis_y0 + y_unit, 0],
                               color=GOLD, stroke_width=1.5, stroke_opacity=0.55)
        self.add(dem_rect, y_tick_N, y_guide_N)

        # Annotations inside graph
        sup_lbl = VGroup(
            zh("总供给面积", size=15, color=CYAN),
            MathTex(r"\sum_e b_e w_e(\theta)", color=CYAN, font_size=24),
        ).arrange(RIGHT, buff=0.08).move_to([-3.25, axis_y0 + 1.55 * y_unit + 0.36, 0])
        dem_lbl = VGroup(
            zh("需求面积", size=15, color=GOLD),
            MathTex(r"N \cdot w_\triangle(\theta)", color=GOLD, font_size=25),
        ).arrange(RIGHT, buff=0.08).move_to([(t_xmin + t_xmax) / 2, axis_y0 + 0.48 * y_unit, 0])
        self.add(sup_lbl, dem_lbl)

        # Brace for w_tri(theta)
        brace = Brace(Line([t_xmin, axis_y0, 0], [t_xmax, axis_y0, 0]), DOWN, color=GREEN, buff=0.10)
        brace_lbl = MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=26).next_to(brace, DOWN, buff=0.06)
        self.add(brace, brace_lbl)

        # Right side: 3-step master integral derivation
        s1_t = zh("① 每一刀都成立：", size=17, color=SLATE).move_to([1.35, 1.68, 0])
        s1_eq = MathTex(
            r"\sum_e", r"b_e", r"\mathbf{1}_e(x)", r"\;\ge\;", r"N", r"\mathbf{1}_\triangle(x)",
            font_size=31
        )
        s1_eq[1].set_color(CYAN)
        s1_eq[2].set_color(VIOLET)
        s1_eq[4].set_color(GOLD)
        s1_eq[5].set_color(GREEN)
        s1_eq.move_to([3.20, 1.12, 0])
        self.add(s1_t, s1_eq)

        s2_t = zh("② 两边同时对位置 x 积分（整趟扫描累加）：", size=17, color=SLATE).move_to([2.65, 0.36, 0])
        s2_eq = MathTex(
            r"\sum_e", r"b_e", r"\int \mathbf{1}_e(x)\,dx",
            r"\;\ge\;", r"N", r"\int \mathbf{1}_\triangle(x)\,dx",
            font_size=30
        )
        s2_eq[1].set_color(CYAN)
        s2_eq[2].set_color(VIOLET)
        s2_eq[4].set_color(GOLD)
        s2_eq[5].set_color(GREEN)
        s2_eq.move_to([3.15, -0.26, 0])
        self.add(s2_t, s2_eq)

        # Final Master Inequality Box (Emerald Green)
        final_box = RoundedRectangle(
            corner_radius=0.16, width=5.75, height=1.16,
            fill_color="#0D2620", fill_opacity=0.96, stroke_color=GREEN, stroke_width=2.8
        ).move_to([3.15, -1.48, 0])
        final_eq = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"w_e(\theta)",
            r"\;\ge\;", r"N", r"\cdot", r"w_\triangle(\theta)",
            font_size=38
        )
        final_eq[0].set_color(WHITE_TXT)
        final_eq[1].set_color(CYAN)
        final_eq[2].set_color(WHITE_TXT)
        final_eq[3].set_color(CYAN)
        final_eq[4].set_color(WHITE_TXT)
        final_eq[5].set_color(GOLD)
        final_eq[6].set_color(WHITE_TXT)
        final_eq[7].set_color(GREEN)
        final_eq.move_to(final_box)
        self.add(final_box, final_eq)

        # Bridge note to Scene 04
        bridge_box = RoundedRectangle(
            corner_radius=0.10, width=5.75, height=0.54,
            fill_color="#13233A", fill_opacity=0.92, stroke_color="#2A4260", stroke_width=1.4
        ).move_to([3.15, -2.48, 0])
        bridge_txt = zh("对任意角度 θ 成立 → 下一幕转一圈取平均，代入柯西公式！", size=15, color=GOLD).move_to(bridge_box)
        self.add(bridge_box, bridge_txt)


# =============================================================================
# FULL ANIMATED SCENE 03 (4 STEPS WITH DYNAMIC INTEGRALS & MULTI-WIRE STACKING)
# =============================================================================
def build_stacked_layer_poly(xs, base_h, add_h, x_limit, axis_y0, y_unit, color, fill_opacity=0.45):
    """Build a lightweight polygon for a single wire layer stacked on top of base_h, clipped to x <= x_limit."""
    mask = (xs <= x_limit) & (add_h > 1e-6)
    if not np.any(mask):
        return VGroup()
    # Find contiguous segments where add_h > 0 and x <= x_limit
    polys = VGroup()
    idx = np.where(mask)[0]
    splits = np.where(np.diff(idx) > 1)[0] + 1
    groups = np.split(idx, splits)
    for g in groups:
        if len(g) < 2:
            continue
        x_sub = xs[g]
        b_sub = base_h[g]
        t_sub = b_sub + add_h[g]
        pts = [[x_sub[0], axis_y0 + b_sub[0] * y_unit, 0]]
        for xv, tv in zip(x_sub, t_sub):
            pts.append([xv, axis_y0 + tv * y_unit, 0])
        for xv, bv in zip(x_sub[::-1], b_sub[::-1]):
            pts.append([xv, axis_y0 + bv * y_unit, 0])
        polys.add(Polygon(
            *pts,
            fill_color=color,
            fill_opacity=fill_opacity,
            stroke_color=color,
            stroke_width=2.0,
        ))
    return polys


class CustomsScene03(Scene):
    def construct(self):
        self.camera.background_color = BG_HEX

        # Subtle background coordinate grid
        grid = NumberPlane(
            x_range=[-10, 10, 1],
            y_range=[-6, 6, 1],
            background_line_style={
                "stroke_color": "#1D314A",
                "stroke_width": 1.0,
                "stroke_opacity": 0.45,
            },
            axis_config={"stroke_opacity": 0.0},
        )
        self.add(grid)

        # Persistent top header
        header_dot = Dot(radius=0.07, color=CYAN).move_to([-6.3, 3.55, 0])
        header_title = zh("海关边境线：每一刀的底线", size=23, color=WHITE_TXT).next_to(
            header_dot, RIGHT, buff=0.18
        )
        header_idx = Text("03 / 08", font="Consolas", font_size=20, color=SLATE).move_to([6.2, 3.55, 0])
        header_line = Line([-6.5, 3.22, 0], [6.5, 3.22, 0], color="#1E2D45", stroke_width=2)
        self.add(header_dot, header_title, header_idx, header_line)

        # Persistent full-width dual-pane panel
        panel = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=CYAN, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        divider = Line([-0.25, 2.55, 0], [-0.25, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)
        self.play(FadeIn(panel), Create(divider), run_time=0.7)

        # =====================================================================
        # STEP 1: ROUTING NETWORK, CUSTOMS BORDER & VARIABLE-BY-VARIABLE REVEAL
        # Order: N -> x -> b_e -> 1_e(x) -> 1_tri(x) -> Master Single-Cut Line
        # =====================================================================
        s1_l_head = zh("步骤 1：复杂路由网与海关边境线", size=20, color=CYAN).move_to([-3.35, 2.38, 0])
        s1_r_head = zh("变量定义与单刀海关底线", size=20, color=WHITE_TXT).move_to([3.15, 2.38, 0])
        self.play(FadeIn(s1_l_head), FadeIn(s1_r_head), run_time=0.5)

        geo = get_scene03_geometry(tc=np.array([-3.35, 0.25, 0]), r=1.42)
        A, B, C = geo["A"], geo["B"], geo["C"]
        routers = geo["routers"]
        wires = geo["wires"]
        x_cut = -3.62

        # Helper to construct a right-side legend row
        def make_legend_row(sym_mobj, desc_str, y_pos):
            sym_box = RoundedRectangle(
                corner_radius=0.08, width=1.18, height=0.46,
                fill_color="#13233A", fill_opacity=0.95, stroke_color="#2A4260", stroke_width=1.3
            ).move_to([0.78, y_pos, 0])
            sym_mobj.move_to(sym_box)
            txt = zh(desc_str, size=16, color=WHITE_TXT, weight=NORMAL).next_to(sym_box, RIGHT, buff=0.18)
            return VGroup(sym_box, sym_mobj, txt)

        y_start = 1.72
        dy = 0.56

        # --- 1A. Variable N + Triangle A, B, C ---
        row_N = make_legend_row(
            MathTex(r"N", color=GOLD, font_size=30),
            "三顶点要求共享的目标信息量（bit）",
            y_start - 0 * dy,
        )
        tri_outline = Polygon(A, B, C, color=GOLD, stroke_width=3.2, fill_color=GOLD, fill_opacity=0.10)
        tri_verts = VGroup()
        for pt, name, offset in [(A, "A", LEFT * 0.34), (B, "B", UR * 0.30), (C, "C", DR * 0.30)]:
            tri_verts.add(
                Dot(pt, radius=0.13, color=GOLD).set_z_index(8),
                Dot(pt, radius=0.06, color=WHITE_TXT).set_z_index(9),
                MathTex(name, color=GOLD, font_size=30).move_to(pt + offset).set_z_index(10),
            )
        n_center_tag = VGroup(
            zh("共享", size=14, color=GOLD),
            MathTex("N", color=GOLD, font_size=26),
            zh("bit", size=14, color=GOLD),
        ).arrange(RIGHT, buff=0.06).move_to([-3.20, 0.25, 0])

        self.play(
            Create(tri_outline),
            FadeIn(tri_verts),
            FadeIn(n_center_tag),
            FadeIn(row_N, shift=LEFT * 0.15),
            run_time=1.0,
        )
        self.play(Indicate(row_N[0], color=GOLD, scale_factor=1.08), run_time=0.55)
        self.wait(0.45)

        # --- 1B. Variable x + Laser Cut ("海关边境线") + Left/Right Rooms ---
        row_x = make_legend_row(
            MathTex(r"x", color=CORAL, font_size=30),
            "激光刀当前切在桌面的水平位置（m）",
            y_start - 1 * dy,
        )
        left_room = Rectangle(
            width=2.30, height=3.65,
            fill_color="#10243C", fill_opacity=0.35, stroke_width=0
        ).move_to([x_cut - 1.15, 0.15, 0])
        right_room = Rectangle(
            width=2.70, height=3.65,
            fill_color="#211B10", fill_opacity=0.28, stroke_width=0
        ).move_to([x_cut + 1.35, 0.15, 0])
        laser = DashedLine(
            [x_cut, 1.98, 0], [x_cut, -1.68, 0],
            color=CORAL, stroke_width=4.0, dash_length=0.14
        ).set_z_index(7)
        laser_glow = Line(
            [x_cut, 1.98, 0], [x_cut, -1.68, 0],
            color=CORAL, stroke_width=10.0, stroke_opacity=0.18
        ).set_z_index(6)
        cut_tag = VGroup(
            zh("海关边境线", size=15, color=CORAL),
            MathTex("x", font_size=24, color=CORAL),
        ).arrange(RIGHT, buff=0.08).move_to([x_cut, -1.94, 0])
        l_room_lbl = zh("左房间 L（含 A）", size=15, color=CYAN).move_to([-4.85, -2.36, 0])
        r_room_lbl = zh("右房间 R（含 B, C）", size=15, color=GOLD).move_to([-1.95, -2.36, 0])

        self.play(
            FadeOut(n_center_tag, run_time=0.3),
            FadeIn(left_room), FadeIn(right_room),
            Create(laser), FadeIn(laser_glow),
            FadeIn(cut_tag), FadeIn(l_room_lbl), FadeIn(r_room_lbl),
            FadeIn(row_x, shift=LEFT * 0.15),
            run_time=1.05,
        )
        self.play(Indicate(row_x[0], color=CORAL, scale_factor=1.08), run_time=0.5)
        self.wait(0.45)

        # --- 1C. Variable b_e + Hidden Routers R1~R4 & Complex Wires ---
        row_be = make_legend_row(
            MathTex(r"b_e", color=CYAN, font_size=30),
            "第 e 根导线的信息容量（bit）",
            y_start - 2 * dy,
        )
        non_cross_wires = VGroup()
        cross_wires = VGroup()
        crossing_pts = []
        for p0, p1, cap, lbl in wires:
            ipt = line_x_intersection(p0, p1, x_cut)
            if ipt is not None:
                cross_wires.add(Line(p0, p1, color=CYAN, stroke_width=3.6, stroke_opacity=0.95))
                crossing_pts.append((ipt, lbl))
            else:
                non_cross_wires.add(Line(p0, p1, color="#3B5370", stroke_width=2.2, stroke_opacity=0.58))

        router_group = VGroup()
        for i, rp in enumerate(routers):
            rbox = RoundedRectangle(
                corner_radius=0.07, width=0.38, height=0.38,
                fill_color="#241B40", fill_opacity=0.95, stroke_color=VIOLET, stroke_width=2.0
            ).move_to(rp)
            rlbl = Text(f"R{i+1}", font="Consolas", font_size=13, color=VIOLET, weight=BOLD).move_to(rp)
            router_group.add(VGroup(rbox, rlbl))
        router_note = zh("紫色 R1~R4 隐藏路由器无法隔空传信", size=14, color=VIOLET).move_to([-3.35, -2.74, 0])

        b_tags = VGroup()
        sparks = VGroup()
        for k, (ipt, lbl) in enumerate(crossing_pts):
            sparks.add(VGroup(
                Dot(ipt, radius=0.11, color=CORAL, fill_opacity=0.45),
                Dot(ipt, radius=0.055, color=GOLD),
            ).set_z_index(11))
            tag_side = RIGHT * 0.34 if k % 2 == 0 else LEFT * 0.36
            b_tags.add(MathTex(lbl, color=CYAN, font_size=22).move_to(ipt + tag_side + UP * 0.08).set_z_index(12))

        self.play(
            Create(non_cross_wires),
            Create(cross_wires),
            FadeIn(router_group),
            FadeIn(router_note),
            FadeIn(b_tags),
            FadeIn(row_be, shift=LEFT * 0.15),
            run_time=1.25,
        )
        self.play(Indicate(row_be[0], color=CYAN, scale_factor=1.08), run_time=0.5)
        self.wait(0.45)

        # --- 1D. Variable 1_e(x) + Crossing Sparks & Wire Switch Pulse ---
        row_1e = make_legend_row(
            MathTex(r"\mathbf{1}_e(x)", color=VIOLET, font_size=28),
            "导线开关：切中导线 e = 1，未切中 = 0",
            y_start - 3 * dy,
        )
        self.play(
            FadeIn(sparks, scale=1.3),
            FadeIn(row_1e, shift=LEFT * 0.15),
            run_time=0.95,
        )
        self.play(
            Indicate(cross_wires, color=VIOLET, scale_factor=1.03),
            Indicate(row_1e[0], color=VIOLET, scale_factor=1.08),
            run_time=0.75,
        )
        self.wait(0.4)

        # --- 1E. Variable 1_tri(x) + Triangle Switch Pulse ---
        row_1t = make_legend_row(
            MathTex(r"\mathbf{1}_\triangle(x)", color=GREEN, font_size=28),
            "需求开关：切穿三角形 = 1，未切穿 = 0",
            y_start - 4 * dy,
        )
        self.play(FadeIn(row_1t, shift=LEFT * 0.15), run_time=0.85)
        self.play(
            Indicate(tri_outline, color=GREEN, scale_factor=1.04),
            Indicate(row_1t[0], color=GREEN, scale_factor=1.08),
            run_time=0.75,
        )
        self.wait(0.45)

        # --- 1F. Single-cut master inequality (step-by-step breakdown & plain-language explanation) ---
        ineq_tag = zh("单刀海关底线（对每个位置 x 均成立）：", size=16, color=SLATE).move_to([2.45, -1.04, 0])
        ineq_box = RoundedRectangle(
            corner_radius=0.14, width=5.75, height=0.90,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.4
        ).move_to([3.15, -1.72, 0])
        ineq_eq = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\mathbf{1}_e(x)",
            r"\;\ge\;", r"N", r"\cdot", r"\mathbf{1}_\triangle(x)",
            font_size=35
        )
        ineq_eq[0].set_color(WHITE_TXT)
        ineq_eq[1].set_color(CYAN)
        ineq_eq[2].set_color(WHITE_TXT)
        ineq_eq[3].set_color(VIOLET)
        ineq_eq[4].set_color(WHITE_TXT)
        ineq_eq[5].set_color(GOLD)
        ineq_eq[6].set_color(WHITE_TXT)
        ineq_eq[7].set_color(GREEN)
        ineq_eq.move_to(ineq_box)

        lhs_part = VGroup(ineq_eq[0], ineq_eq[1], ineq_eq[2], ineq_eq[3])
        ge_part = ineq_eq[4]
        rhs_part = VGroup(ineq_eq[5], ineq_eq[6], ineq_eq[7])

        exp_box = RoundedRectangle(
            corner_radius=0.10, width=5.75, height=0.56,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.6
        ).move_to([3.15, -2.52, 0])
        exp_lhs_txt = zh("左边：只把切中的导线（开关=1）容量相加", size=15, color=CYAN).move_to(exp_box)
        exp_rhs_txt = zh("右边：切穿三角形（开关=1）时至少需传 N bit", size=15, color=GOLD).move_to(exp_box)
        exp_sum_txt = zh("大白话：这一刀切断的所有导线总容量 ≥ N 比特！", size=15, color=GREEN).move_to(exp_box)

        lhs_ul = Underline(lhs_part, color=CYAN, buff=0.06, stroke_width=3.0)
        rhs_ul = Underline(rhs_part, color=GOLD, buff=0.06, stroke_width=3.0)

        # Beat 1: Reveal box + LHS + left-side crossing wire pulse
        self.play(FadeIn(ineq_tag), FadeIn(ineq_box), run_time=0.55)
        self.play(
            Write(lhs_part, run_time=1.05),
            FadeIn(exp_box),
            FadeIn(exp_lhs_txt, shift=UP * 0.08),
        )
        self.play(
            Create(lhs_ul),
            Indicate(cross_wires, color=CYAN, scale_factor=1.03),
            Indicate(b_tags, color=CYAN, scale_factor=1.12),
            run_time=0.85,
        )
        self.wait(1.15)

        # Beat 2: Reveal >= RHS + triangle pulse
        self.play(
            Write(ge_part, run_time=0.45),
            Write(rhs_part, run_time=0.95),
            FadeOut(lhs_ul),
            exp_box.animate.set_stroke(GOLD).set_fill("#211B10", opacity=0.95),
            ReplacementTransform(exp_lhs_txt, exp_rhs_txt),
        )
        self.play(
            Create(rhs_ul),
            Indicate(tri_outline, color=GOLD, scale_factor=1.04),
            run_time=0.85,
        )
        self.wait(1.15)

        # Beat 3: Full plain-language synthesis + golden circumscribe
        self.play(
            FadeOut(rhs_ul),
            exp_box.animate.set_stroke(GREEN).set_fill("#0D2620", opacity=0.95),
            ReplacementTransform(exp_rhs_txt, exp_sum_txt),
            run_time=0.7,
        )
        self.play(Circumscribe(ineq_box, color=GOLD, fade_out=True), run_time=0.95)
        self.wait(1.4)

        # Clear Step 1 cleanly
        step1_all = VGroup(
            s1_l_head, s1_r_head, left_room, right_room, tri_outline, tri_verts,
            non_cross_wires, cross_wires, router_group, router_note,
            laser, laser_glow, cut_tag, l_room_lbl, r_room_lbl, sparks, b_tags,
            row_N, row_x, row_be, row_1e, row_1t,
            ineq_tag, ineq_box, ineq_eq, exp_box, exp_sum_txt
        )
        self.play(FadeOut(step1_all), panel.animate.set_stroke(GOLD), run_time=0.6)

        # =====================================================================
        # STEP 2: DYNAMIC DEMAND INTEGRAL (Scanning Laser -> N * w_tri(theta))
        # =====================================================================
        s2_l_head = zh("步骤 2：锁死方向扫描 → 需求总账", size=20, color=GOLD).move_to([-3.35, 2.38, 0])
        s2_r_head = zh("需求总账：切穿三角形才记账", size=20, color=WHITE_TXT).move_to([3.15, 2.38, 0])

        geo2 = get_scene03_geometry(tc=np.array([-3.35, 1.00, 0]), r=1.05)
        A2, B2, C2 = geo2["A"], geo2["B"], geo2["C"]
        xmin2 = min(A2[0], B2[0], C2[0])
        xmax2 = max(A2[0], B2[0], C2[0])

        bg_wires2 = VGroup(*[
            Line(p0, p1, color="#2C425C", stroke_width=1.5, stroke_opacity=0.30)
            for p0, p1, _, _ in geo2["wires"]
        ])
        tri2 = Polygon(A2, B2, C2, color=GOLD, stroke_width=4.2, fill_color=GOLD, fill_opacity=0.14)
        tri2_verts = VGroup()
        for pt, name, off in [(A2, "A", LEFT * 0.26), (B2, "B", UR * 0.22), (C2, "C", DR * 0.22)]:
            tri2_verts.add(Dot(pt, radius=0.085, color=GOLD), MathTex(name, color=GOLD, font_size=24).move_to(pt + off))

        axis_y0 = -2.08
        axis_x0 = -5.55
        axis_x1 = -1.05
        rect_h2 = 1.12

        x_axis2 = Arrow([axis_x0, axis_y0, 0], [axis_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        y_axis2 = Arrow([axis_x0, axis_y0, 0], [axis_x0, axis_y0 + 1.62, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        x_lbl2 = MathTex("x", color=CORAL, font_size=24).next_to(x_axis2.get_end(), DOWN, buff=0.08)
        y_lbl2 = zh("需求(x)", size=15, color=GOLD).next_to(y_axis2.get_end(), RIGHT, buff=0.10)
        y_tick_N2 = MathTex("N", color=GOLD, font_size=25).move_to([axis_x0 - 0.25, axis_y0 + rect_h2, 0])
        y_guide_N2 = DashedLine([axis_x0, axis_y0 + rect_h2, 0], [xmin2, axis_y0 + rect_h2, 0],
                                color=GOLD, stroke_width=1.4, stroke_opacity=0.45)
        proj_dem = VGroup(
            DashedLine(A2, [xmin2, axis_y0, 0], color=GOLD, stroke_width=1.5, stroke_opacity=0.50),
            DashedLine(B2, [xmax2, axis_y0, 0], color=GOLD, stroke_width=1.5, stroke_opacity=0.50),
        )

        # Dynamic laser & real-time growing demand integral rectangle
        scan2_tr = ValueTracker(-5.25)

        def make_scan2_laser():
            x = scan2_tr.get_value()
            in_tri = xmin2 <= x <= xmax2
            l_main = Line([x, 2.08, 0], [x, axis_y0, 0], color=CORAL, stroke_width=3.2).set_z_index(8)
            l_glow = Line([x, 2.08, 0], [x, axis_y0, 0], color=CORAL, stroke_width=8.5, stroke_opacity=0.18).set_z_index(7)
            dot_axis = Dot([x, axis_y0 + (rect_h2 if in_tri else 0.0), 0], radius=0.07, color=GOLD if in_tri else SLATE).set_z_index(10)
            g = VGroup(l_glow, l_main, dot_axis)
            # Highlight intersections with triangle edges when inside
            if in_tri:
                for p0, p1 in [(A2, B2), (B2, C2), (C2, A2)]:
                    ipt = line_x_intersection(p0, p1, x)
                    if ipt is not None:
                        g.add(Dot(ipt, radius=0.085, color=GOLD).set_z_index(11))
            return g

        def make_dem_rect():
            x = scan2_tr.get_value()
            if x <= xmin2 + 0.015:
                return VGroup()
            x_r = min(x, xmax2)
            w = x_r - xmin2
            return Rectangle(
                width=w, height=rect_h2,
                fill_color=GOLD, fill_opacity=0.30, stroke_color=GOLD, stroke_width=2.6
            ).move_to([(xmin2 + x_r) * 0.5, axis_y0 + rect_h2 * 0.5, 0])

        scan2_laser = always_redraw(make_scan2_laser)
        dem_rect_dyn = always_redraw(make_dem_rect)

        self.play(
            FadeIn(s2_l_head), FadeIn(s2_r_head),
            FadeIn(bg_wires2), Create(tri2), FadeIn(tri2_verts),
            Create(x_axis2), Create(y_axis2), FadeIn(x_lbl2, y_lbl2, y_tick_N2, y_guide_N2, proj_dem),
            run_time=0.95,
        )

        # Right side step 1: 0/1 switch definition
        s2_t1 = zh("① 三角形开关：仅影子区间内为 1", size=17, color=SLATE).move_to([2.45, 1.65, 0])
        s2_eq1 = VGroup(
            MathTex(r"\mathbf{1}_\triangle(x) =", color=GREEN, font_size=30),
            VGroup(
                VGroup(MathTex("1", color=GOLD, font_size=28), zh("（落在三角形影子内）", size=15, color=SLATE)).arrange(RIGHT, buff=0.10),
                VGroup(MathTex("0", color=SLATE, font_size=28), zh("（落在影子之外）", size=15, color=SLATE)).arrange(RIGHT, buff=0.10),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.14),
        ).arrange(RIGHT, buff=0.18).move_to([3.15, 0.96, 0])
        self.play(FadeIn(s2_t1), FadeIn(s2_eq1), run_time=0.95)
        self.wait(0.4)

        # Add scanning laser and pause briefly at start before sweeping
        self.add(dem_rect_dyn, scan2_laser)
        self.play(FadeIn(scan2_laser), run_time=0.35)
        self.wait(0.35)

        # Right side step 2: write integral while laser sweeps dynamically across triangle!
        s2_t2 = zh("② 激光从左向右匀速扫描（对 x 积分）：", size=17, color=SLATE).move_to([2.62, -0.02, 0])
        s2_eq2 = MathTex(
            r"\int", r"N", r"\cdot", r"\mathbf{1}_\triangle(x)", r"\,dx",
            r"=", r"N", r"\cdot", r"\int", r"\mathbf{1}_\triangle(x)", r"\,dx",
            font_size=32
        )
        s2_eq2[1].set_color(GOLD)
        s2_eq2[3].set_color(GREEN)
        s2_eq2[6].set_color(GOLD)
        s2_eq2[9].set_color(GREEN)
        s2_eq2.move_to([3.15, -0.68, 0])

        self.play(FadeIn(s2_t2), Write(s2_eq2), run_time=1.0)
        # Dynamic scan sweep!
        self.play(scan2_tr.animate.set_value(-1.55), run_time=2.8, rate_func=linear)
        self.wait(0.45)

        # Reveal brace, area label, and final Demand Box
        brace2 = Brace(Line([xmin2, axis_y0, 0], [xmax2, axis_y0, 0]), DOWN, color=GREEN, buff=0.10)
        brace2_lbl = MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=26).next_to(brace2, DOWN, buff=0.06)
        area2_lbl = MathTex(r"N \cdot w_\triangle(\theta)", color=GOLD, font_size=26).move_to(
            [(xmin2 + xmax2) * 0.5, axis_y0 + rect_h2 * 0.5, 0]
        )

        s2_res_box = RoundedRectangle(
            corner_radius=0.14, width=5.65, height=1.22,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.6
        ).move_to([3.15, -2.05, 0])
        s2_res_row = VGroup(
            zh("需求总账 =", size=21, color=GOLD),
            MathTex(r"N", color=GOLD, font_size=40),
            MathTex(r"\cdot", color=WHITE_TXT, font_size=40),
            MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=40),
        ).arrange(RIGHT, buff=0.14).move_to([3.15, -1.85, 0])
        s2_res_sub = zh("几何意义：高 N bit × 宽 w_△(θ) m 的矩形面积", size=14, color=SLATE).move_to([3.15, -2.42, 0])

        self.play(
            FadeOut(scan2_laser),
            GrowFromCenter(brace2), FadeIn(brace2_lbl), FadeIn(area2_lbl),
            FadeIn(s2_res_box), FadeIn(s2_res_row), FadeIn(s2_res_sub),
            run_time=1.0,
        )
        self.play(Indicate(s2_res_row, color=GOLD, scale_factor=1.06), run_time=0.7)
        self.wait(0.85)

        # Clear Step 2 cleanly
        self.remove(dem_rect_dyn)
        step2_all = VGroup(
            s2_l_head, s2_r_head, bg_wires2, tri2, tri2_verts,
            x_axis2, y_axis2, x_lbl2, y_lbl2, y_tick_N2, y_guide_N2, proj_dem,
            brace2, brace2_lbl, area2_lbl,
            s2_t1, s2_eq1, s2_t2, s2_eq2, s2_res_box, s2_res_row, s2_res_sub
        )
        self.play(FadeOut(step2_all), panel.animate.set_stroke(CYAN), run_time=0.6)

        # =====================================================================
        # STEP 3: MULTI-WIRE DYNAMIC INTEGRAL & COLOR-CODED STACKING
        # 4 distinct wire types:
        #   e1 (CYAN):   Standard long slanted wire
        #   e2 (TEAL):   Short partial wire (不够长)
        #   e3 (VIOLET): Bent/folded zigzag wire via router (曲折折线)
        #   e4 (AMBER):  Right-side slanted wire
        # =====================================================================
        s3_l_head = zh("步骤 3：多类型导线分色积分与叠加", size=20, color=CYAN).move_to([-3.35, 2.38, 0])
        s3_r_head = zh("供给总账：按导线逐根积分再叠加", size=20, color=WHITE_TXT).move_to([3.15, 2.38, 0])

        # Faint triangle reference in upper left
        tri3_ref = Polygon(A2, B2, C2, color=GOLD, stroke_width=1.8, stroke_opacity=0.25)

        # Lower left stacked supply axes
        y_unit3 = 0.72  # 1.0 * N = 0.72 units, max stacked ~2.09 * N = 1.50 units
        x_axis3 = Arrow([axis_x0, axis_y0, 0], [axis_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        y_axis3 = Arrow([axis_x0, axis_y0, 0], [axis_x0, axis_y0 + 1.72, 0], buff=0, color=SLATE, stroke_width=2.0, tip_length=0.16)
        x_lbl3 = MathTex("x", color=CORAL, font_size=24).next_to(x_axis3.get_end(), DOWN, buff=0.08)
        y_lbl3 = zh("叠加供给(x)", size=15, color=CYAN).next_to(y_axis3.get_end(), RIGHT, buff=0.10)
        y_tick_N3 = MathTex("N", color=GOLD, font_size=22).move_to([axis_x0 - 0.24, axis_y0 + y_unit3, 0])
        y_guide_N3 = DashedLine([axis_x0, axis_y0 + y_unit3, 0], [axis_x1 - 0.2, axis_y0 + y_unit3, 0],
                                color=GOLD, stroke_width=1.3, stroke_opacity=0.40)

        self.play(
            FadeIn(s3_l_head), FadeIn(s3_r_head),
            FadeIn(tri3_ref),
            Create(x_axis3), Create(y_axis3), FadeIn(x_lbl3, y_lbl3, y_tick_N3, y_guide_N3),
            run_time=0.85,
        )

        # Right side top tip box
        s3_tip_box = RoundedRectangle(
            corner_radius=0.12, width=5.65, height=0.58,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.5
        ).move_to([3.15, 1.66, 0])
        s3_tip_txt = zh("关键技巧：改按每根导线单独积分，再把面积块叠加", size=16, color=CYAN).move_to(s3_tip_box)
        self.play(FadeIn(s3_tip_box), FadeIn(s3_tip_txt), run_time=0.75)

        # Define the 4 diverse wires (each wire is a list of straight segments)
        wire_specs = [
            {
                "name": "① 长斜线",
                "tex": r"b_1 \cdot w_1(\theta)",
                "color": CYAN,
                "cap": 0.55,
                "segs": [(np.array([-4.48, 0.90, 0]), np.array([-2.62, 1.60, 0]))],
                "router": None,
                "tag_pos": np.array([-3.55, 1.50, 0]),
            },
            {
                "name": "② 局部短线",
                "tex": r"b_2 \cdot w_2(\theta)",
                "color": TEAL,
                "cap": 0.55,
                "segs": [(np.array([-4.44, 1.50, 0]), np.array([-3.45, 1.22, 0]))],
                "router": None,
                "tag_pos": np.array([-3.95, 1.64, 0]),
            },
            {
                "name": "③ 曲折折线",
                "tex": r"b_3 \cdot (w_{3a} + w_{3b})",
                "color": VIOLET,
                "cap": 0.52,
                "segs": [
                    (np.array([-3.65, 0.36, 0]), np.array([-2.78, 0.72, 0])),
                    (np.array([-2.78, 0.72, 0]), np.array([-3.18, 1.14, 0])),
                ],
                "router": np.array([-2.78, 0.72, 0]),
                "tag_pos": np.array([-3.20, 0.24, 0]),
            },
            {
                "name": "④ 右侧斜线",
                "tex": r"b_4 \cdot w_4(\theta)",
                "color": AMBER,
                "cap": 0.50,
                "segs": [(np.array([-3.05, 0.18, 0]), np.array([-2.32, 1.38, 0]))],
                "router": None,
                "tag_pos": np.array([-2.22, 0.78, 0]),
            },
        ]

        xs_grid = np.linspace(axis_x0 + 0.12, axis_x1 - 0.25, 220)
        cum_h = np.zeros_like(xs_grid)
        static_wire_objs = VGroup()
        static_layer_polys = VGroup()
        right_wire_rows = VGroup()
        row_y_top = 0.96
        row_dy = 0.54

        for idx, spec in enumerate(wire_specs):
            col = spec["color"]
            cap = spec["cap"]
            segs = spec["segs"]

            # Compute this wire's height profile add_h(x) (sum over segments -> fold-back doubles!)
            add_h = np.zeros_like(xs_grid)
            for p0, p1 in segs:
                xl, xr = min(p0[0], p1[0]), max(p0[0], p1[0])
                add_h += np.where((xs_grid >= xl) & (xs_grid <= xr), cap, 0.0)

            # Upper-left wire visual
            w_grp = VGroup()
            for p0, p1 in segs:
                w_grp.add(Line(p0, p1, color=col, stroke_width=5.5).set_z_index(6))
                w_grp.add(Dot(p0, radius=0.065, color=WHITE_TXT).set_z_index(8))
                w_grp.add(Dot(p1, radius=0.065, color=WHITE_TXT).set_z_index(8))
            if spec["router"] is not None:
                rp = spec["router"]
                rbox = RoundedRectangle(
                    corner_radius=0.05, width=0.28, height=0.28,
                    fill_color="#241B40", fill_opacity=0.95, stroke_color=VIOLET, stroke_width=2.0
                ).move_to(rp).set_z_index(9)
                w_grp.add(rbox)

            w_tag = zh(spec["name"], size=14, color=col).move_to(spec["tag_pos"]).set_z_index(10)

            # Right-side color-coded row for this wire
            r_dot = RoundedRectangle(
                corner_radius=0.05, width=0.22, height=0.22,
                fill_color=col, fill_opacity=0.85, stroke_width=0
            )
            r_name = zh(spec["name"], size=16, color=col)
            r_arrow = MathTex(r"\rightarrow", color=SLATE, font_size=24)
            r_eq = MathTex(spec["tex"], color=col, font_size=25)
            r_row = VGroup(r_dot, r_name, r_arrow, r_eq).arrange(RIGHT, buff=0.14)
            r_row.move_to([3.05, row_y_top - idx * row_dy, 0])
            r_row.align_to([0.55, 0, 0], LEFT)

            # Show wire + right row
            self.play(Create(w_grp), FadeIn(w_tag), FadeIn(r_row, shift=LEFT * 0.12), run_time=0.65)

            # Dynamic laser scan for THIS wire, stacking its area onto cum_h!
            seg_xmin = min(min(p0[0], p1[0]) for p0, p1 in segs)
            seg_xmax = max(max(p0[0], p1[0]) for p0, p1 in segs)
            scan_start = seg_xmin - 0.25
            scan_end = seg_xmax + 0.25
            w_scan_tr = ValueTracker(scan_start)
            base_snapshot = cum_h.copy()
            add_snapshot = add_h.copy()

            def make_w_laser(tr=w_scan_tr, segs_loc=segs, col_loc=col):
                x = tr.get_value()
                l_main = Line([x, 1.98, 0], [x, axis_y0, 0], color=CORAL, stroke_width=2.8).set_z_index(11)
                g = VGroup(l_main)
                for p0, p1 in segs_loc:
                    ipt = line_x_intersection(p0, p1, x)
                    if ipt is not None:
                        g.add(Dot(ipt, radius=0.085, color=GOLD).set_z_index(12))
                return g

            def make_w_poly(tr=w_scan_tr, b_snap=base_snapshot, a_snap=add_snapshot, col_loc=col):
                return build_stacked_layer_poly(
                    xs_grid, b_snap, a_snap, tr.get_value(), axis_y0, y_unit3, col_loc, fill_opacity=0.42
                )

            w_laser = always_redraw(make_w_laser)
            w_poly_dyn = always_redraw(make_w_poly)
            self.add(w_poly_dyn, w_laser)

            self.play(w_scan_tr.animate.set_value(scan_end), run_time=1.35, rate_func=linear)

            # Freeze completed layer as static polygon and dim wire slightly
            frozen_poly = build_stacked_layer_poly(
                xs_grid, base_snapshot, add_snapshot, scan_end, axis_y0, y_unit3, col, fill_opacity=0.38
            )
            self.remove(w_poly_dyn, w_laser)
            self.add(frozen_poly)
            static_layer_polys.add(frozen_poly)
            cum_h = base_snapshot + add_snapshot

            self.play(FadeOut(w_tag), w_grp.animate.set_opacity(0.55), run_time=0.3)
            static_wire_objs.add(w_grp)
            right_wire_rows.add(r_row)

        # Bottom summary box on right for Step 3
        s3_res_box = RoundedRectangle(
            corner_radius=0.14, width=5.65, height=1.18,
            fill_color="#10243C", fill_opacity=0.96, stroke_color=CYAN, stroke_width=2.6
        ).move_to([3.15, -2.02, 0])
        s3_res_row = VGroup(
            zh("供给总账 =", size=21, color=CYAN),
            MathTex(r"\sum_e", color=WHITE_TXT, font_size=36),
            MathTex(r"b_e", color=CYAN, font_size=36),
            MathTex(r"\cdot", color=WHITE_TXT, font_size=36),
            MathTex(r"w_e(\theta)", color=CYAN, font_size=36),
        ).arrange(RIGHT, buff=0.12).move_to([3.15, -1.82, 0])
        s3_res_sub = zh("无论短线还是曲折折线，总贡献严格等于各自影子面积之和", size=14, color=SLATE).move_to([3.15, -2.38, 0])

        self.play(FadeIn(s3_res_box), FadeIn(s3_res_row), FadeIn(s3_res_sub), run_time=1.0)
        self.play(Indicate(s3_res_row, color=CYAN, scale_factor=1.05), run_time=0.7)
        self.wait(0.85)

        # Clear Step 3 cleanly
        step3_all = VGroup(
            s3_l_head, s3_r_head, tri3_ref,
            x_axis3, y_axis3, x_lbl3, y_lbl3, y_tick_N3, y_guide_N3,
            static_wire_objs, static_layer_polys,
            s3_tip_box, s3_tip_txt, right_wire_rows,
            s3_res_box, s3_res_row, s3_res_sub
        )
        self.play(FadeOut(step3_all), panel.animate.set_stroke(GREEN), run_time=0.6)

        # =====================================================================
        # STEP 4: FULL INTEGRAL COMPARISON (Stacked Supply >= Demand Rectangle)
        # =====================================================================
        s4_l_head = zh("步骤 4：总供给面积 ≥ 总需求面积", size=20, color=GREEN).move_to([-3.35, 2.38, 0])
        s4_r_head = zh("整体积分：锁死单方向总不等式", size=20, color=WHITE_TXT).move_to([3.15, 2.38, 0])

        axis4_y0 = -1.95
        y_unit4 = 1.48  # 1.0 * N = 1.48 units; max ~2.09 * N = 3.09 units
        x_axis4 = Arrow([axis_x0, axis4_y0, 0], [axis_x1, axis4_y0, 0], buff=0, color=SLATE, stroke_width=2.2, tip_length=0.16)
        y_axis4 = Arrow([axis_x0, axis4_y0, 0], [axis_x0, 1.85, 0], buff=0, color=SLATE, stroke_width=2.2, tip_length=0.16)
        x_lbl4 = MathTex("x", color=CORAL, font_size=24).next_to(x_axis4.get_end(), DOWN, buff=0.08)
        y_lbl4 = zh("容量 (bit)", size=15, color=WHITE_TXT).next_to(y_axis4.get_end(), RIGHT, buff=0.10)

        # Rebuild the exact 4-color stacked layers from Step 3 at full vertical scale!
        s4_layers = VGroup()
        run_h = np.zeros_like(xs_grid)
        for spec in wire_specs:
            add_h = np.zeros_like(xs_grid)
            for p0, p1 in spec["segs"]:
                xl, xr = min(p0[0], p1[0]), max(p0[0], p1[0])
                add_h += np.where((xs_grid >= xl) & (xs_grid <= xr), spec["cap"], 0.0)
            s4_layers.add(
                build_stacked_layer_poly(
                    xs_grid, run_h, add_h, axis_x1, axis4_y0, y_unit4, spec["color"], fill_opacity=0.35
                )
            )
            run_h = run_h + add_h

        # Golden demand rectangle on exact triangle shadow interval [xmin2, xmax2]
        dem_rect4 = Rectangle(
            width=xmax2 - xmin2, height=y_unit4,
            fill_color=GOLD, fill_opacity=0.22, stroke_color=GOLD, stroke_width=3.2
        ).move_to([(xmin2 + xmax2) * 0.5, axis4_y0 + y_unit4 * 0.5, 0]).set_z_index(9)
        y_tick_N4 = MathTex("N", color=GOLD, font_size=26).move_to([axis_x0 - 0.25, axis4_y0 + y_unit4, 0])
        y_guide_N4 = DashedLine([axis_x0, axis4_y0 + y_unit4, 0], [xmin2, axis4_y0 + y_unit4, 0],
                                color=GOLD, stroke_width=1.5, stroke_opacity=0.55)

        sup_lbl4 = VGroup(
            zh("总供给面积", size=15, color=CYAN),
            MathTex(r"\sum_e b_e w_e(\theta)", color=CYAN, font_size=24),
        ).arrange(RIGHT, buff=0.08).move_to([-3.25, 1.56, 0]).set_z_index(10)
        dem_lbl4 = VGroup(
            zh("需求面积", size=15, color=GOLD),
            MathTex(r"N \cdot w_\triangle(\theta)", color=GOLD, font_size=24),
        ).arrange(RIGHT, buff=0.08).move_to([(xmin2 + xmax2) * 0.5, axis4_y0 + y_unit4 * 0.48, 0]).set_z_index(10)
        brace4 = Brace(Line([xmin2, axis4_y0, 0], [xmax2, axis4_y0, 0]), DOWN, color=GREEN, buff=0.10)
        brace4_lbl = MathTex(r"w_\triangle(\theta)", color=GREEN, font_size=26).next_to(brace4, DOWN, buff=0.06)

        self.play(
            FadeIn(s4_l_head), FadeIn(s4_r_head),
            Create(x_axis4), Create(y_axis4), FadeIn(x_lbl4, y_lbl4),
            run_time=0.75,
        )
        # Reveal stacked multi-color supply first, then overlay golden demand rectangle!
        self.play(LaggedStart(*[FadeIn(l) for l in s4_layers], lag_ratio=0.18), FadeIn(sup_lbl4), run_time=1.2)
        self.play(
            FadeIn(dem_rect4), FadeIn(y_tick_N4, y_guide_N4, dem_lbl4),
            GrowFromCenter(brace4), FadeIn(brace4_lbl),
            run_time=1.0,
        )
        self.wait(0.45)

        # Helper to evaluate exact stacked supply height (in units of N) at any x
        def eval_supply_h(x_val):
            total = 0.0
            for spec in wire_specs:
                for p0, p1 in spec["segs"]:
                    xl, xr = min(p0[0], p1[0]), max(p0[0], p1[0])
                    if xl <= x_val <= xr:
                        total += spec["cap"]
            return total

        # Right side 3-step integral derivation
        s4_t1 = zh("① 每一刀都成立：", size=17, color=SLATE).move_to([1.35, 1.74, 0])
        s4_eq1 = MathTex(
            r"\sum_e", r"b_e", r"\mathbf{1}_e(x)", r"\;\ge\;", r"N", r"\mathbf{1}_\triangle(x)",
            font_size=31
        )
        s4_eq1[1].set_color(CYAN)
        s4_eq1[2].set_color(VIOLET)
        s4_eq1[4].set_color(GOLD)
        s4_eq1[5].set_color(GREEN)
        s4_eq1.move_to([3.20, 1.20, 0])
        self.play(FadeIn(s4_t1), Write(s4_eq1), run_time=1.0)
        self.wait(0.35)

        # --- Animation A: Random x vertical cuts on left graph showing Supply >= Demand ---
        sample_xs = [-4.08, -3.36, -2.92]
        cut_x_tr = ValueTracker(sample_xs[0])

        def make_sample_cut():
            xv = cut_x_tr.get_value()
            sh = eval_supply_h(xv)
            y_sup = axis4_y0 + sh * y_unit4
            y_dem = axis4_y0 + y_unit4
            cut_line = DashedLine(
                [xv, axis4_y0, 0], [xv, 1.28, 0],
                color=CORAL, stroke_width=2.6, dash_length=0.10
            ).set_z_index(12)
            # Side-by-side vertical height bars at x: supply (cyan) vs demand (gold)
            sup_bar = Line(
                [xv - 0.045, axis4_y0, 0], [xv - 0.045, y_sup, 0],
                color=CYAN, stroke_width=6.0
            ).set_z_index(13)
            dem_bar = Line(
                [xv + 0.045, axis4_y0, 0], [xv + 0.045, y_dem, 0],
                color=GOLD, stroke_width=6.0
            ).set_z_index(13)
            sup_dot = Dot([xv - 0.045, y_sup, 0], radius=0.07, color=CYAN).set_z_index(14)
            dem_dot = Dot([xv + 0.045, y_dem, 0], radius=0.07, color=GOLD).set_z_index(14)
            return VGroup(cut_line, sup_bar, dem_bar, sup_dot, dem_dot)

        def make_cut_badge(xv):
            sh = eval_supply_h(xv)
            bg = RoundedRectangle(
                corner_radius=0.08, width=3.15, height=0.44,
                fill_color="#10243C", fill_opacity=0.96, stroke_color=GREEN, stroke_width=1.6
            )
            txt = VGroup(
                zh(f"供给 {sh:.2f}N", size=14, color=CYAN),
                zh("≥", size=15, color=GREEN),
                zh("需求 1.00N ✓", size=14, color=GOLD),
            ).arrange(RIGHT, buff=0.10)
            return VGroup(bg, txt).move_to([-3.30, 1.12, 0]).set_z_index(15)

        sample_cut_dyn = always_redraw(make_sample_cut)
        cut_badge = make_cut_badge(sample_xs[0])
        self.add(sample_cut_dyn)
        self.play(FadeIn(sample_cut_dyn), FadeIn(cut_badge), run_time=0.55)
        self.wait(0.75)

        for nxt_x in sample_xs[1:]:
            nxt_badge = make_cut_badge(nxt_x)
            self.play(
                cut_x_tr.animate.set_value(nxt_x),
                ReplacementTransform(cut_badge, nxt_badge),
                run_time=0.75,
                rate_func=smooth,
            )
            cut_badge = nxt_badge
            self.wait(0.75)

        self.play(FadeOut(sample_cut_dyn), FadeOut(cut_badge), run_time=0.45)
        self.remove(sample_cut_dyn)

        # --- Formula ②: Integrate both sides over x ---
        s4_t2 = zh("② 两边同时对位置 x 积分（整趟扫描累加）：", size=17, color=SLATE).move_to([2.65, 0.46, 0])
        s4_eq2 = MathTex(
            r"\sum_e", r"b_e", r"\int \mathbf{1}_e(x)\,dx",
            r"\;\ge\;", r"N", r"\int \mathbf{1}_\triangle(x)\,dx",
            font_size=30
        )
        s4_eq2[1].set_color(CYAN)
        s4_eq2[2].set_color(VIOLET)
        s4_eq2[4].set_color(GOLD)
        s4_eq2[5].set_color(GREEN)
        s4_eq2.move_to([3.15, -0.14, 0])
        self.play(FadeIn(s4_t2), Write(s4_eq2), run_time=1.15)
        self.wait(0.3)

        # --- Animation B: Vertical laser sweeps smoothly from left to right (integration!) ---
        scan4_start = axis_x0 + 0.15
        scan4_end = axis_x1 - 0.25
        scan4_tr = ValueTracker(scan4_start)

        def make_scan4_line():
            xv = scan4_tr.get_value()
            sh = eval_supply_h(xv)
            in_tri = xmin2 <= xv <= xmax2
            l_glow = Line(
                [xv, axis4_y0, 0], [xv, 1.38, 0],
                color=CORAL, stroke_width=8.5, stroke_opacity=0.20
            ).set_z_index(11)
            l_main = Line(
                [xv, axis4_y0, 0], [xv, 1.38, 0],
                color=CORAL, stroke_width=3.2
            ).set_z_index(12)
            g = VGroup(l_glow, l_main)
            if sh > 1e-6:
                y_sup = axis4_y0 + sh * y_unit4
                g.add(
                    Line([xv, axis4_y0, 0], [xv, y_sup, 0], color=CYAN, stroke_width=5.0, stroke_opacity=0.85).set_z_index(13),
                    Dot([xv, y_sup, 0], radius=0.075, color=CYAN).set_z_index(14),
                )
            if in_tri:
                y_dem = axis4_y0 + y_unit4
                g.add(Dot([xv, y_dem, 0], radius=0.075, color=GOLD).set_z_index(15))
            return g

        scan4_dyn = always_redraw(make_scan4_line)
        self.add(scan4_dyn)
        self.play(FadeIn(scan4_dyn), run_time=0.3)
        self.play(scan4_tr.animate.set_value(scan4_end), run_time=2.5, rate_func=linear)
        self.wait(0.35)
        self.play(FadeOut(scan4_dyn), run_time=0.35)
        self.remove(scan4_dyn)

        # --- Final Master Inequality Box (Emerald Green) ---
        final_box4 = RoundedRectangle(
            corner_radius=0.16, width=5.75, height=1.04,
            fill_color="#0D2620", fill_opacity=0.96, stroke_color=GREEN, stroke_width=2.8
        ).move_to([3.15, -1.26, 0])
        final_eq4 = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"w_e(\theta)",
            r"\;\ge\;", r"N", r"\cdot", r"w_\triangle(\theta)",
            font_size=37
        )
        final_eq4[0].set_color(WHITE_TXT)
        final_eq4[1].set_color(CYAN)
        final_eq4[2].set_color(WHITE_TXT)
        final_eq4[3].set_color(CYAN)
        final_eq4[4].set_color(WHITE_TXT)
        final_eq4[5].set_color(GOLD)
        final_eq4[6].set_color(WHITE_TXT)
        final_eq4[7].set_color(GREEN)
        final_eq4.move_to(final_box4)

        self.play(FadeIn(final_box4), Write(final_eq4), run_time=1.25)
        self.wait(0.4)

        # --- Animation C: Variable-by-variable explanation + plain-language summary ---
        exp4_box = RoundedRectangle(
            corner_radius=0.12, width=5.75, height=0.66,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([3.15, -2.36, 0])

        var_steps = [
            (final_eq4[1], CYAN, "#10243C", "b_e：第 e 根导线的信息容量（单位 bit）", sup_lbl4),
            (final_eq4[3], CYAN, "#10243C", "w_e(θ)：导线 e 在角度 θ 下的影子宽（单位 m）", s4_layers),
            (final_eq4[5], GOLD, "#211B10", "N：三顶点要求共享的目标信息量（单位 bit）", y_tick_N4),
            (final_eq4[7], GREEN, "#0D2620", "w_△(θ)：三角形在角度 θ 下的影子宽（单位 m）", VGroup(brace4, brace4_lbl)),
        ]

        curr_ul = None
        curr_txt = None
        for idx, (tok, col, bg_col, desc_str, left_target) in enumerate(var_steps):
            nxt_ul = Underline(tok, color=col, buff=0.06, stroke_width=3.2)
            nxt_txt = zh(desc_str, size=15, color=col).move_to(exp4_box)
            if idx == 0:
                self.play(
                    FadeIn(exp4_box),
                    FadeIn(nxt_txt, shift=UP * 0.08),
                    Create(nxt_ul),
                    Indicate(left_target, color=col, scale_factor=1.06),
                    run_time=0.85,
                )
            else:
                self.play(
                    FadeOut(curr_ul),
                    Create(nxt_ul),
                    exp4_box.animate.set_stroke(col).set_fill(bg_col, opacity=0.95),
                    ReplacementTransform(curr_txt, nxt_txt),
                    Indicate(left_target, color=col, scale_factor=1.05),
                    run_time=0.85,
                )
            curr_ul = nxt_ul
            curr_txt = nxt_txt
            self.wait(1.15)

        # Plain-language synthesis ("大白话")
        plain_txt = zh("大白话：全网导线「容量×影子」总和 ≥ N × 三角形影子宽！", size=14, color=GREEN).move_to(exp4_box)
        self.play(
            FadeOut(curr_ul),
            exp4_box.animate.set_stroke(GREEN).set_fill("#0D2620", opacity=0.96),
            ReplacementTransform(curr_txt, plain_txt),
            run_time=0.75,
        )
        self.play(Circumscribe(final_box4, color=GREEN, fade_out=True), run_time=1.0)
        self.wait(1.65)

        # Bridge note to Scene 04
        bridge_txt4 = zh("对任意角度 θ 成立 → 下一幕转一圈取平均，代入柯西公式！", size=14, color=GOLD).move_to(exp4_box)
        self.play(
            exp4_box.animate.set_stroke(GOLD).set_fill("#211B10", opacity=0.95),
            ReplacementTransform(plain_txt, bridge_txt4),
            run_time=0.75,
        )
        self.wait(1.4)

