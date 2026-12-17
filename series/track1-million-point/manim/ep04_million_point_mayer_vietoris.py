"""Episode 04 Manim Scene: Breaking the Million-Point Barrier via Mayer-Vietoris Tiling.

Render with:
    manim -pqh series/track1-million-point/manim/ep04_million_point_mayer_vietoris.py MillionPointMayerVietorisScene
"""

from __future__ import annotations

from manim import (
    BLUE_D,
    Create,
    DOWN,
    DashedLine,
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


class MillionPointMayerVietorisScene(Scene):
    def construct(self) -> None:
        self.camera.background_color = "#0B192C"

        title = Text(
            "Episode 04: Breaking the Million-Point Barrier",
            font_size=36,
            weight="BOLD",
            color=WHITE,
        ).to_edge(UP, buff=0.38)
        sub = Text(
            "1,000,000 (100^3) to 2,097,152 (128^3) noisy voxels -> 96-99.8% reduction in 4-33 ms",
            font_size=20,
            color="#94A3B8",
        ).next_to(title, DOWN, buff=0.14)
        self.play(Write(title), FadeIn(sub))

        # Build an 8x8 visual grid representing a 1M-voxel volume with an inner hole
        cells = []
        keep_loop = set()
        for r in range(8):
            for c in range(8):
                # Hollow annulus
                if 2 <= r <= 5 and 2 <= c <= 5:
                    continue
                sq = Square(side_length=0.46, fill_color=BLUE_D, fill_opacity=0.82, stroke_color="#1E293B", stroke_width=1.5)
                sq.move_to(LEFT * 3.1 + RIGHT * (c - 3.5) * 0.48 + DOWN * 0.25 + UP * (3.5 - r) * 0.48)
                is_seam = (r in (3, 4)) or (c in (3, 4))
                is_core = (r in (1, 6) and 1 <= c <= 6) or (c in (1, 6) and 1 <= r <= 6)
                cells.append((r, c, is_seam, is_core, sq))
                if is_core:
                    keep_loop.add((r, c))

        grid_grp = VGroup(*[x[4] for x in cells])
        self.play(FadeIn(grid_grp))

        # Status box on the right
        panel = RoundedRectangle(
            corner_radius=0.18, width=5.3, height=3.85, fill_color="#102A43", fill_opacity=0.95, stroke_color="#334E68"
        ).move_to(RIGHT * 3.35 + DOWN * 0.25)
        self.play(FadeIn(panel))

        s0 = Text("Step 1: Exact eps = 0\nStalls on sensor noise!\nOnly 0.4% - 3.3% removed", font_size=21, color=RED_C).move_to(
            panel.get_center()
        )
        self.play(Write(s0))
        self.wait(0.8)

        # Draw Mayer-Vietoris halo seam lines splitting into parallel tiles
        seam_v = DashedLine(LEFT * 3.1 + UP * 1.8, LEFT * 3.1 + DOWN * 2.3, color=ORANGE, stroke_width=5)
        seam_h = DashedLine(LEFT * 5.2 + DOWN * 0.25, LEFT * 1.0 + DOWN * 0.25, color=ORANGE, stroke_width=5)
        s1 = Text(
            "Step 2: Pass 1 (8 Threads)\nHalo-locked tile interiors\ncollapse lock-free (eps=0.15)",
            font_size=21,
            color=ORANGE,
        ).move_to(panel.get_center())
        self.play(FadeOut(s0), Create(seam_v), Create(seam_h), Write(s1))

        # Collapse non-seam, non-core cells in parallel!
        pass1_fade = [FadeOut(sq) for (_, _, is_seam, is_core, sq) in cells if (not is_seam and not is_core)]
        self.play(*pass1_fade, run_time=1.0)
        self.wait(0.4)

        # Step 3: Unlock seam & run Pass 2 seam reconciliation
        s2 = Text(
            "Step 3: Pass 2 Seam Sweep\nUnlock seams -> thin skeleton\nExact chi preserved!",
            font_size=21,
            color=TEAL_C,
        ).move_to(panel.get_center())
        pass2_fade = [FadeOut(sq) for (_, _, is_seam, is_core, sq) in cells if (is_seam and not is_core)]
        core_recolor = [sq.animate.set_fill(TEAL_C, opacity=0.95) for (_, _, _, is_core, sq) in cells if is_core]
        self.play(FadeOut(s1), FadeOut(seam_v), FadeOut(seam_h), Write(s2))
        self.play(*pass2_fade, *core_recolor, run_time=1.0)
        self.wait(0.5)

        # Final live industrial metrics card
        s3 = Text(
            "Live 100^3 (1M pts) Results:\n"
            "- CAD Manifold: 99.6% (17.3 ms)\n"
            "- Cryo-EM Capsid: 97.5% (16.6 ms)\n"
            "- Quantum Lattice: 96.6% (4.2 ms)\n"
            "Cert: Exact chi + d_B <= 0.15",
            font_size=19,
            color=GREEN_C,
        ).move_to(panel.get_center())
        self.play(FadeOut(s2), Write(s3))
        self.wait(1.8)
