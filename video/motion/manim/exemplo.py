"""Explicativo com Manim (conta, conceito, gráfico). Juros compostos em 9:16, sem LaTeX (só Text).
Rodar: python3 -m manim -r 1080,1920 --fps 30 video/motion/manim/exemplo.py JurosCompostos -o juros.mp4
Prévia rápida: -r 540,960 --fps 15. Copie este arquivo para a pasta da peça e troque a cena; o mp4 entra no filme como clipe."""
from manim import *
import os, manimpango
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "fontes")
for n in ("BarlowCondensed-Bold.ttf", "BarlowCondensed-SemiBold.ttf"):
    if os.path.exists(os.path.join(_f, n)): manimpango.register_font(os.path.abspath(os.path.join(_f, n)))
config.frame_width = 9; config.frame_height = 16
DEST, TXT, CIN = "#FF5B2E", "#F2F0EC", "#4A4852"
config.background_color = "#0E0E12"
FONTE = "Barlow Condensed"
class JurosCompostos(Scene):
    def construct(self):
        t = Text("1% ao mês parece pouco", font=FONTE, weight=BOLD, color=TXT).scale_to_fit_width(7).to_edge(UP, buff=2.6)
        self.play(Write(t), run_time=.9)
        ax = Axes(x_range=[0, 120, 24], y_range=[0, 3.6, 1], x_length=6.6, y_length=6, axis_config={"color": CIN, "include_tip": False}).shift(DOWN * .3)
        simples = ax.plot(lambda x: 1 + .01 * x, x_range=[0, 120], color=CIN, stroke_width=8)
        comp = ax.plot(lambda x: 1.01 ** x, x_range=[0, 120], color=DEST, stroke_width=10)
        self.play(Create(ax), run_time=.6)
        x = ValueTracker(0)
        ponto = always_redraw(lambda: Dot(ax.c2p(x.get_value(), 1.01 ** x.get_value()), radius=.14, color=DEST))
        num = always_redraw(lambda: Text(f"{1.01 ** x.get_value():.1f}x".replace(".", ","), font=FONTE, weight=BOLD, color=DEST).scale(1.3).next_to(ponto, UL, buff=.15))
        self.play(Create(simples), run_time=.6)
        self.add(ponto, num)
        self.play(Create(comp), x.animate.set_value(120), run_time=2.2, rate_func=smooth)
        r = Text("em 10 anos, com juros sobre juros", font=FONTE, color=TXT).scale_to_fit_width(6.4).next_to(ax, DOWN, buff=.5)
        self.play(FadeIn(r, shift=UP * .3), run_time=.5); self.wait(1)
