from math import cos, pi, sin, sqrt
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


def add_bg_and_header(scene):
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

    header_dot = Dot(radius=0.07, color=GOLD).move_to([-6.3, 3.55, 0])
    header_title = zh("柯西填空：1.5 红线与浪费在哪", size=23, color=WHITE_TXT).next_to(
        header_dot, RIGHT, buff=0.18
    )
    header_idx = Text("04 / 08", font="Consolas", font_size=20, color=SLATE).move_to([6.2, 3.55, 0])
    header_line = Line([-6.5, 3.22, 0], [6.5, 3.22, 0], color="#1E2D45", stroke_width=2)
    scene.add(header_dot, header_title, header_idx, header_line)


def segment_line_intersection(p0, p1, line_pt, line_dir):
    """Intersection of segment p0-p1 with infinite line through line_pt in direction line_dir."""
    v = p1 - p0
    # Solve p0 + t*v = line_pt + s*line_dir in 2D
    det = v[0] * (-line_dir[1]) - v[1] * (-line_dir[0])
    if abs(det) < 1e-6:
        return None
    dx = line_pt[0] - p0[0]
    dy = line_pt[1] - p0[1]
    t = (dx * (-line_dir[1]) - dy * (-line_dir[0])) / det
    if 0.0 <= t <= 1.0:
        return p0 + t * v
    return None


def make_equilateral_pts(center, radius):
    """Top vertex A, bottom-left B, bottom-right C."""
    angles = [pi / 2, pi / 2 + 2 * pi / 3, pi / 2 + 4 * pi / 3]
    return [center + np.array([radius * cos(a), radius * sin(a), 0]) for a in angles]


# =============================================================================
# STATIC PREVIEW 1: CAUCHY FILL-IN & 1.5 FLOOR DERIVATION
# =============================================================================
class Scene04Step1(Scene):
    def construct(self):
        add_bg_and_header(self)

        panel = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        divider = Line([-0.65, 2.55, 0], [-0.65, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)
        self.add(panel, divider)

        # Left column: Rotating scan angle + Cauchy recall card
        l_cx = -3.48
        l_head = zh("步骤 1：转一圈取平均 + 柯西结论", size=19, color=CYAN).move_to([l_cx, 2.38, 0])
        self.add(l_head)

        tc = np.array([l_cx, 0.72, 0])
        tr = 1.05
        A, B, C = make_equilateral_pts(tc, tr)
        ring = Circle(radius=1.42, color=VIOLET, stroke_width=1.8, stroke_opacity=0.45).move_to(tc)
        rot_arc = Arc(radius=1.42, start_angle=0.15, angle=1.35, arc_center=tc, color=VIOLET, stroke_width=3.2)
        rot_tip = Arrow(
            tc + np.array([1.42 * cos(1.42), 1.42 * sin(1.42), 0]),
            tc + np.array([1.42 * cos(1.56), 1.42 * sin(1.56), 0]),
            buff=0, color=VIOLET, stroke_width=3.0, tip_length=0.16
        )
        tri = Polygon(A, B, C, color=GOLD, stroke_width=4.0, fill_color=GOLD, fill_opacity=0.12)
        verts = VGroup()
        for pt, name, off in [(A, "A", UP * 0.25), (B, "B", DL * 0.24), (C, "C", DR * 0.24)]:
            verts.add(Dot(pt, radius=0.075, color=GOLD), MathTex(name, color=GOLD, font_size=24).move_to(pt + off))

        # Rotating parallel laser beam lines
        th = 0.52
        d_vec = np.array([-sin(th), cos(th), 0])
        n_vec = np.array([cos(th), sin(th), 0])
        lasers = VGroup(*[
            DashedLine(
                tc + s * n_vec - 1.32 * d_vec,
                tc + s * n_vec + 1.32 * d_vec,
                color=CORAL, stroke_width=2.2 if abs(s) < 0.05 else 1.4,
                stroke_opacity=0.85 if abs(s) < 0.05 else 0.35, dash_length=0.12
            )
            for s in [-0.75, 0.0, 0.75]
        ])
        th_tag = MathTex(r"\theta \in [0, \pi]", color=VIOLET, font_size=25).move_to([l_cx, -0.98, 0])
        self.add(ring, rot_arc, rot_tip, lasers, tri, verts, th_tag)

        # Cauchy recall card on bottom left (from Scene 02)
        ref_box = RoundedRectangle(
            corner_radius=0.14, width=4.95, height=1.52,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([l_cx, -1.98, 0])
        ref_head = zh("回顾 Scene 02 · 柯西平均影子公式", size=15, color=CYAN).move_to([l_cx, -1.44, 0])
        ref_l1 = VGroup(
            zh("单根导线：", size=15, color=SLATE),
            MathTex(r"\overline{w}_e", r"=", r"\frac{2 L_e}{\pi}", font_size=25),
        ).arrange(RIGHT, buff=0.10)
        ref_l1[1][0].set_color(CYAN)
        ref_l1[1][2].set_color(CYAN)
        ref_l1.move_to([l_cx, -1.90, 0])

        ref_l2 = VGroup(
            zh("等边三角形：", size=15, color=SLATE),
            MathTex(r"\overline{w}_\triangle", r"=", r"\frac{P}{\pi}", r"=", r"\frac{3}{\pi}", font_size=25),
        ).arrange(RIGHT, buff=0.10)
        ref_l2[1][0].set_color(GREEN)
        ref_l2[1][2].set_color(GOLD)
        ref_l2[1][4].set_color(GOLD)
        ref_l2.move_to([l_cx, -2.44, 0])
        self.add(ref_box, ref_head, ref_l1, ref_l2)

        # Right column: 3-step fill-in & cancellation -> 1.5 floor
        r_cx = 2.85
        r_head = zh("柯西填空 → 三行约分锁死 1.5 地板", size=20, color=WHITE_TXT).move_to([r_cx, 2.38, 0])
        self.add(r_head)

        # Row 1: Take average over all angles
        t1 = zh("① 对每个角度 θ 均成立，转一圈取平均：", size=16, color=SLATE).move_to([2.15, 1.72, 0])
        eq1 = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\overline{w}_e",
            r"\;\ge\;", r"N", r"\cdot", r"\overline{w}_\triangle",
            font_size=34
        )
        eq1[1].set_color(CYAN)
        eq1[3].set_color(CYAN)
        eq1[5].set_color(GOLD)
        eq1[7].set_color(GREEN)
        eq1.move_to([r_cx, 1.12, 0])
        self.add(t1, eq1)

        # Row 2: Substitute Cauchy formulas + cancel pi!
        t2 = zh("② 把柯西平均影子公式直接做填空，约掉两边 π：", size=16, color=SLATE).move_to([2.45, 0.36, 0])
        eq2 = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\frac{2 L_e}{\pi}",
            r"\;\ge\;", r"N", r"\cdot", r"\frac{3}{\pi}",
            font_size=34
        )
        eq2[1].set_color(CYAN)
        eq2[3].set_color(CYAN)
        eq2[5].set_color(GOLD)
        eq2[7].set_color(GOLD)
        eq2.move_to([r_cx, -0.32, 0])

        # Coral cancellation slashes over pi on both sides
        pi_l = eq2[3][-1]
        pi_r = eq2[7][-1]
        slash_l = Line(
            pi_l.get_corner(DL) + [-0.05, -0.04, 0],
            pi_l.get_corner(UR) + [0.05, 0.04, 0],
            color=CORAL, stroke_width=4.2
        )
        slash_r = Line(
            pi_r.get_corner(DL) + [-0.05, -0.04, 0],
            pi_r.get_corner(UR) + [0.05, 0.04, 0],
            color=CORAL, stroke_width=4.2
        )
        self.add(t2, eq2, slash_l, slash_r)

        # Row 3: Golden 1.5 Floor Box
        floor_box = RoundedRectangle(
            corner_radius=0.16, width=6.25, height=1.12,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.8
        ).move_to([r_cx, -1.48, 0])
        floor_eq = MathTex(
            r"\frac{\sum_e b_e L_e}{N}", r"\;\ge\;", r"\frac{3}{2}", r"=", r"1.5\;\text{bit}\cdot\text{m}",
            font_size=38
        )
        floor_eq[0].set_color(CYAN)
        floor_eq[2].set_color(GOLD)
        floor_eq[4].set_color(GOLD)
        floor_eq.move_to(floor_box)
        self.add(floor_box, floor_eq)

        # Plain-language bottom strip
        plain_box = RoundedRectangle(
            corner_radius=0.10, width=6.25, height=0.56,
            fill_color="#0D2620", fill_opacity=0.95, stroke_color=GREEN, stroke_width=1.6
        ).move_to([r_cx, -2.44, 0])
        plain_txt = zh("大白话：每共享 1 bit，全网至少花 1.5 bit·m，像引力一样锁死！", size=14, color=GREEN).move_to(plain_box)
        self.add(plain_box, plain_txt)


