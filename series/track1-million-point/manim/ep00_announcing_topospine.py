"""Manim CE scene: TopoSpine announcement — what it is / what ships / 1-year plan.

Render (from series/track1-million-point/manim):
  manim -qh ep00_announcing_topospine.py AnnouncingTopoSpine
"""

from __future__ import annotations

from manim import *


class AnnouncingTopoSpine(Scene):
    def construct(self) -> None:
        title = Text("TopoSpine", font_size=56, weight=BOLD, color=BLUE_D)
        subtitle = Text(
            "Certified topology for CAD · CompBio · Quantum",
            font_size=28,
            color=GREY_B,
        )
        head = VGroup(title, subtitle).arrange(DOWN, buff=0.25).to_edge(UP)
        self.play(FadeIn(title, shift=UP * 0.2), FadeIn(subtitle))
        self.wait(0.6)

        pillars = VGroup(
            self._card("Physical CAD", "Manifolds · STL · χ exact", TEAL),
            self._card("VLSI CAD", "1M gcells · ISPD · 56×", ORANGE),
            self._card("Functional CAD", "Verilog → ABC · 100% cec", RED_C),
        ).arrange(RIGHT, buff=0.45).next_to(head, DOWN, buff=0.7)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in pillars], lag_ratio=0.2))
        self.wait(0.8)

        year = Text("1-Year Push", font_size=32, weight=BOLD, color=BLUE_E).next_to(pillars, DOWN, buff=0.7)
        qs = VGroup(
            Text("Q1 Publish", font_size=24, color=GREY_A),
            Text("Q2 Engines", font_size=24, color=GREY_A),
            Text("Q3 Field Proofs", font_size=24, color=GREY_A),
            Text("Q4 Track-2 + 1M-gate", font_size=24, color=GREY_A),
        ).arrange(RIGHT, buff=0.55).next_to(year, DOWN, buff=0.35)
        self.play(Write(year))
        self.play(LaggedStart(*[FadeIn(q, shift=RIGHT * 0.1) for q in qs], lag_ratio=0.15))
        self.wait(1.2)

        footer = Text("Claim Ledger C45–C67  ·  Papers A–H  ·  Track 1 ACTIVE", font_size=22, color=GREY_B)
        footer.to_edge(DOWN)
        self.play(FadeIn(footer))
        self.wait(1.5)

    @staticmethod
    def _card(title: str, line: str, color) -> VGroup:
        box = RoundedRectangle(width=3.6, height=1.6, corner_radius=0.12, color=color, stroke_width=3)
        body = VGroup(
            Text(title, font_size=26, weight=BOLD, color=color),
            Text(line, font_size=18, color=GREY_A),
        ).arrange(DOWN, buff=0.18)
        body.move_to(box.get_center())
        return VGroup(box, body)
