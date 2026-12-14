import json
import os
from pathlib import Path
from manim import *

times = json.loads((Path(os.getenv("EXPLAINER_AUDIO", "build/audio")) /
                    "durations.json").read_text())


class Timed(Scene):
    def finish(self):
        remaining = times[self.sid] + 0.4 - self.renderer.time
        if remaining < 0:
            raise ValueError(f"Shorten animations for {self.sid}")
        if remaining:
            self.wait(remaining)


def tile(position):
    return Square(2, color=BLUE, fill_opacity=.5).move_to(position)


class S01Square(Timed):
    sid = "s01_square"

    def construct(self):
        small = tile(DL)
        outline = Square(2, color=YELLOW).move_to(DL)
        self.play(DrawBorderThenFill(small))
        self.play(Create(outline))
        self.play(Transform(outline, Square(4, color=YELLOW)), run_time=1.5)
        self.finish()


class S02Count(Timed):
    sid = "s02_count"

    def construct(self):
        small = tile(DL)
        self.add(small, Square(4, color=YELLOW))
        right = tile(DR)
        self.play(TransformFromCopy(small, right), run_time=1.3)
        self.play(TransformFromCopy(VGroup(small, right), VGroup(tile(UL), tile(UR))),
                  run_time=1.5)
        self.play(Write(Text("2 × 2 = 4", font_size=42).shift(UP * 2.8)))
        self.finish()
