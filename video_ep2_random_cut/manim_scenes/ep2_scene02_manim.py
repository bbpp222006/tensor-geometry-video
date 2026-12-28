from math import cos, pi, sin
from manim import *

# Palette matching EP01/EP02 3B1B dark-grid aesthetic
BG_HEX = "#0B0F1A"
CYAN = "#38BDF8"
GOLD = "#FBBF24"
AMBER = "#F59E0B"
GREEN = "#34D399"
VIOLET = "#A78BFA"
CORAL = "#F87171"
WHITE_TXT = "#F3F8FF"
SLATE = "#94A3B8"
CARD_FILL = "#0F1B2D"
CARD_STROKE = "#2B4361"


def zh(s, size=24, color=WHITE_TXT, weight=BOLD):
    return Text(s, font="Microsoft YaHei", font_size=size, color=color, weight=weight)


def colorize_step1_tex(mobj):
    """Consistent variable colors for Step 1: w / w_bar -> CYAN, theta -> VIOLET, L -> GOLD."""
    for sub in mobj:
        t = sub.tex_string.strip()
        if t in (r"w", r"\overline{w}"):
            sub.set_color(CYAN)
        elif t == r"\theta":
            sub.set_color(VIOLET)
        elif t == r"L":
            sub.set_color(GOLD)
        else:
            sub.set_color(WHITE_TXT)
    return mobj


