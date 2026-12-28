from math import cos, pi, sin
import numpy as np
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


def zh(s, size=22, color=WHITE_TXT, weight=BOLD):
    return Text(s, font="Microsoft YaHei", font_size=size, color=color, weight=weight)


class IntroScene01(Scene):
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

        # =====================================================================
        # BEAT 1: OPENING TITLE CARD (0.0s - 3.6s)
        # =====================================================================
        series_pill = RoundedRectangle(
            corner_radius=0.14, width=5.4, height=0.56,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([0, 1.55, 0])
        series_txt = zh("当信息有了长度 · EP02（上半场）", size=20, color=CYAN).move_to(series_pill)

        main_title = zh("随机切一刀！", size=54, color=WHITE_TXT).move_to([0, 0.35, 0])
        sub_title = zh("为什么三角形的极限恰好是 1.5？", size=32, color=GOLD).move_to([0, -0.62, 0])
        part_tag = zh("零黑盒证明 1.5 bit·m 绝对下界", size=20, color=SLATE, weight=NORMAL).move_to([0, -1.48, 0])
        accent_line = Line([-3.4, -1.08, 0], [3.4, -1.08, 0], color=GOLD, stroke_width=2.4)

        self.play(FadeIn(series_pill, shift=DOWN * 0.15), FadeIn(series_txt), run_time=0.6)
        self.play(FadeIn(main_title, scale=0.92), run_time=0.65)
        self.play(FadeIn(sub_title, shift=UP * 0.15), Create(accent_line), FadeIn(part_tag), run_time=0.75)
        self.wait(1.1)

        title_group = VGroup(series_pill, series_txt, main_title, sub_title, accent_line, part_tag)
        self.play(FadeOut(title_group, shift=UP * 0.25), run_time=0.55)

        # =====================================================================
        # BEAT 2: MAIN OVERVIEW (Triangle P=3m -> 1.5 bit·m + Core Question & Tools)
        # =====================================================================
        header_dot = Dot(radius=0.07, color=CYAN).move_to([-6.3, 3.55, 0])
        header_title = zh("随机切一刀 · EP02（上）：证明 1.5 绝对下界", size=23, color=WHITE_TXT).next_to(
            header_dot, RIGHT, buff=0.18
        )
        header_idx = Text("01 / 08", font="Consolas", font_size=20, color=SLATE).move_to([6.2, 3.55, 0])
        header_line = Line([-6.5, 3.22, 0], [6.5, 3.22, 0], color="#1E2D45", stroke_width=2)

        panel = RoundedRectangle(
            corner_radius=0.20, width=12.6, height=5.8,
            fill_color=CARD_FILL, fill_opacity=0.92, stroke_color=CYAN, stroke_width=2.2
        ).move_to([0.0, -0.15, 0])
        divider = Line([-0.45, 2.55, 0], [-0.45, -2.85, 0], color=CARD_STROKE, stroke_width=2.0)

        self.play(
            FadeIn(header_dot, header_title, header_idx), Create(header_line),
            FadeIn(panel), Create(divider),
            run_time=0.65,
        )

        # Left side: Equilateral triangle (side 1 m, P = 3 m -> limit 1.5 bit·m)
        l_cx = -3.38
        l_head = zh("上集留下的神秘巧合", size=20, color=CYAN).move_to([l_cx, 2.34, 0])
        tc = np.array([l_cx, 0.42, 0])
        r = 1.45
        angles = [pi / 2, pi / 2 + 2 * pi / 3, pi / 2 + 4 * pi / 3]
        A, B, C = [tc + np.array([r * cos(a), r * sin(a), 0]) for a in angles]

        tri = Polygon(A, B, C, color=CYAN, stroke_width=5.5, fill_color=CYAN, fill_opacity=0.10)
        verts = VGroup()
        for pt, name, off in [(A, "A", UP * 0.28), (B, "B", DL * 0.26), (C, "C", DR * 0.26)]:
            verts.add(
                Dot(pt, radius=0.11, color=GOLD).set_z_index(8),
                Dot(pt, radius=0.05, color=WHITE_TXT).set_z_index(9),
                MathTex(name, color=GOLD, font_size=28).move_to(pt + off).set_z_index(10),
            )
        side_lbls = VGroup(
            MathTex("1\\,\\text{m}", color=SLATE, font_size=22).move_to(0.5 * (A + B) + UL * 0.28),
            MathTex("1\\,\\text{m}", color=SLATE, font_size=22).move_to(0.5 * (A + C) + UR * 0.28),
            MathTex("1\\,\\text{m}", color=SLATE, font_size=22).move_to(0.5 * (B + C) + DOWN * 0.28),
        )

        p_pill = RoundedRectangle(
            corner_radius=0.12, width=4.8, height=0.58,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.6
        ).move_to([l_cx, -1.58, 0])
        p_txt = zh("等边三角形周长  P = 3 m", size=17, color=CYAN).move_to(p_pill)

        lim_pill = RoundedRectangle(
            corner_radius=0.12, width=4.8, height=0.66,
            fill_color="#211B10", fill_opacity=0.96, stroke_color=GOLD, stroke_width=2.2
        ).move_to([l_cx, -2.36, 0])
        lim_txt = zh("信息搬运极限 = 1.5 bit·m（半周长！）", size=16, color=GOLD).move_to(lim_pill)

        self.play(FadeIn(l_head), Create(tri), FadeIn(verts), FadeIn(side_lbls), run_time=0.95)
        self.play(FadeIn(p_pill, shift=UP * 0.1), FadeIn(p_txt), run_time=0.65)
        self.play(
            tri.animate.set_stroke(GOLD).set_fill(GOLD, opacity=0.14),
            FadeIn(lim_pill, shift=UP * 0.1), FadeIn(lim_txt),
            run_time=0.8,
        )
        self.wait(0.45)

        # Right side: Core question card + 2 elementary tools + Part 2 teaser
        r_cx = 2.92
        r_head = zh("本集路线图：零黑盒拆解下界", size=20, color=WHITE_TXT).move_to([r_cx, 2.34, 0])

        q_box = RoundedRectangle(
            corner_radius=0.14, width=6.05, height=1.24,
            fill_color="#2A1216", fill_opacity=0.95, stroke_color=CORAL, stroke_width=2.0
        ).move_to([r_cx, 1.24, 0])
        q_t1 = zh("上半场核心问题（定理 1 下界）：", size=16, color=CORAL).move_to([r_cx, 1.54, 0])
        q_t2 = zh("为什么任何布线网络，哪怕藏满路由器，", size=16, color=WHITE_TXT, weight=NORMAL).move_to([r_cx, 1.16, 0])
        q_t3 = zh("都绝不可能压到 1.5 bit·m 以下？", size=17, color=GOLD).move_to([r_cx, 0.80, 0])

        tool1_box = RoundedRectangle(
            corner_radius=0.12, width=6.05, height=0.82,
            fill_color="#10243C", fill_opacity=0.95, stroke_color=CYAN, stroke_width=1.8
        ).move_to([r_cx, -0.10, 0])
        tool1_t1 = zh("工具 ①  一束平行光（柯西投影公式）", size=17, color=CYAN).move_to([r_cx, 0.08, 0])
        tool1_t2 = zh("单根木棍平均影子 2L/π → 三角形平均影子 3/π", size=14, color=SLATE, weight=NORMAL).move_to([r_cx, -0.28, 0])

        tool2_box = RoundedRectangle(
            corner_radius=0.12, width=6.05, height=0.82,
            fill_color="#211B10", fill_opacity=0.95, stroke_color=AMBER, stroke_width=1.8
        ).move_to([r_cx, -1.16, 0])
        tool2_t1 = zh("工具 ②  一把激光刀（海关边境线积分）", size=17, color=AMBER).move_to([r_cx, -0.98, 0])
        tool2_t2 = zh("每一刀供给 ≥ 需求 → 扫描积分 + 柯西填空锁死 1.5", size=14, color=SLATE, weight=NORMAL).move_to([r_cx, -1.34, 0])

        p2_box = RoundedRectangle(
            corner_radius=0.12, width=6.05, height=0.66,
            fill_color="#0D2620", fill_opacity=0.95, stroke_color=GREEN, stroke_width=1.6
        ).move_to([r_cx, -2.26, 0])
        p2_txt = zh("下半场预告：扔掉路由器，用完全平方公式打破 1.732！", size=15, color=GREEN).move_to(p2_box)

        self.play(FadeIn(r_head), FadeIn(q_box, shift=LEFT * 0.15), FadeIn(q_t1, q_t2, q_t3), run_time=0.95)
        self.wait(0.45)
        self.play(FadeIn(tool1_box, shift=UP * 0.12), FadeIn(tool1_t1, tool1_t2), run_time=0.75)
        self.wait(0.35)
        self.play(FadeIn(tool2_box, shift=UP * 0.12), FadeIn(tool2_t1, tool2_t2), run_time=0.75)
        self.wait(0.35)
        self.play(FadeIn(p2_box, shift=UP * 0.12), FadeIn(p2_txt), run_time=0.7)
        self.play(Indicate(lim_pill, color=GOLD, scale_factor=1.04), run_time=0.7)
        self.wait(1.0)