def make_tilted_tri_pts(center, radius):
    """Equilateral triangle matching Scene 03 orientation: A left (172°), B top-right (52°), C bottom-right (292°)."""
    angles = [172 * pi / 180, 52 * pi / 180, 292 * pi / 180]
    return [center + np.array([radius * cos(a), radius * sin(a), 0]) for a in angles]


def build_scheme_supply_layers(segs, edge_cap, demand_N, x_clip, axis_y0, y_unit, base_col, waste_col, xs_grid):
    """Build two-part stacked supply polygons clipped to x <= x_clip:
    - useful part (height <= demand_N) in base_col
    - protruding waste part (height > demand_N) in waste_col
    """
    h = np.zeros_like(xs_grid)
    for p0, p1 in segs:
        xl, xr = min(p0[0], p1[0]), max(p0[0], p1[0])
        h += np.where((xs_grid >= xl) & (xs_grid <= xr), float(edge_cap), 0.0)

    def make_band_polys(low_arr, high_arr, col, opacity, stroke_w=2.0):
        mask = (xs_grid <= x_clip) & ((high_arr - low_arr) > 1e-6)
        if not np.any(mask):
            return VGroup()
        idx = np.where(mask)[0]
        splits = np.where(np.diff(idx) > 1)[0] + 1
        polys = VGroup()
        for g in np.split(idx, splits):
            if len(g) < 2:
                continue
            xs = xs_grid[g]
            lo = low_arr[g]
            hi = high_arr[g]
            pts = [[xs[0], axis_y0 + lo[0] * y_unit, 0]]
            for xv, hv in zip(xs, hi):
                pts.append([xv, axis_y0 + hv * y_unit, 0])
            for xv, lv in zip(xs[::-1], lo[::-1]):
                pts.append([xv, axis_y0 + lv * y_unit, 0])
            polys.add(Polygon(
                *pts,
                fill_color=col, fill_opacity=opacity,
                stroke_color=col, stroke_width=stroke_w
            ))
        return polys

    useful_hi = np.minimum(h, float(demand_N))
    useful_polys = make_band_polys(np.zeros_like(h), useful_hi, base_col, 0.34, stroke_w=2.0)
    waste_polys = make_band_polys(np.full_like(h, float(demand_N)), np.maximum(h, float(demand_N)), waste_col, 0.62, stroke_w=2.4)
    return VGroup(useful_polys, waste_polys)