class CauchyScene02(Scene):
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
        header_title = zh("平行光影子：柯西周长公式（ManimCE 实测样片）", size=24, color=WHITE_TXT).next_to(
            header_dot, RIGHT, buff=0.18
        )
        header_idx = Text("02 / 08", font="Consolas", font_size=20, color=SLATE).move_to([6.2, 3.55, 0])
        header_line = Line([-6.5, 3.22, 0], [6.5, 3.22, 0], color="#1E2D45", stroke_width=2)
        header = VGroup(header_dot, header_title, header_idx, header_line)
        self.add(header)

        # =====================================================================
        # STAGE 1: GLOBAL 2-STEP OVERVIEW
        # =====================================================================
        left_card = RoundedRectangle(
            corner_radius=0.22, width=5.9, height=5.4,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=CYAN, stroke_width=2.2
        ).move_to([-3.25, -0.05, 0])
        right_card = RoundedRectangle(
            corner_radius=0.22, width=5.9, height=5.4,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2.2
        ).move_to([3.25, -0.05, 0])

        l_title = zh("步骤 1：单根长为 L 的直木棍", size=22, color=CYAN).move_to([-3.25, 2.25, 0])
        r_title = zh("步骤 2：等边三角形（迎光 + 背光）", size=22, color=GOLD).move_to([3.25, 2.25, 0])

        # Mini stick preview inside left_card
        l_rays = VGroup(*[
            Arrow([x, 1.8, 0], [x, -0.85, 0], buff=0, stroke_width=1.4, max_tip_length_to_length_ratio=0.08,
                  color=CYAN, stroke_opacity=0.35, fill_opacity=0.35)
            for x in [-4.8, -4.18, -3.56, -2.94, -2.32, -1.7]
        ])
        st_p0, st_p1 = np.array([-4.45, 0.95, 0]), np.array([-2.05, -0.15, 0])
        ov_stick = Line(st_p0, st_p1, color=GOLD, stroke_width=6)
        ov_L = MathTex("L", color=GOLD, font_size=34).next_to(ov_stick.get_center(), UR, buff=0.15)
        ov_base = Line([-5.3, -1.0, 0], [-1.2, -1.0, 0], color="#3B5370", stroke_width=2)
        ov_proj = VGroup(
            DashedLine(st_p0, [st_p0[0], -1.0, 0], color=GOLD, stroke_opacity=0.55, stroke_width=1.8),
            DashedLine(st_p1, [st_p1[0], -1.0, 0], color=GOLD, stroke_opacity=0.55, stroke_width=1.8),
        )
        ov_shad = Line([st_p0[0], -1.0, 0], [st_p1[0], -1.0, 0], color=CYAN, stroke_width=8)
        ov_res1_box = RoundedRectangle(
            corner_radius=0.14, width=4.8, height=0.82,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=2
        ).move_to([-3.25, -2.02, 0])
        ov_res1 = VGroup(
            MathTex(r"\overline{w}", color=CYAN, font_size=36),
            MathTex(r"=", color=WHITE_TXT, font_size=36),
            VGroup(
                VGroup(
                    MathTex(r"2", color=WHITE_TXT, font_size=32),
                    MathTex(r"L", color=GOLD, font_size=32),
                ).arrange(RIGHT, buff=0.04),
                Line(LEFT * 0.36, RIGHT * 0.36, color=WHITE_TXT, stroke_width=2),
                MathTex(r"\pi", color=WHITE_TXT, font_size=32),
            ).arrange(DOWN, buff=0.06),
        ).arrange(RIGHT, buff=0.14).move_to(ov_res1_box)

        # Mini triangle preview inside right_card (top vertex UP so sunlit faces are on top!)
        r_rays = VGroup(*[
            Arrow([x, 1.8, 0], [x, -0.78, 0], buff=0, stroke_width=1.4, max_tip_length_to_length_ratio=0.08,
                  color=GOLD, stroke_opacity=0.30, fill_opacity=0.30)
            for x in [1.7, 2.32, 2.94, 3.56, 4.18, 4.8]
        ])
        rc = np.array([3.25, 0.38, 0])
        rr = 1.18
        rot_ov = 0.14
        tpts = [rc + np.array([rr * cos(pi / 2 + rot_ov + k * 2 * pi / 3),
                               rr * sin(pi / 2 + rot_ov + k * 2 * pi / 3), 0]) for k in range(3)]
        ov_tri_sun = VGroup(
            Line(tpts[0], tpts[1], color=GOLD, stroke_width=6),
            Line(tpts[0], tpts[2], color=AMBER, stroke_width=6),
        )
        ov_tri_shd = Line(tpts[1], tpts[2], color=CYAN, stroke_width=6)
        ov_tri_dots = VGroup(*[Dot(p, radius=0.07, color=WHITE_TXT) for p in tpts])
        x_min, x_max = min(p[0] for p in tpts), max(p[0] for p in tpts)
        ov_bar1 = Line([x_min, -0.92, 0], [x_max, -0.92, 0], color=GOLD, stroke_width=7)
        ov_bar2 = Line([x_min, -1.22, 0], [x_max, -1.22, 0], color=CYAN, stroke_width=7)
        ov_res2_box = RoundedRectangle(
            corner_radius=0.14, width=4.8, height=0.82,
            fill_color="#211B10", fill_opacity=0.95, stroke_color=GOLD, stroke_width=2
        ).move_to([3.25, -2.02, 0])
        ov_res2 = MathTex(
            r"\overline{w}_{\triangle}", r"=", r"\frac{P}{\pi}", r"=", r"\frac{3}{\pi}",
            font_size=34
        )
        ov_res2[0].set_color(GREEN)
        ov_res2[1].set_color(WHITE_TXT)
        ov_res2[2].set_color(GOLD)
        ov_res2[3].set_color(WHITE_TXT)
        ov_res2[4].set_color(GOLD)
        ov_res2.move_to(ov_res2_box)

        left_inner = VGroup(l_title, l_rays, ov_proj, ov_base, ov_shad, ov_stick, ov_L, ov_res1_box, ov_res1)
        right_inner = VGroup(r_title, r_rays, ov_tri_sun, ov_tri_shd, ov_tri_dots, ov_bar1, ov_bar2, ov_res2_box, ov_res2)
        step2_overview = VGroup(right_card, right_inner)

        self.play(
            FadeIn(left_card, shift=UP * 0.2), FadeIn(left_inner, shift=UP * 0.2),
            FadeIn(step2_overview, shift=UP * 0.2),
            run_time=1.0
        )
        self.play(
            Indicate(ov_res1_box, color=CYAN, scale_factor=1.04),
            Indicate(ov_res2_box, color=GOLD, scale_factor=1.04),
            run_time=0.9
        )
        self.wait(0.7)

        # =====================================================================
        # TRANSITION 1 -> 2: DYNAMIC BOX STRETCHING (Push right box out!)
        # =====================================================================
        s1_panel_box = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=CYAN, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        s1_divider = Line([-0.25, 2.55, 0], [-0.25, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)

        self.play(
            FadeOut(left_inner, run_time=0.35),
            Transform(left_card, s1_panel_box, run_time=0.95, rate_func=smooth),
            step2_overview.animate.shift(RIGHT * 9.8),
            run_time=0.95,
            rate_func=smooth,
        )

        # =====================================================================
        # STAGE 2: EXPANDED STEP 1 (Left Dynamic Stick + Right Derivation)
        # =====================================================================
        s1_l_head = zh("步骤 1：单根直木棍投影", size=22, color=CYAN).move_to([-3.35, 2.35, 0])
        s1_r_head = zh("逐步微积分推导（颜色对应左图变量）", size=21, color=WHITE_TXT).move_to([3.15, 2.35, 0])

        # Dynamic stick controlled by ValueTracker theta
        theta_tr = ValueTracker(0.58)
        sc = np.array([-3.35, 0.35, 0])
        half_l = 1.65
        screen_y = -1.65

        s1_rays = VGroup(*[
            Arrow([x, 1.95, 0], [x, screen_y + 0.12, 0], buff=0, stroke_width=1.4,
                  max_tip_length_to_length_ratio=0.06, color=CYAN, stroke_opacity=0.30, fill_opacity=0.30)
            for x in np.linspace(-5.4, -1.3, 8)
        ])
        ref_horiz = DashedLine(sc + LEFT * 1.95, sc + RIGHT * 1.95, color="#425B7A", stroke_width=1.8)
        screen_axis = Line([-5.75, screen_y, 0], [-0.95, screen_y, 0], color="#3B5370", stroke_width=2)

        def get_p0():
            th = theta_tr.get_value()
            return sc + np.array([-half_l * cos(th), half_l * sin(th), 0])

        def get_p1():
            th = theta_tr.get_value()
            return sc + np.array([half_l * cos(th), -half_l * sin(th), 0])

        stick = always_redraw(lambda: Line(get_p0(), get_p1(), color=GOLD, stroke_width=7))
        end_dots = always_redraw(lambda: VGroup(
            Dot(get_p0(), radius=0.075, color=WHITE_TXT),
            Dot(get_p1(), radius=0.075, color=WHITE_TXT),
        ))
        lbl_L = always_redraw(lambda: MathTex("L", color=GOLD, font_size=38).move_to(
            sc + np.array([sin(theta_tr.get_value()) * 0.42, cos(theta_tr.get_value()) * 0.42, 0])
        ))
        angle_arc = always_redraw(lambda: Arc(
            radius=0.68, start_angle=-theta_tr.get_value(), angle=theta_tr.get_value(),
            arc_center=sc, color=VIOLET, stroke_width=4
        ) if 0.05 < theta_tr.get_value() < pi - 0.05 else VGroup())
        lbl_th = always_redraw(lambda: MathTex(r"\theta", color=VIOLET, font_size=34).move_to(
            sc + np.array([0.98 * cos(-theta_tr.get_value() / 2), 0.98 * sin(-theta_tr.get_value() / 2), 0])
        ) if 0.12 < theta_tr.get_value() < pi - 0.12 else VGroup())

        proj_lines = always_redraw(lambda: VGroup(
            DashedLine(get_p0(), [get_p0()[0], screen_y, 0], color=GOLD, stroke_opacity=0.6, stroke_width=2),
            DashedLine(get_p1(), [get_p1()[0], screen_y, 0], color=GOLD, stroke_opacity=0.6, stroke_width=2),
        ))
        shadow_bar = always_redraw(lambda: Line(
            [min(get_p0()[0], get_p1()[0]), screen_y, 0],
            [max(get_p0()[0], get_p1()[0]), screen_y, 0],
            color=CYAN, stroke_width=10
        ))

        def make_lbl_w():
            m = MathTex(r"w", r"(", r"\theta", r")", font_size=34)
            m[0].set_color(CYAN)
            m[1].set_color(WHITE_TXT)
            m[2].set_color(VIOLET)
            m[3].set_color(WHITE_TXT)
            return m.move_to([sc[0], screen_y - 0.42, 0])

        lbl_w = always_redraw(make_lbl_w)

        def make_readout():
            deg = int(round(theta_tr.get_value() * 180 / pi))
            val = abs(cos(theta_tr.get_value()))
            t_part = MathTex(r"\theta", rf" = {deg}^\circ", font_size=28)
            t_part[0].set_color(VIOLET)
            t_part[1].set_color(WHITE_TXT)

            arrow_part = MathTex(r"\;\Rightarrow\;", color=SLATE, font_size=28)

            w_part = MathTex(r"w", r"(", r"\theta", r")", rf" = {val:.2f}\,", r"L", font_size=28)
            w_part[0].set_color(CYAN)
            w_part[1].set_color(WHITE_TXT)
            w_part[2].set_color(VIOLET)
            w_part[3].set_color(WHITE_TXT)
            w_part[4].set_color(WHITE_TXT)
            w_part[5].set_color(GOLD)

            return VGroup(t_part, arrow_part, w_part).arrange(RIGHT, buff=0.14).move_to([-3.35, -2.62, 0])

        readout = always_redraw(make_readout)

        s1_left_content = VGroup(
            s1_l_head, s1_rays, ref_horiz, screen_axis,
            proj_lines, shadow_bar, stick, end_dots, angle_arc, lbl_L, lbl_th, lbl_w, readout
        )
        self.play(
            Create(s1_divider),
            FadeIn(s1_left_content),
            FadeIn(s1_r_head),
            run_time=0.75
        )
        self.wait(0.25)

        # Right side equations (100% consistent variable color mapping: w->CYAN, theta->VIOLET, L->GOLD)
        eq1_tag = zh("① 几何投影：", size=18, color=SLATE).move_to([0.95, 1.55, 0])
        eq1 = MathTex(
            r"w", r"(", r"\theta", r")", r"=", r"L", r"\,|\cos", r"\theta", r"|",
            font_size=38
        )
        colorize_step1_tex(eq1)
        eq1.next_to(eq1_tag, RIGHT, buff=0.18)

        self.play(FadeIn(eq1_tag), Write(eq1), run_time=1.0)
        # Gentle oscillation so viewer watches theta & w(theta) respond live
        self.play(theta_tr.animate.set_value(1.12), run_time=1.0, rate_func=smooth)
        self.play(theta_tr.animate.set_value(0.28), run_time=1.0, rate_func=smooth)
        self.wait(0.35)

        # Step 2: Integral 0 to pi while stick sweeps 0 -> pi with clear pauses!
        eq2_tag = zh("② 转半圈求平均：", size=18, color=SLATE).move_to([1.15, 0.50, 0])
        eq2 = MathTex(
            r"\overline{w}", r"=", r"\frac{1}{\pi}", r"\int_0^{\pi}",
            r"L", r"\,|\cos", r"\theta", r"|\,d", r"\theta",
            font_size=35
        )
        colorize_step1_tex(eq2)
        eq2.move_to([3.15, -0.10, 0])

        self.play(FadeIn(eq2_tag), Write(eq2), run_time=1.05)

        # Dynamic integral axes directly beneath eq2 (x: angle theta, y: projected area)
        int_tr = ValueTracker(0.0)
        int_axes = Axes(
            x_range=[0, pi + 0.22, pi / 2],
            y_range=[0, 1.25, 1.0],
            x_length=4.50,
            y_length=1.42,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.0,
                "include_tip": True,
                "tip_length": 0.16,
                "include_ticks": False,
            },
        ).move_to([3.05, -1.78, 0])

        x_tick_0 = MathTex("0", font_size=21, color=SLATE).next_to(int_axes.c2p(0, 0), DOWN, buff=0.10)
        x_tick_half = MathTex(r"\frac{\pi}{2}", font_size=21, color=SLATE).next_to(int_axes.c2p(pi / 2, 0), DOWN, buff=0.08)
        x_tick_pi = MathTex(r"\pi", font_size=21, color=SLATE).next_to(int_axes.c2p(pi, 0), DOWN, buff=0.10)
        y_tick_L = MathTex("L", font_size=23, color=GOLD).next_to(int_axes.c2p(0, 1.0), LEFT, buff=0.12)
        y_guide = DashedLine(
            int_axes.c2p(0, 1.0), int_axes.c2p(pi, 1.0),
            color=GOLD, stroke_width=1.2, stroke_opacity=0.30
        )
        mid_guide = DashedLine(
            int_axes.c2p(pi / 2, 0), int_axes.c2p(pi / 2, 1.05),
            color=SLATE, stroke_width=1.2, stroke_opacity=0.35
        )
        x_axis_lbl = VGroup(
            zh("角度", size=14, color=SLATE),
            MathTex(r"\theta", font_size=22, color=VIOLET),
        ).arrange(RIGHT, buff=0.06).next_to(int_axes.x_axis.get_end(), DOWN, buff=0.10)
        y_axis_lbl = zh("投影面积", size=15, color=CYAN).next_to(
            int_axes.y_axis.get_end(), RIGHT, buff=0.12
        )

        def calc_integral_val(t):
            if t <= pi / 2:
                return sin(t)
            return 2.0 - sin(t)

        int_val_num = DecimalNumber(0.0, num_decimal_places=2, font_size=24, color=CYAN)
        int_val_num.add_updater(lambda m: m.set_value(calc_integral_val(int_tr.get_value())))
        int_val_readout = VGroup(
            zh("累积积分 =", size=15, color=SLATE),
            int_val_num,
            MathTex("L", font_size=24, color=GOLD),
        ).arrange(RIGHT, buff=0.08).move_to([4.55, -0.88, 0])

        def make_int_dynamic():
            t = int_tr.get_value()
            dot = Dot(int_axes.c2p(t, abs(cos(t))), radius=0.065, color=GOLD).set_z_index(8)
            drop = DashedLine(
                int_axes.c2p(t, 0), int_axes.c2p(t, abs(cos(t))),
                color=GOLD, stroke_width=1.6, stroke_opacity=0.65
            )
            if t <= 0.02:
                return VGroup(drop, dot)
            curve = int_axes.plot(
                lambda x: abs(cos(x)), x_range=[0, t, 0.035],
                color=CYAN, stroke_width=3.2
            )
            area = int_axes.get_area(curve, x_range=[0, t], color=CYAN, opacity=0.30)
            return VGroup(area, curve, drop, dot)

        int_dynamic = always_redraw(make_int_dynamic)
        int_plot_group = VGroup(
            int_axes, y_guide, mid_guide,
            x_tick_0, x_tick_half, x_tick_pi, y_tick_L,
            x_axis_lbl, y_axis_lbl, int_val_readout, int_dynamic
        )

        # Reset angle to 0 deg while revealing the integral axes, then PAUSE clearly
        self.play(
            theta_tr.animate.set_value(0.0),
            FadeIn(int_plot_group),
            run_time=0.65,
            rate_func=smooth,
        )
        self.wait(0.65)
        # Sweep smoothly from 0 deg to 180 deg, filling integral area from 0 -> pi!
        self.play(
            theta_tr.animate.set_value(pi),
            int_tr.animate.set_value(pi),
            run_time=2.6,
            rate_func=linear,
        )
        # PAUSE after sweep completes so viewer registers 180 deg & total integral = 2.00 L
        self.wait(0.85)
        # Return stick gently and fade out the integral plot to make room for eq3 & eq4
        self.play(
            theta_tr.animate.set_value(pi / 5.4),
            FadeOut(int_plot_group),
            run_time=0.75,
            rate_func=smooth,
        )
        self.wait(0.25)

        # Step 3: Symmetry fold 0 -> pi/2 (consistent colors: w_bar CYAN, L GOLD, theta VIOLET)
        eq3 = MathTex(
            r"\overline{w}", r"=", r"\frac{2}{\pi}", r"L", r"\int_0^{\pi/2}", r"\cos", r"\theta", r"\,d", r"\theta",
            font_size=35
        )
        colorize_step1_tex(eq3)
        eq3.move_to([3.15, -1.18, 0])
        self.play(TransformMatchingTex(eq2.copy(), eq3), run_time=1.15)
        self.wait(0.45)

        # Step 4: Evaluate [sin theta]_0^{pi/2} = 1 -> 2L / pi
        eq4_box = RoundedRectangle(
            corner_radius=0.16, width=5.6, height=0.96,
            fill_color="#211B10", fill_opacity=0.95, stroke_color=GOLD, stroke_width=2.6
        ).move_to([3.15, -2.32, 0])
        eq4 = MathTex(
            r"\overline{w}", r"=", r"\frac{2}{\pi}", r"L",
            r"\big[\sin", r"\theta", r"\big]_0^{\pi/2}", r"=",
            r"\frac{2L}{\pi}",
            font_size=34
        )
        colorize_step1_tex(eq4)
        eq4[-1].set_color(GOLD)  # Highlight final result in GOLD
        eq4.move_to(eq4_box)

        self.play(FadeIn(eq4_box), Write(eq4), run_time=1.1)
        self.play(Indicate(eq4[-1], color=GOLD, scale_factor=1.14), run_time=0.8)
        self.wait(0.9)

        # =====================================================================
        # TRANSITION 2 -> 3: CONTRACT STEP 1, BRING STEP 2 IN, THEN STRETCH STEP 2
        # =====================================================================
        stage2_interior = VGroup(
            s1_divider, s1_left_content, s1_r_head,
            eq1_tag, eq1, eq2_tag, eq2, eq3, eq4_box, eq4
        )
        self.play(FadeOut(stage2_interior), run_time=0.5)

        left_card_back = RoundedRectangle(
            corner_radius=0.22, width=5.9, height=5.4,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=CYAN, stroke_width=2.2
        ).move_to([-3.25, -0.05, 0])

        # Beat A: Step 1 box shrinks back to left while Step 2 card slides back in
        self.play(
            Transform(left_card, left_card_back),
            step2_overview.animate.shift(LEFT * 9.8),
            run_time=0.75,
            rate_func=smooth,
        )
        self.wait(0.2)

        # Beat B: Step 2 box stretches leftward to full width, pushing Step 1 box out to the left!
        s2_panel_box = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=GOLD, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        s2_divider = Line([-0.25, 2.55, 0], [-0.25, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)

        self.play(
            FadeOut(right_inner, run_time=0.35),
            Transform(right_card, s2_panel_box, run_time=0.95, rate_func=smooth),
            left_card.animate.shift(LEFT * 9.8),
            run_time=0.95,
            rate_func=smooth,
        )
        self.remove(left_card)

        # =====================================================================
        # STAGE 3: EXPANDED STEP 2 (Dynamic Triangle + Slow Highlighted Proof)
        # =====================================================================
        s2_l_head = zh("步骤 2：迎光面 + 背光面双遍铺满", size=20, color=GOLD).move_to([-3.35, 2.35, 0])
        s2_r_head = zh("柯西周长公式：一步步代入约分", size=21, color=WHITE_TXT).move_to([3.15, 2.35, 0])

        # Dynamic trackers for small-range rotation & synchronized left-side variable pulse!
        rot_tr = ValueTracker(0.14)
        sc_w1 = ValueTracker(1.0)
        sc_w2 = ValueTracker(1.0)
        sc_w3 = ValueTracker(1.0)
        sc_wtri = ValueTracker(1.0)
        sc_L = ValueTracker(1.0)

        tc = np.array([-3.45, 0.76, 0])
        tr = 1.22
        bar1_y = -1.20
        bar2_y = -1.90

        def get_tpts():
            r = rot_tr.get_value()
            # k=0: TOP vertex (+pi/2 + r), k=1: BOTTOM-LEFT, k=2: BOTTOM-RIGHT
            return [
                tc + np.array([
                    tr * cos(pi / 2 + r + k * 2 * pi / 3),
                    tr * sin(pi / 2 + r + k * 2 * pi / 3),
                    0,
                ])
                for k in range(3)
            ]

        # End rays cleanly above the projection labels so arrows never overlap w_1/w_2
        s2_rays = VGroup(*[
            Arrow([x, 2.02, 0], [x, -0.46, 0], buff=0, stroke_width=1.35,
                  max_tip_length_to_length_ratio=0.055, color=GOLD, stroke_opacity=0.25, fill_opacity=0.25)
            for x in np.linspace(-5.45, -1.45, 8)
        ]).set_z_index(1)

        # Triangle edges (always_redraw so they rotate smoothly)
        e1 = always_redraw(lambda: Line(get_tpts()[0], get_tpts()[1], color=GOLD, stroke_width=7))
        e2 = always_redraw(lambda: Line(get_tpts()[0], get_tpts()[2], color=AMBER, stroke_width=7))
        e3 = always_redraw(lambda: Line(get_tpts()[1], get_tpts()[2], color=CYAN, stroke_width=7))
        tdots = always_redraw(lambda: VGroup(*[Dot(p, radius=0.075, color=WHITE_TXT) for p in get_tpts()]))

        def make_edge_lbl(idx_a, idx_b, tex, col, out_dir_sign=1.0):
            pts = get_tpts()
            mid = 0.5 * (pts[idx_a] + pts[idx_b])
            out_vec = mid - tc
            norm = np.linalg.norm(out_vec)
            unit = out_vec / norm if norm > 1e-6 else UP
            lbl = MathTex(tex, color=col, font_size=31).scale(sc_L.get_value())
            return lbl.move_to(mid + unit * 0.34 * out_dir_sign)

        l1_lbl = always_redraw(lambda: make_edge_lbl(0, 1, "L_1", GOLD))
        l2_lbl = always_redraw(lambda: make_edge_lbl(0, 2, "L_2", AMBER))
        l3_lbl = always_redraw(lambda: make_edge_lbl(1, 2, "L_3", CYAN))

        sun_tag = zh("迎光面", size=17, color=GOLD).move_to([-5.35, 1.62, 0])
        shd_tag = zh("背光面", size=17, color=CYAN).move_to([-5.35, -0.45, 0])

        vproj = always_redraw(lambda: VGroup(*[
            DashedLine(p, [p[0], bar2_y, 0], color=SLATE, stroke_opacity=0.45, stroke_width=1.5)
            for p in get_tpts()
        ]))

        # Pass 1 bars: w_1(theta) and w_2(theta)
        bar1_a = always_redraw(lambda: Line(
            [get_tpts()[1][0], bar1_y, 0],
            [get_tpts()[0][0] - 0.025, bar1_y, 0],
            color=GOLD, stroke_width=8 * (1 + 0.35 * (sc_w1.get_value() - 1))
        ))
        bar1_b = always_redraw(lambda: Line(
            [get_tpts()[0][0] + 0.025, bar1_y, 0],
            [get_tpts()[2][0], bar1_y, 0],
            color=AMBER, stroke_width=8 * (1 + 0.35 * (sc_w2.get_value() - 1))
        ))

        def make_w_seg_lbl(x_a, x_b, y_pos, tex_w, col_w, sc_tracker):
            m = MathTex(tex_w, r"(", r"\theta", r")", font_size=25)
            m[0].set_color(col_w)
            m[1].set_color(WHITE_TXT)
            m[2].set_color(VIOLET)
            m[3].set_color(WHITE_TXT)
            m.scale(sc_tracker.get_value())
            m.move_to([(x_a + x_b) * 0.5, y_pos, 0])
            m.set_z_index(10)
            return m

        w1_lbl = always_redraw(lambda: make_w_seg_lbl(
            get_tpts()[1][0], get_tpts()[0][0], bar1_y + 0.30, "w_1", GOLD, sc_w1
        ))
        w2_lbl = always_redraw(lambda: make_w_seg_lbl(
            get_tpts()[0][0], get_tpts()[2][0], bar1_y + 0.30, "w_2", AMBER, sc_w2
        ))
        bar1_txt = always_redraw(lambda: zh("第1遍", size=16, color=GOLD).move_to(
            [get_tpts()[2][0] + 0.55, bar1_y, 0]
        ))

        # Pass 2 bar: w_3(theta)
        bar2 = always_redraw(lambda: Line(
            [get_tpts()[1][0], bar2_y, 0],
            [get_tpts()[2][0], bar2_y, 0],
            color=CYAN, stroke_width=8 * (1 + 0.35 * (sc_w3.get_value() - 1))
        ))
        w3_lbl = always_redraw(lambda: make_w_seg_lbl(
            get_tpts()[1][0], get_tpts()[2][0], bar2_y + 0.30, "w_3", CYAN, sc_w3
        ))
        bar2_txt = always_redraw(lambda: zh("第2遍", size=16, color=CYAN).move_to(
            [get_tpts()[2][0] + 0.55, bar2_y, 0]
        ))

        # Total shadow width brace: w_tri(theta)
        brace = always_redraw(lambda: Brace(
            Line([get_tpts()[1][0], bar2_y, 0], [get_tpts()[2][0], bar2_y, 0]),
            DOWN, color=GREEN, buff=0.12
        ))

        def make_wtri_lbl():
            m = MathTex(r"w_{\triangle}", r"(", r"\theta", r")", font_size=30)
            m[0].set_color(GREEN)
            m[1].set_color(WHITE_TXT)
            m[2].set_color(VIOLET)
            m[3].set_color(WHITE_TXT)
            m.scale(sc_wtri.get_value())
            cx = 0.5 * (get_tpts()[1][0] + get_tpts()[2][0])
            return m.move_to([cx, bar2_y - 0.68, 0])

        brace_lbl = always_redraw(make_wtri_lbl)

        # Reveal Stage 3 base diagram
        self.play(
            Create(s2_divider),
            FadeIn(s2_l_head), FadeIn(s2_r_head),
            FadeIn(s2_rays),
            FadeIn(e1), FadeIn(e2), FadeIn(e3), FadeIn(tdots),
            FadeIn(l1_lbl, l2_lbl, l3_lbl, vproj),
            run_time=1.0
        )
        self.wait(0.35)

        # ---------------------------------------------------------------------
        # Right Step 1: Sunlit faces cover w_tri once (slower + left pulse!)
        # ---------------------------------------------------------------------
        r1 = MathTex(
            r"w_1", r"(", r"\theta", r")", r"+", r"w_2", r"(", r"\theta", r")",
            r"=", r"w_{\triangle}", r"(", r"\theta", r")",
            font_size=31
        )
        r1[0].set_color(GOLD)
        r1[2].set_color(VIOLET)
        r1[5].set_color(AMBER)
        r1[7].set_color(VIOLET)
        r1[10].set_color(GREEN)
        r1[12].set_color(VIOLET)
        r1.move_to([3.15, 1.72, 0])

        self.play(
            FadeIn(sun_tag),
            FadeIn(bar1_a), FadeIn(bar1_b), FadeIn(w1_lbl), FadeIn(w2_lbl), FadeIn(bar1_txt),
            FadeIn(brace), FadeIn(brace_lbl),
            run_time=0.85
        )
        self.play(
            Write(r1, run_time=1.45),
            sc_w1.animate(rate_func=there_and_back, run_time=0.95).set_value(1.36),
            sc_w2.animate(rate_func=there_and_back, run_time=0.95).set_value(1.36),
        )
        self.play(
            sc_wtri.animate(rate_func=there_and_back, run_time=0.65).set_value(1.30),
        )
        self.wait(0.55)

        # ---------------------------------------------------------------------
        # Right Step 2: Shadowed face covers w_tri a second time (slower + pulse!)
        # ---------------------------------------------------------------------
        r2 = MathTex(
            r"w_3", r"(", r"\theta", r")", r"=", r"w_{\triangle}", r"(", r"\theta", r")",
            font_size=31
        )
        r2[0].set_color(CYAN)
        r2[2].set_color(VIOLET)
        r2[5].set_color(GREEN)
        r2[7].set_color(VIOLET)
        r2.move_to([3.15, 1.08, 0])

        self.play(
            FadeIn(shd_tag),
            FadeIn(bar2), FadeIn(w3_lbl), FadeIn(bar2_txt),
            run_time=0.8
        )
        self.play(
            Write(r2, run_time=1.35),
            sc_w3.animate(rate_func=there_and_back, run_time=0.95).set_value(1.36),
        )
        self.play(
            sc_wtri.animate(rate_func=there_and_back, run_time=0.65).set_value(1.30),
        )
        self.wait(0.45)

        # ---------------------------------------------------------------------
        # Small-range triangle rotation: prove both passes always match w_tri!
        # ---------------------------------------------------------------------
        self.play(rot_tr.animate.set_value(-0.20), run_time=1.15, rate_func=smooth)
        self.wait(0.35)
        self.play(rot_tr.animate.set_value(0.24), run_time=1.25, rate_func=smooth)
        self.wait(0.35)
        self.play(rot_tr.animate.set_value(0.14), run_time=0.85, rate_func=smooth)
        self.wait(0.45)

        # ---------------------------------------------------------------------
        # Right Step 3: Sum = 2 * w_tri (slower + highlight all 3 w's & w_tri)
        # ---------------------------------------------------------------------
        r3 = MathTex(
            r"w_1", r"+", r"w_2", r"+", r"w_3", r"=", r"2", r"\,w_{\triangle}", r"(", r"\theta", r")",
            font_size=31
        )
        r3[0].set_color(GOLD)
        r3[2].set_color(AMBER)
        r3[4].set_color(CYAN)
        r3[6].set_color(CORAL)
        r3[7].set_color(GREEN)
        r3[9].set_color(VIOLET)
        r3.move_to([3.15, 0.44, 0])

        self.play(
            Write(r3, run_time=1.4),
            sc_w1.animate(rate_func=there_and_back, run_time=0.9).set_value(1.32),
            sc_w2.animate(rate_func=there_and_back, run_time=0.9).set_value(1.32),
            sc_w3.animate(rate_func=there_and_back, run_time=0.9).set_value(1.32),
        )
        self.play(
            sc_wtri.animate(rate_func=there_and_back, run_time=0.65).set_value(1.30),
        )
        self.wait(0.55)

        # ---------------------------------------------------------------------
        # Recall Step 1 result: w_bar_i = 2 L_i / pi
        # ---------------------------------------------------------------------
        step1_ref_box = RoundedRectangle(
            corner_radius=0.12, width=5.6, height=0.62,
            fill_color="#10243C", fill_opacity=0.94, stroke_color=CYAN, stroke_width=1.5
        ).move_to([3.15, -0.24, 0])
        step1_ref_eq = MathTex(r"\overline{w}_i", r"=", r"\frac{2L_i}{\pi}", font_size=28)
        step1_ref_eq[0].set_color(CYAN)
        step1_ref_eq[1].set_color(WHITE_TXT)
        step1_ref_eq[2].set_color(GOLD)
        step1_ref_content = VGroup(
            zh("由步骤 1：", size=17, color=CYAN),
            step1_ref_eq,
            zh("（对各边取平均）", size=15, color=SLATE),
        ).arrange(RIGHT, buff=0.14).move_to(step1_ref_box)

        self.play(
            FadeIn(step1_ref_box),
            FadeIn(step1_ref_content[0]),
            Write(step1_ref_eq),
            FadeIn(step1_ref_content[2]),
            run_time=1.15
        )
        self.wait(0.6)

        # ---------------------------------------------------------------------
        # Right Step 4: Average & plug in Step 1 (highlight L_1, L_2, L_3!)
        # ---------------------------------------------------------------------
        r4 = MathTex(
            r"2", r"\,\overline{w}_{\triangle}", r"=",
            r"\frac{2(L_1+L_2+L_3)}{\pi}", r"=",
            r"\frac{2\,P}{\pi}",
            font_size=31
        )
        r4[0].set_color(CORAL)
        r4[1].set_color(GREEN)
        r4[3].set_color(WHITE_TXT)
        r4[5].set_color(GOLD)
        r4.move_to([3.15, -1.04, 0])

        p_def_eq = MathTex(r"P", r"=", r"L_1+L_2+L_3", font_size=24)
        p_def_eq[0].set_color(GOLD)
        p_def_eq[1].set_color(WHITE_TXT)
        p_def_eq[2].set_color(WHITE_TXT)
        p_note = VGroup(
            zh("其中", size=16, color=SLATE),
            p_def_eq,
            zh("为三角形周长", size=16, color=SLATE),
        ).arrange(RIGHT, buff=0.12).move_to([3.15, -1.62, 0])

        self.play(
            Write(r4, run_time=1.6),
            sc_L.animate(rate_func=there_and_back, run_time=1.15).set_value(1.38),
        )
        self.play(FadeIn(p_note, shift=UP * 0.08), run_time=0.8)
        self.wait(0.65)

        # Animated coral-red slashes cancelling the 2 on both sides!
        slash_l = Line(
            r4[0].get_corner(DL) + [-0.05, -0.05, 0],
            r4[0].get_corner(UR) + [0.05, 0.05, 0],
            color=CORAL, stroke_width=4.5
        )
        two_r = r4[5][0]  # The '2' in \frac{2 P}{\pi}
        slash_r = Line(
            two_r.get_corner(DL) + [-0.05, -0.05, 0],
            two_r.get_corner(UR) + [0.05, 0.05, 0],
            color=CORAL, stroke_width=4.5
        )
        self.play(Create(slash_l), Create(slash_r), run_time=0.75)
        self.wait(0.55)

        # Final golden Cauchy Perimeter Formula box
        final_box = RoundedRectangle(
            corner_radius=0.16, width=5.6, height=0.92,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.8
        ).move_to([3.15, -2.38, 0])
        final_eq = MathTex(
            r"\overline{w}_{\triangle}", r"=", r"\frac{P}{\pi}", r"=", r"\frac{3}{\pi}",
            font_size=40
        )
        final_eq[0].set_color(GREEN)
        final_eq[1].set_color(WHITE_TXT)
        final_eq[2].set_color(GOLD)
        final_eq[3].set_color(WHITE_TXT)
        final_eq[4].set_color(GOLD)
        final_eq.move_to(final_box)

        self.play(FadeIn(final_box), Write(final_eq), run_time=1.25)
        self.play(Circumscribe(final_box, color=GOLD, fade_out=True), run_time=1.1)
        self.wait(1.4)
