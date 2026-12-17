"""Episode 02 Manim Scene: Zero-Axiom Lean 4 Cover Non-Invariance in Q_4.

Render with:
    manim -pqh series/track1-million-point/manim/ep02_cover_noninvariance_q4.py CoverNonInvarianceScene
"""

from __future__ import annotations

from manim import (
    BLUE_C,
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    GREEN_C,
    LEFT,
    ORANGE,
    RED_C,
    RIGHT,
    RoundedRectangle,
    Scene,
    Square,
    TEAL_C,
    Text,
    UP,
    VGroup,
    WHITE,
    Write,
)


class CoverNonInvarianceScene(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0B192C"

        title = Text(
            "Episode 02: Cover Non-Invariance in {0,1}^4",
            font_size=36,
            weight="BOLD",
            color=WHITE,
        ).to_edge(UP, buff=0.4)
        badge = Text(
            "Machine-Checked in Lean 4  |  0 Custom Axioms  |  0 sorry",
            font_size=21,
            color=GREEN_C,
        ).next_to(title, DOWN, buff=0.16)
        self.play(Write(title), FadeIn(badge))

        # Left side: Theorem 1 (b0 split on same 10 minterms, both global min size 4)
        t1_head = Text("Theorem 1: Minimum Prime Covers Break b_0", font_size=23, color=TEAL_C).move_to(
            LEFT * 3.3 + UP * 1.65
        )
        # Connected complex M_A (3 joined squares)
        ma_sq = VGroup(
            Square(0.95, fill_color=TEAL_C, fill_opacity=0.45, stroke_color=TEAL_C).move_to(LEFT * 4.5 + UP * 0.35),
            Square(0.95, fill_color=TEAL_C, fill_opacity=0.45, stroke_color=TEAL_C).move_to(LEFT * 3.55 + UP * 0.35),
            Square(0.95, fill_color=TEAL_C, fill_opacity=0.45, stroke_color=TEAL_C).move_to(LEFT * 3.55 + DOWN * 0.6),
        )
        ma_lbl = Text("M_A (size 4):  chi = 1,  b_0 = 1  (Connected)", font_size=19, color=TEAL_C).move_to(
            LEFT * 3.3 + DOWN * 1.55
        )

        # Disconnected complex M_B (2 separated pieces)
        mb_sq = VGroup(
            Square(0.95, fill_color=RED_C, fill_opacity=0.45, stroke_color=RED_C).move_to(LEFT * 4.75 + UP * 0.5),
            Square(0.95, fill_color=RED_C, fill_opacity=0.45, stroke_color=RED_C).move_to(LEFT * 2.45 + DOWN * 0.55),
            Square(0.95, fill_color=RED_C, fill_opacity=0.45, stroke_color=RED_C).move_to(LEFT * 1.50 + DOWN * 0.55),
        )
        mb_lbl = Text("M_B (size 4):  chi = 2,  b_0 = 2  (SPLIT!)", font_size=19, color=RED_C).move_to(
            LEFT * 3.3 + DOWN * 1.55
        )

        # Right side: Theorem 2 (b1 hole destroyed on same 12 minterms)
        t2_head = Text("Theorem 2: Irredundant Covers Break b_1", font_size=23, color=ORANGE).move_to(
            RIGHT * 3.3 + UP * 1.65
        )
        ring_coords = [
            RIGHT * 2.1 + UP * 0.65,
            RIGHT * 3.05 + UP * 0.65,
            RIGHT * 4.0 + UP * 0.65,
            RIGHT * 4.0 + DOWN * 0.3,
            RIGHT * 4.0 + DOWN * 1.25,
            RIGHT * 3.05 + DOWN * 1.25,
            RIGHT * 2.1 + DOWN * 1.25,
            RIGHT * 2.1 + DOWN * 0.3,
        ]
        ring = VGroup(
            *[Square(0.88, fill_color=BLUE_C, fill_opacity=0.42, stroke_color=BLUE_C).move_to(c) for c in ring_coords]
        )
        ring_lbl = Text("Ring C_ring:  chi = 0,  b_1 = 1  (1 Hole)", font_size=19, color=BLUE_C).move_to(
            RIGHT * 3.3 + DOWN * 2.05
        )
        tree_lbl = Text("Tree C_tree:  chi = 1,  b_1 = 0  (Hole Gone!)", font_size=19, color=ORANGE).move_to(
            RIGHT * 3.3 + DOWN * 2.05
        )

        self.play(Write(t1_head), Create(ma_sq), Write(ma_lbl))
        self.wait(0.8)
        self.play(FadeOut(ma_sq), FadeOut(ma_lbl))
        self.play(Create(mb_sq), Write(mb_lbl))
        self.wait(0.7)

        self.play(Write(t2_head), Create(ring), Write(ring_lbl))
        self.wait(0.8)
        # Break the loop by removing one square from the ring
        self.play(FadeOut(ring[3]), FadeOut(ring_lbl), ring.animate.set_color(ORANGE))
        self.play(Write(tree_lbl))
        self.wait(0.6)

        box = RoundedRectangle(
            corner_radius=0.18, width=11.8, height=0.9, fill_color="#102A43", fill_opacity=0.95, stroke_color=ORANGE
        ).to_edge(DOWN, buff=0.28)
        footer = Text(
            "Same ON-set != Same Topology   ->   Certify Boolean Equivalence (SAT cec) AND Homology Separately!",
            font_size=19,
            color=WHITE,
        ).move_to(box.get_center())
        self.play(FadeIn(box), Write(footer))
        self.wait(1.6)
