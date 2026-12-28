from manim import *

class SmokeTest(Scene):
    def construct(self):
        t = Text("柯西周长公式 · ManimCE 验证成功", font="Microsoft YaHei", font_size=34, color=BLUE_C).to_edge(UP)
        eq = MathTex(r"\overline{w}_{\triangle} = \frac{1}{\pi}\int_0^\pi w(\theta)\,d\theta = \frac{P}{\pi} = \frac{3}{\pi}", font_size=46, color=YELLOW)
        self.play(FadeIn(t), Write(eq))
        self.wait(0.3)