SCENE04_SCHEME_SPECS = [
    {
        "title": "方案 ① 链条 B-A-C",
        "cost": "每边1bit · 2×1 = 2.00",
        "color": CORAL,
        "base_col": CYAN,
        "waste_col": CORAL,
        "fill": "#2A1216",
        "badge": "供给 > 需求 → 浪费 33.3%",
        "sub": "每边 1 bit：左侧重叠高出 N=1",
        "callout": "多余 +1",
        "mode": "chain",
        "edge_cap": 1.0,
        "N": 1,
    },
    {
        "title": "方案 ② 费马点中心",
        "cost": "每边1bit · 3×0.577 = 1.732",
        "color": AMBER,
        "base_col": CYAN,
        "waste_col": CORAL,
        "fill": "#281D0F",
        "badge": "供给 > 需求 → 浪费 15.5%",
        "sub": "每边 1 bit：右侧仍重叠高出 N=1",
        "callout": "多余 +1",
        "mode": "fermat",
        "edge_cap": 1.0,
        "N": 1,
    },
    {
        "title": "方案 ③ 外框三边",
        "cost": "每边0.5bit · 3×0.5 = 1.50",
        "color": GREEN,
        "base_col": GREEN,
        "waste_col": GREEN,
        "fill": "#0D2620",
        "badge": "供给 = 需求 → 零浪费！",
        "sub": "每根线仅 0.5 bit：0.5+0.5=1",
        "callout": "0.5+0.5=1",
        "mode": "frame",
        "edge_cap": 0.5,
        "N": 1,
    },
]


