"""Episode 01 Manim Scene: Cubical Horn Retraction R_f = {f, top}.

Render with:
    manim -pqh series/track1-million-point/manim/ep01_horn_retraction.py HornRetractionScene
"""

from __future__ import annotations

from manim import (
    BLUE_D,
    DOWN,
    FadeIn,
    FadeOut,
    GREEN_C,
    LEFT,
    Line,
    ORANGE,
    Polygon,
    RED_C,
    RIGHT,
    RoundedRectangle,
    Scene,
    Square,
    TEAL_C,
    Text,
    Transform,
    UP,
    VGroup,
    WHITE,
    YELLOW,
    Arrow,
    Create,
    Dot,
    Write,
)


class HornRetractionScene(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0B192C"

        title = Text(
            "Episode 01: Cubical Horn Retraction",
            font_size=38,
            weight="BOLD",
            color=WHITE,
        ).to_edge(UP, buff=0.45)
        subtitle = Text(
            "Squeezing a cube through its free face preserves 100% ON-set & exact H*",
            font_size=22,
            color="#94A3B8",
        ).next_to(title, DOWN, buff=0.18)

        self.play(Write(title), FadeIn(subtitle))

        # Left: Solid 2-cube p with 4 vertices and glowing coral free face f
        sq_center = LEFT * 3.2 + DOWN * 0.35
        sq = Square(side_length=2.8, fill_color=BLUE_D, fill_opacity=0.42, stroke_color=WHITE, stroke_width=3)
        sq.move_to(sq_center)
        v_coords = [
            sq.get_corner(LEFT + DOWN),
            sq.get_corner(RIGHT + DOWN),
            sq.get_corner(RIGHT + UP),
            sq.get_corner(LEFT + UP),
        ]
        dots = VGroup(*[Dot(c, radius=0.10, color=YELLOW) for c in v_coords])
        free_face = Line(v_coords[3], v_coords[2], color=RED_C, stroke_width=9)
        horn_edges = VGroup(
            Line(v_coords[3], v_coords[0], color=TEAL_C, stroke_width=7),
            Line(v_coords[0], v_coords[1], color=TEAL_C, stroke_width=7),
            Line(v_coords[1], v_coords[2], color=TEAL_C, stroke_width=7),
        )
        p_label = Text("Top cube p", font_size=24, color=WHITE).move_to(sq_center)
        f_label = Text("Free face f", font_size=22, color=RED_C).next_to(free_face, UP, buff=0.2)

        self.play(Create(sq), FadeIn(dots), Write(p_label))
        self.play(Create(free_face), Write(f_label))
        self.wait(0.5)

        # Radial retraction arrows pushing interior onto horn
        arrows = VGroup(
            Arrow(sq_center + UP * 0.9, sq_center + DOWN * 0.85, color=ORANGE, buff=0.1, stroke_width=5),
            Arrow(sq_center + UP * 0.7 + LEFT * 0.35, sq_center + LEFT * 1.15, color=ORANGE, buff=0.1, stroke_width=5),
            Arrow(sq_center + UP * 0.7 + RIGHT * 0.35, sq_center + RIGHT * 1.15, color=ORANGE, buff=0.1, stroke_width=5),
        )
        self.play(Create(arrows), Create(horn_edges))
        self.wait(0.4)

        # Collapse interior & free face -> active horn shell on right
        horn_right = horn_edges.copy().shift(RIGHT * 6.4)
        dots_right = dots.copy().shift(RIGHT * 6.4)
        horn_title = Text("Active Horn  Lambda_f(p) = d(p) \\ {f}", font_size=22, color=TEAL_C).next_to(
            horn_right, UP, buff=0.35
        )
        mid_arrow = Arrow(LEFT * 1.1 + DOWN * 0.35, RIGHT * 1.1 + DOWN * 0.35, color=TEAL_C, stroke_width=6)
        mid_txt = Text("R_f = {f, p}", font_size=22, color=TEAL_C).next_to(mid_arrow, UP, buff=0.18)

        self.play(Create(mid_arrow), Write(mid_txt))
        self.play(FadeIn(horn_right), FadeIn(dots_right), Write(horn_title))
        self.play(FadeOut(arrows))

        # Bottom summary banner
        box = RoundedRectangle(
            corner_radius=0.18, width=12.4, height=1.0, fill_color="#102A43", fill_opacity=0.95, stroke_color=TEAL_C
        ).to_edge(DOWN, buff=0.32)
        banner = Text(
            "All 4 vertices covered  |  Exact homology H*(K; F2) preserved  |  Beats 1-face swaps (94.3% vs 92.6%)",
            font_size=17,
            color=GREEN_C,
        ).move_to(box.get_center())
        self.play(FadeIn(box), Write(banner))
        self.wait(1.6)
