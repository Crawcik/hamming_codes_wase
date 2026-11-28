from manim import RIGHT, Scene, smooth

from components.cubes import (
    DATA_SLOTS,
    PARITY_SLOTS,
    boxes_of,
    labels_of,
    make_data_cubes,
    make_parity_cubes,
    place_in_slots,
    slot_positions,
)
from components.motion import appear, write
from components.style import CUBE_SPACING


class DataBitsIntro(Scene):
    def construct(self):
        data_cubes = make_data_cubes()
        data_cubes.arrange(RIGHT, buff=CUBE_SPACING).move_to(0)
        parity_cubes = place_in_slots(make_parity_cubes(), PARITY_SLOTS)

        self.play(appear(data_cubes), run_time=1)
        self.wait(1)

        slots = slot_positions()
        self.play(
            *(
                cube.animate.move_to(slots[slot])
                for cube, slot in zip(data_cubes, DATA_SLOTS)
            ),
            run_time=1.2,
            rate_func=smooth,
        )
        self.wait(0.3)
        self.play(appear(boxes_of(parity_cubes)), run_time=1)
        self.play(write(labels_of(parity_cubes)), run_time=1)
        self.wait(1)