# =============================================================================
# STATIC PREVIEW 2: THREE-SCHEME SUPPLY-VS-DEMAND INTEGRAL COMPARISON
# =============================================================================
class Scene04Step2(Scene):
    def construct(self):
        add_bg_and_header(self)

        # Top banner locking 1.5 floor
        banner = RoundedRectangle(
            corner_radius=0.14, width=12.6, height=0.64,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.0
        ).move_to([0.0, 2.54, 0])
        banner_txt = zh("统一目标 N = 1 bit —— 用供给 vs 需求积分一眼看穿“浪费”！", size=19, color=GOLD).move_to(banner)
        self.add(banner, banner_txt)

        xs = [-4.25, 0.0, 4.25]
        card_w, card_h = 3.98, 4.46
        card_y = -0.18
        r_tri = 0.72
        axis_y0 = -1.56
        y_unit = 0.44  # 1 bit = 0.44, 2 bit = 0.88

        for cx, sp in zip(xs, SCENE04_SCHEME_SPECS):
            col = sp["color"]
            N_val = sp["N"]
            ecap = sp["edge_cap"]
            card = RoundedRectangle(
                corner_radius=0.18, width=card_w, height=card_h,
                fill_color=CARD_FILL, fill_opacity=0.94, stroke_color=col, stroke_width=2.2
            ).move_to([cx, card_y, 0])
            c_title = zh(sp["title"], size=18, color=col).move_to([cx, 1.76, 0])
            c_cost = zh(sp["cost"], size=15, color=WHITE_TXT, weight=BOLD).move_to([cx, 1.42, 0])
            self.add(card, c_title, c_cost)

            # Upper tilted equilateral triangle
            tc = np.array([cx + 0.14, 0.56, 0])
            A, B, C = make_tilted_tri_pts(tc, r_tri)
            xmin = min(A[0], B[0], C[0])
            xmax = max(A[0], B[0], C[0])
            self.add(Polygon(A, B, C, color=SLATE, stroke_width=1.4, stroke_opacity=0.35))

            if sp["mode"] == "chain":
                segs = [(A, B), (A, C)]
            elif sp["mode"] == "fermat":
                segs = [(tc, A), (tc, B), (tc, C)]
            else:
                segs = [(A, B), (B, C), (C, A)]

            for p0, p1 in segs:
                self.add(Line(p0, p1, color=col, stroke_width=4.8).set_z_index(5))
            if sp["mode"] == "frame":
                for p0, p1 in segs:
                    mid = 0.5 * (p0 + p1)
                    out_v = mid - tc
                    out_u = out_v / np.linalg.norm(out_v)
                    self.add(Text("0.5", font="Consolas", font_size=14, color=GREEN, weight=BOLD).move_to(mid + out_u * 0.22).set_z_index(9))
            if sp["mode"] == "fermat":
                self.add(Dot(tc, radius=0.075, color=VIOLET).set_z_index(8))
            for pt, name, off in [(A, "A", LEFT * 0.22), (B, "B", UR * 0.18), (C, "C", DR * 0.18)]:
                self.add(Dot(pt, radius=0.065, color=WHITE_TXT).set_z_index(8))
                self.add(MathTex(name, color=WHITE_TXT, font_size=19).move_to(pt + off).set_z_index(9))

            # Vertical dashed projection guides from triangle shadow [xmin, xmax] to integral axis
            self.add(
                DashedLine(A, [xmin, axis_y0, 0], color=GOLD, stroke_width=1.2, stroke_opacity=0.45),
                DashedLine(B, [xmax, axis_y0, 0], color=GOLD, stroke_width=1.2, stroke_opacity=0.45),
            )

            # Lower Supply vs Demand integral axes (1:1 horizontally aligned with triangle!)
            ax_x0 = cx - 1.42
            ax_x1 = cx + 1.38
            x_axis = Arrow([ax_x0, axis_y0, 0], [ax_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=1.8, tip_length=0.13)
            y_axis = Arrow([ax_x0, axis_y0, 0], [ax_x0, axis_y0 + 1.12, 0], buff=0, color=SLATE, stroke_width=1.8, tip_length=0.13)
            self.add(x_axis, y_axis)
            self.add(MathTex("x", color=CORAL, font_size=18).next_to(x_axis.get_end(), DOWN, buff=0.05))

            # Stacked Supply polygons (useful + protruding waste!)
            xs_grid = np.linspace(ax_x0 + 0.08, ax_x1 - 0.15, 160)
            supply_layers = build_scheme_supply_layers(
                segs, ecap, N_val, ax_x1, axis_y0, y_unit, sp["base_col"], sp["waste_col"], xs_grid
            )
            self.add(supply_layers)
            if sp["mode"] == "frame":
                # Show the 0.5 + 0.5 horizontal seam inside the N=1 supply box
                mid_seam = DashedLine(
                    [xmin, axis_y0 + 0.5 * y_unit, 0], [xmax, axis_y0 + 0.5 * y_unit, 0],
                    color=GREEN, stroke_width=1.5, stroke_opacity=0.75
                ).set_z_index(8)
                self.add(mid_seam)

            # Gold Demand rectangle (uniform height N=1 across all 3 cards!)
            dem_h = N_val * y_unit
            dem_rect = Rectangle(
                width=xmax - xmin, height=dem_h,
                fill_color=GOLD, fill_opacity=0.12, stroke_color=GOLD, stroke_width=2.6
            ).move_to([(xmin + xmax) * 0.5, axis_y0 + dem_h * 0.5, 0]).set_z_index(9)
            n_tick = MathTex(r"N=1", color=GOLD, font_size=17).move_to([ax_x0 - 0.30, axis_y0 + dem_h, 0])
            n_guide = DashedLine(
                [ax_x0, axis_y0 + dem_h, 0], [xmax + 0.12, axis_y0 + dem_h, 0],
                color=GOLD, stroke_width=1.4, stroke_opacity=0.65
            ).set_z_index(10)
            self.add(dem_rect, n_tick, n_guide)

            # Callout label pointing right at the protruding waste or flush fit!
            if sp["mode"] == "chain":
                call_x = 0.5 * (A[0] + C[0])
                call_txt = zh(sp["callout"], size=13, color=CORAL).move_to([call_x, axis_y0 + 2.0 * y_unit + 0.17, 0]).set_z_index(12)
            elif sp["mode"] == "fermat":
                call_x = 0.5 * (tc[0] + C[0])
                call_txt = zh(sp["callout"], size=13, color=CORAL).move_to([call_x, axis_y0 + 2.0 * y_unit + 0.17, 0]).set_z_index(12)
            else:
                call_x = 0.5 * (xmin + xmax)
                call_txt = zh(sp["callout"], size=13, color=GREEN).move_to([call_x, axis_y0 + 1.0 * y_unit + 0.22, 0]).set_z_index(12)
            self.add(call_txt)

            # Bottom badge + explanation
            badge_bg = RoundedRectangle(
                corner_radius=0.10, width=3.62, height=0.46,
                fill_color=sp["fill"], fill_opacity=0.96, stroke_color=col, stroke_width=1.6
            ).move_to([cx, -1.94, 0])
            badge_txt = zh(sp["badge"], size=14, color=col).move_to(badge_bg)
            sub_txt = zh(sp["sub"], size=12, color=SLATE, weight=NORMAL).move_to([cx, -2.28, 0])
            self.add(badge_bg, badge_txt, sub_txt)

        # Bottom cliffhanger bar leading to Scene 05
        hook_box = RoundedRectangle(
            corner_radius=0.12, width=12.6, height=0.56,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([0.0, -2.88, 0])
        hook_txt = zh("悬念：经典单线传不了“0.5 比特”——那怎么打包放大，真从外框里榨出 1.5？", size=17, color=CYAN).move_to(hook_box)
        self.add(hook_box, hook_txt)


# =============================================================================
# FULL ANIMATED SCENE 04: CAUCHY FILL-IN + THREE-SCHEME WASTE COMPARISON
# =============================================================================
class CauchyFillScene04(Scene):
    def construct(self):
        add_bg_and_header(self)
        persistent_mobs = set(self.mobjects)

        # ---------------------------------------------------------------------
        # PART 1: ROTATING AVERAGE + CAUCHY FILL-IN -> 1.5 FLOOR
        # ---------------------------------------------------------------------
        panel = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        divider = Line([-0.65, 2.55, 0], [-0.65, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)

        l_cx = -3.48
        r_cx = 2.85
        l_head = zh("步骤 1：转一圈取平均 + 柯西结论", size=19, color=CYAN).move_to([l_cx, 2.38, 0])
        r_head = zh("柯西填空 → 三行约分锁死 1.5 地板", size=20, color=WHITE_TXT).move_to([r_cx, 2.38, 0])

        tc = np.array([l_cx, 0.72, 0])
        tr = 1.05
        A, B, C = make_equilateral_pts(tc, tr)
        ring = Circle(radius=1.42, color=VIOLET, stroke_width=1.8, stroke_opacity=0.45).move_to(tc)
        tri = Polygon(A, B, C, color=GOLD, stroke_width=4.0, fill_color=GOLD, fill_opacity=0.12)
        verts = VGroup()
        for pt, name, off in [(A, "A", UP * 0.25), (B, "B", DL * 0.24), (C, "C", DR * 0.24)]:
            verts.add(Dot(pt, radius=0.075, color=GOLD), MathTex(name, color=GOLD, font_size=24).move_to(pt + off))

        # Build rotating lasers & arc ONCE and use rigid rotation updater (zero dash jitter!)
        rot_beams = VGroup(*[
            DashedLine(
                tc + np.array([s, -1.32, 0]),
                tc + np.array([s, 1.32, 0]),
                color=CORAL, stroke_width=2.4 if abs(s) < 0.05 else 1.4,
                stroke_opacity=0.88 if abs(s) < 0.05 else 0.35, dash_length=0.14
            )
            for s in [-0.75, 0.0, 0.75]
        ])
        rot_arc = Arc(
            radius=1.42, start_angle=-0.95, angle=0.95,
            arc_center=tc, color=VIOLET, stroke_width=3.2
        )
        rot_lasers = VGroup(rot_arc, rot_beams)
        th_tag = MathTex(r"\theta \in [0, \pi]", color=VIOLET, font_size=25).move_to([l_cx, -0.98, 0])

        # Cauchy recall card on bottom left
        ref_box = RoundedRectangle(
            corner_radius=0.14, width=4.95, height=1.52,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([l_cx, -1.98, 0])
        ref_head = zh("回顾 Scene 02 · 柯西平均影子公式", size=15, color=CYAN).move_to([l_cx, -1.44, 0])
        ref_l1 = VGroup(
            zh("单根导线：", size=15, color=SLATE),
            MathTex(r"\overline{w}_e", r"=", r"\frac{2 L_e}{\pi}", font_size=25),
        ).arrange(RIGHT, buff=0.10)
        ref_l1[1][0].set_color(CYAN)
        ref_l1[1][2].set_color(CYAN)
        ref_l1.move_to([l_cx, -1.90, 0])

        ref_l2 = VGroup(
            zh("等边三角形：", size=15, color=SLATE),
            MathTex(r"\overline{w}_\triangle", r"=", r"\frac{P}{\pi}", r"=", r"\frac{3}{\pi}", font_size=25),
        ).arrange(RIGHT, buff=0.10)
        ref_l2[1][0].set_color(GREEN)
        ref_l2[1][2].set_color(GOLD)
        ref_l2[1][4].set_color(GOLD)
        ref_l2.move_to([l_cx, -2.44, 0])
        ref_group = VGroup(ref_box, ref_head, ref_l1, ref_l2)

        self.play(
            FadeIn(panel), Create(divider),
            FadeIn(l_head), FadeIn(r_head),
            FadeIn(ring), Create(tri), FadeIn(verts), FadeIn(th_tag),
            FadeIn(rot_lasers),
            run_time=0.9,
        )
        # Smooth rigid continuous rotation around tc (zero dash jitter!)
        rot_lasers.add_updater(lambda m, dt: m.rotate(0.32 * dt, about_point=tc))

        # Step 1A: Start from Scene 03 formula -> morph to average over all angles
        t1_pre = zh("① 承接上一幕（对任意角度 θ 均成立）：", size=16, color=SLATE).move_to([2.18, 1.72, 0])
        eq1_pre = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"w_e(\theta)",
            r"\;\ge\;", r"N", r"\cdot", r"w_\triangle(\theta)",
            font_size=34
        )
        eq1_pre[1].set_color(CYAN)
        eq1_pre[3].set_color(CYAN)
        eq1_pre[5].set_color(GOLD)
        eq1_pre[7].set_color(GREEN)
        eq1_pre.move_to([r_cx, 1.12, 0])
        self.play(FadeIn(t1_pre), Write(eq1_pre), run_time=1.0)
        self.wait(0.75)

        t1_avg = zh("① 对每个角度 θ 均成立，转一圈取平均：", size=16, color=SLATE).move_to([2.15, 1.72, 0])
        eq1_avg = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\overline{w}_e",
            r"\;\ge\;", r"N", r"\cdot", r"\overline{w}_\triangle",
            font_size=34
        )
        eq1_avg[1].set_color(CYAN)
        eq1_avg[3].set_color(CYAN)
        eq1_avg[5].set_color(GOLD)
        eq1_avg[7].set_color(GREEN)
        eq1_avg.move_to([r_cx, 1.12, 0])

        self.play(ReplacementTransform(t1_pre, t1_avg), ReplacementTransform(eq1_pre, eq1_avg), run_time=1.0)
        self.wait(0.6)

        # Step 1B: Reveal Cauchy recall card, slide copy of eq1 down to eq2, then fly Cauchy fractions in!
        self.play(FadeIn(ref_group, shift=UP * 0.15), run_time=0.85)
        self.wait(0.45)

        t2 = zh("② 将公式 ① 下移，代入左侧柯西平均影子：", size=16, color=SLATE).move_to([2.35, 0.36, 0])
        eq2_draft = eq1_avg.copy()
        self.play(
            FadeIn(t2),
            eq2_draft.animate.move_to([r_cx, -0.32, 0]),
            run_time=0.9,
            rate_func=smooth,
        )
        self.wait(0.35)

        eq2 = MathTex(
            r"\sum_e", r"b_e", r"\cdot", r"\frac{2 L_e}{\pi}",
            r"\;\ge\;", r"N", r"\cdot", r"\frac{3}{\pi}",
            font_size=34
        )
        eq2[1].set_color(CYAN)
        eq2[3].set_color(CYAN)
        eq2[5].set_color(GOLD)
        eq2[7].set_color(GOLD)
        eq2.move_to([r_cx, -0.32, 0])

        # Dynamic substitution 1: fly 2L_e/pi from left Cauchy card into eq2_draft[3]
        fly_we = ref_l1[1][2].copy()
        self.play(
            Indicate(ref_l1, color=CYAN, scale_factor=1.06),
            FadeOut(eq2_draft[3], scale=0.6),
            Transform(fly_we, eq2[3], path_arc=-0.35),
            Transform(eq2_draft[0], eq2[0]),
            Transform(eq2_draft[1], eq2[1]),
            Transform(eq2_draft[2], eq2[2]),
            run_time=1.05,
        )
        self.wait(0.25)

        # Dynamic substitution 2: fly 3/pi from left Cauchy card into eq2_draft[7]
        fly_wtri = ref_l2[1][4].copy()
        self.play(
            Indicate(ref_l2, color=GOLD, scale_factor=1.06),
            FadeOut(eq2_draft[7], scale=0.6),
            Transform(fly_wtri, eq2[7], path_arc=-0.25),
            Transform(eq2_draft[4], eq2[4]),
            Transform(eq2_draft[5], eq2[5]),
            Transform(eq2_draft[6], eq2[6]),
            run_time=1.05,
        )
        # Swap cleanly to eq2 for crisp indexing (remove both parent and animated submobjects!)
        self.remove(eq2_draft, *eq2_draft, fly_we, fly_wtri)
        self.add(eq2)
        self.wait(0.45)

        # Step 1C: Slash pi on both sides!
        t2_cancel = zh("② 两边同时约掉 π，再把 2 和 N 左右移项：", size=16, color=CORAL).move_to([2.35, 0.36, 0])
        pi_l = eq2[3][-1]
        pi_r = eq2[7][-1]
        slash_l = Line(
            pi_l.get_corner(DL) + [-0.05, -0.04, 0],
            pi_l.get_corner(UR) + [0.05, 0.04, 0],
            color=CORAL, stroke_width=4.2
        )
        slash_r = Line(
            pi_r.get_corner(DL) + [-0.05, -0.04, 0],
            pi_r.get_corner(UR) + [0.05, 0.04, 0],
            color=CORAL, stroke_width=4.2
        )
        self.play(
            ReplacementTransform(t2, t2_cancel),
            Create(slash_l), Create(slash_r),
            run_time=0.85,
        )
        self.wait(0.55)

        # Step 1D: Cross-swap variables (N right->left denom, 2 left->right denom) into Golden 1.5 Floor Box!
        floor_box = RoundedRectangle(
            corner_radius=0.16, width=6.25, height=1.12,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.8
        ).move_to([r_cx, -1.48, 0])

        lhs_num = MathTex(r"\sum_e b_e L_e", color=CYAN, font_size=33)
        lhs_bar = Line(LEFT * 0.92, RIGHT * 0.92, color=WHITE_TXT, stroke_width=2.2)
        lhs_den = MathTex(r"N", color=GOLD, font_size=33)
        lhs_frac = VGroup(lhs_num, lhs_bar, lhs_den).arrange(DOWN, buff=0.07)

        ge_sym = MathTex(r"\ge", color=WHITE_TXT, font_size=36)

        rhs_num = MathTex(r"3", color=GOLD, font_size=33)
        rhs_bar = Line(LEFT * 0.26, RIGHT * 0.26, color=WHITE_TXT, stroke_width=2.2)
        rhs_den = MathTex(r"2", color=CYAN, font_size=33)
        rhs_frac = VGroup(rhs_num, rhs_bar, rhs_den).arrange(DOWN, buff=0.07)

        eq_res = MathTex(r"=\;1.5\;\text{bit}\cdot\text{m}", color=GOLD, font_size=36)
        floor_eq = VGroup(lhs_frac, ge_sym, rhs_frac, eq_res).arrange(RIGHT, buff=0.18).move_to(floor_box)

        # Create dynamic cross-moving copies from eq2
        mover_sum = VGroup(eq2[0], eq2[1], eq2[3][1], eq2[3][2]).copy()
        mover_2 = eq2[3][0].copy()
        mover_ge = eq2[4].copy()
        mover_N = eq2[5].copy()
        mover_3 = eq2[7][0].copy()

        self.play(FadeIn(floor_box), run_time=0.45)
        self.play(
            Transform(mover_sum, lhs_num),
            Transform(mover_ge, ge_sym),
            Transform(mover_3, rhs_num),
            Transform(mover_N, lhs_den, path_arc=0.55),   # N flies from right to left denominator!
            Transform(mover_2, rhs_den, path_arc=-0.55),  # 2 flies from left to right denominator!
            Create(lhs_bar),
            Create(rhs_bar),
            run_time=1.35,
            rate_func=smooth,
        )
        self.play(Write(eq_res), run_time=0.85)
        self.play(Circumscribe(floor_box, color=GOLD, fade_out=True), run_time=0.9)

        plain_box = RoundedRectangle(
            corner_radius=0.10, width=6.25, height=0.56,
            fill_color="#0D2620", fill_opacity=0.95, stroke_color=GREEN, stroke_width=1.6
        ).move_to([r_cx, -2.44, 0])
        plain_txt = zh("大白话：每共享 1 bit，全网至少花 1.5 bit·m，像引力一样锁死！", size=14, color=GREEN).move_to(plain_box)
        self.play(FadeIn(plain_box), FadeIn(plain_txt, shift=UP * 0.08), run_time=0.75)
        self.wait(1.5)

        # Clear ALL Part 1 mobjects cleanly (guaranteed zero ghost remnants!)
        rot_lasers.clear_updaters()
        part1_all = Group(*[m for m in list(self.mobjects) if m not in persistent_mobs])
        self.play(FadeOut(part1_all, shift=LEFT * 0.35), run_time=0.65)
        self.remove(*[m for m in list(self.mobjects) if m not in persistent_mobs])

        # ---------------------------------------------------------------------
        # PART 2: THREE-SCHEME SUPPLY-VS-DEMAND INTEGRAL COMPARISON
        # Beat A: Show all 3 schemes + simultaneous left->right Demand scan (N=1)
        # Beat B: Highlight schemes 1 -> 2 -> 3 one by one, scanning Supply live!
        # ---------------------------------------------------------------------
        banner = RoundedRectangle(
            corner_radius=0.14, width=12.6, height=0.64,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.0
        ).move_to([0.0, 2.54, 0])
        banner_txt = zh("统一目标 N = 1 bit —— 用供给 vs 需求积分一眼看穿“浪费”！", size=19, color=GOLD).move_to(banner)
        self.play(FadeIn(banner, shift=DOWN * 0.15), FadeIn(banner_txt), run_time=0.7)

        xs = [-4.25, 0.0, 4.25]
        card_w, card_h = 3.98, 4.46
        card_y = -0.18
        r_tri = 0.72
        axis_y0 = -1.56
        y_unit = 0.44

        card_info = []
        for cx, sp in zip(xs, SCENE04_SCHEME_SPECS):
            col = sp["color"]
            N_val = sp["N"]
            ecap = sp["edge_cap"]
            card = RoundedRectangle(
                corner_radius=0.18, width=card_w, height=card_h,
                fill_color=CARD_FILL, fill_opacity=0.94, stroke_color=col, stroke_width=2.2
            ).move_to([cx, card_y, 0])
            c_title = zh(sp["title"], size=18, color=col).move_to([cx, 1.76, 0])
            c_cost = zh(sp["cost"], size=15, color=WHITE_TXT, weight=BOLD).move_to([cx, 1.42, 0])

            tc = np.array([cx + 0.14, 0.56, 0])
            A, B, C = make_tilted_tri_pts(tc, r_tri)
            xmin = min(A[0], B[0], C[0])
            xmax = max(A[0], B[0], C[0])
            tri_guide = Polygon(A, B, C, color=SLATE, stroke_width=1.4, stroke_opacity=0.35)

            if sp["mode"] == "chain":
                segs = [(A, B), (A, C)]
            elif sp["mode"] == "fermat":
                segs = [(tc, A), (tc, B), (tc, C)]
            else:
                segs = [(A, B), (B, C), (C, A)]

            wires_g = VGroup(*[Line(p0, p1, color=col, stroke_width=4.8).set_z_index(5) for p0, p1 in segs])
            if sp["mode"] == "frame":
                for p0, p1 in segs:
                    mid = 0.5 * (p0 + p1)
                    out_v = mid - tc
                    out_u = out_v / np.linalg.norm(out_v)
                    wires_g.add(
                        Text("0.5", font="Consolas", font_size=14, color=GREEN, weight=BOLD)
                        .move_to(mid + out_u * 0.22).set_z_index(9)
                    )
            verts_g = VGroup()
            if sp["mode"] == "fermat":
                verts_g.add(Dot(tc, radius=0.075, color=VIOLET).set_z_index(8))
            for pt, name, off in [(A, "A", LEFT * 0.22), (B, "B", UR * 0.18), (C, "C", DR * 0.18)]:
                verts_g.add(
                    Dot(pt, radius=0.065, color=WHITE_TXT).set_z_index(8),
                    MathTex(name, color=WHITE_TXT, font_size=19).move_to(pt + off).set_z_index(9),
                )

            proj_g = VGroup(
                DashedLine(A, [xmin, axis_y0, 0], color=GOLD, stroke_width=1.2, stroke_opacity=0.45),
                DashedLine(B, [xmax, axis_y0, 0], color=GOLD, stroke_width=1.2, stroke_opacity=0.45),
            )

            ax_x0 = cx - 1.42
            ax_x1 = cx + 1.38
            x_axis = Arrow([ax_x0, axis_y0, 0], [ax_x1, axis_y0, 0], buff=0, color=SLATE, stroke_width=1.8, tip_length=0.13)
            y_axis = Arrow([ax_x0, axis_y0, 0], [ax_x0, axis_y0 + 1.12, 0], buff=0, color=SLATE, stroke_width=1.8, tip_length=0.13)
            x_lbl = MathTex("x", color=CORAL, font_size=18).next_to(x_axis.get_end(), DOWN, buff=0.05)

            dem_h = N_val * y_unit
            dem_rect = Rectangle(
                width=xmax - xmin, height=dem_h,
                fill_color=GOLD, fill_opacity=0.14, stroke_color=GOLD, stroke_width=2.6
            ).move_to([(xmin + xmax) * 0.5, axis_y0 + dem_h * 0.5, 0]).set_z_index(9)
            n_tick = MathTex(r"N=1", color=GOLD, font_size=17).move_to([ax_x0 - 0.30, axis_y0 + dem_h, 0])
            n_guide = DashedLine(
                [ax_x0, axis_y0 + dem_h, 0], [xmax + 0.12, axis_y0 + dem_h, 0],
                color=GOLD, stroke_width=1.4, stroke_opacity=0.65
            ).set_z_index(10)

            base_grp = VGroup(card, c_title, c_cost, tri_guide, wires_g, verts_g, proj_g, x_axis, y_axis, x_lbl)
            dem_static = VGroup(dem_rect, n_tick, n_guide)

            if sp["mode"] == "chain":
                call_x = 0.5 * (A[0] + C[0])
                call_txt = zh(sp["callout"], size=13, color=CORAL).move_to([call_x, axis_y0 + 2.0 * y_unit + 0.17, 0]).set_z_index(12)
            elif sp["mode"] == "fermat":
                call_x = 0.5 * (tc[0] + C[0])
                call_txt = zh(sp["callout"], size=13, color=CORAL).move_to([call_x, axis_y0 + 2.0 * y_unit + 0.17, 0]).set_z_index(12)
            else:
                call_x = 0.5 * (xmin + xmax)
                call_txt = zh(sp["callout"], size=13, color=GREEN).move_to([call_x, axis_y0 + 1.0 * y_unit + 0.22, 0]).set_z_index(12)

            badge_bg = RoundedRectangle(
                corner_radius=0.10, width=3.62, height=0.46,
                fill_color=sp["fill"], fill_opacity=0.96, stroke_color=col, stroke_width=1.6
            ).move_to([cx, -1.94, 0])
            badge_txt = zh(sp["badge"], size=14, color=col).move_to(badge_bg)
            sub_txt = zh(sp["sub"], size=12, color=SLATE, weight=NORMAL).move_to([cx, -2.28, 0])
            badge_grp = VGroup(badge_bg, badge_txt, sub_txt)

            xs_grid = np.linspace(ax_x0 + 0.08, ax_x1 - 0.15, 140)
            fs_grp = build_scheme_supply_layers(segs, ecap, N_val, ax_x1, axis_y0, y_unit, sp["base_col"], sp["waste_col"], xs_grid)
            if sp["mode"] == "frame":
                fs_grp.add(DashedLine(
                    [xmin, axis_y0 + 0.5 * y_unit, 0], [xmax, axis_y0 + 0.5 * y_unit, 0],
                    color=GREEN, stroke_width=1.5, stroke_opacity=0.75
                ).set_z_index(8))

            card_info.append({
                "sp": sp, "card": card, "base": base_grp, "dem_static": dem_static,
                "callout": call_txt, "badge": badge_grp, "frozen_sup": fs_grp,
                "segs": segs, "xmin": xmin, "xmax": xmax, "xs_grid": xs_grid,
                "dem_h": dem_h, "N_val": N_val, "ecap": ecap, "tri_pts": (A, B, C),
            })

        # Beat A1: Reveal all 3 scheme cards first
        self.play(
            LaggedStart(*[FadeIn(ci["base"], shift=UP * 0.16) for ci in card_info], lag_ratio=0.22),
            run_time=1.35,
        )
        self.wait(0.35)

        # Beat A2: Simultaneous left-to-right Demand Integral scan across all 3 cards (N = 1)
        dem_scan_tr = ValueTracker(0.0)
        dem_dyn_list = []
        for ci in card_info:
            x0_s = ci["xmin"] - 0.22
            x1_s = ci["xmax"] + 0.22

            def make_dem_scan(ci_loc=ci, xs0=x0_s, xs1=x1_s):
                s = dem_scan_tr.get_value()
                x_cur = xs0 + s * (xs1 - xs0)
                l_main = Line([x_cur, 1.22, 0], [x_cur, axis_y0, 0], color=GOLD, stroke_width=2.3).set_z_index(11)
                g = VGroup(l_main)
                if x_cur > ci_loc["xmin"] + 0.015:
                    xr = min(x_cur, ci_loc["xmax"])
                    rect = Rectangle(
                        width=xr - ci_loc["xmin"], height=ci_loc["dem_h"],
                        fill_color=GOLD, fill_opacity=0.18, stroke_color=GOLD, stroke_width=2.4
                    ).move_to([(ci_loc["xmin"] + xr) * 0.5, axis_y0 + ci_loc["dem_h"] * 0.5, 0]).set_z_index(9)
                    g.add(rect)
                return g

            dem_dyn_list.append(always_redraw(make_dem_scan))

        for dd in dem_dyn_list:
            self.add(dd)
        self.play(dem_scan_tr.animate.set_value(1.0), run_time=2.0, rate_func=linear)
        for dd, ci in zip(dem_dyn_list, card_info):
            self.remove(dd)
            self.add(ci["dem_static"])
        self.wait(0.55)

        # Beat B: Highlight each scheme 1 -> 2 -> 3 one by one and run its Supply Integral scan!
        revealed_per_card = [VGroup(ci["base"], ci["dem_static"]) for ci in card_info]

        for idx, ci in enumerate(card_info):
            sp = ci["sp"]
            # Dim other two cards, highlight current card
            dim_anims = []
            for j in range(3):
                if j == idx:
                    dim_anims.append(revealed_per_card[j].animate.set_opacity(1.0))
                else:
                    dim_anims.append(revealed_per_card[j].animate.set_opacity(0.28))
            self.play(*dim_anims, run_time=0.45)
            self.play(Indicate(ci["card"], color=sp["color"], scale_factor=1.025), run_time=0.45)

            # Live vertical laser scan for THIS scheme's supply integral
            sup_tr = ValueTracker(0.0)
            xs0 = ci["xmin"] - 0.24
            xs1 = ci["xmax"] + 0.24

            def make_sup_scan(ci_loc=ci, tr=sup_tr, s0=xs0, s1=xs1):
                s = tr.get_value()
                x_cur = s0 + s * (s1 - s0)
                sp_loc = ci_loc["sp"]
                layers = build_scheme_supply_layers(
                    ci_loc["segs"], ci_loc["ecap"], ci_loc["N_val"],
                    x_cur, axis_y0, y_unit, sp_loc["base_col"], sp_loc["waste_col"], ci_loc["xs_grid"]
                )
                l_main = Line([x_cur, 1.24, 0], [x_cur, axis_y0, 0], color=CORAL, stroke_width=2.5).set_z_index(11)
                g = VGroup(layers, l_main)
                for p0, p1 in ci_loc["segs"]:
                    if (p0[0] - x_cur) * (p1[0] - x_cur) <= 0 and abs(p1[0] - p0[0]) > 1e-6:
                        t = (x_cur - p0[0]) / (p1[0] - p0[0])
                        if 0.0 <= t <= 1.0:
                            ipt = p0 + t * (p1 - p0)
                            g.add(Dot(ipt, radius=0.07, color=GOLD).set_z_index(12))
                return g

            sup_dyn = always_redraw(make_sup_scan)
            self.add(sup_dyn)
            self.play(sup_tr.animate.set_value(1.0), run_time=2.1, rate_func=linear)
            self.remove(sup_dyn)
            self.add(ci["frozen_sup"])
            revealed_per_card[idx].add(ci["frozen_sup"])

            self.play(
                FadeIn(ci["callout"], scale=1.15),
                FadeIn(ci["badge"], shift=UP * 0.10),
                run_time=0.65,
            )
            revealed_per_card[idx].add(ci["callout"], ci["badge"])
            self.wait(0.65)

        # Restore all 3 cards to full brightness for final side-by-side comparison!
        self.play(*[grp.animate.set_opacity(1.0) for grp in revealed_per_card], run_time=0.55)
        self.play(Indicate(card_info[2]["card"], color=GREEN, scale_factor=1.03), run_time=0.85)

        # Bottom cliffhanger bar leading to Scene 05
        hook_box = RoundedRectangle(
            corner_radius=0.12, width=12.6, height=0.56,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([0.0, -2.88, 0])
        hook_txt = zh("悬念：经典单线传不了“0.5 比特”——那怎么打包放大，真从外框里榨出 1.5？", size=17, color=CYAN).move_to(hook_box)
        self.play(FadeIn(hook_box, shift=UP * 0.12), FadeIn(hook_txt), run_time=0.8)
        self.wait(1.6)
