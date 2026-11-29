from manim import *
from manim.typing import *

from components.cubes import *
from components.motion import *
from components.style import *

HALF_CENTER = config.frame_height / 5

class ParityCalculation(Scene):
    def construct(self):
        data_bits = [1, 1, 0, 1]
        row = make_hamming_row().move_to(HALF_CENTER * UP)
        positions = make_position_numbers(row)
        data_bits_text = make_bits_in(data_cubes_of(row), data_bits, POSITION_COLOR)
        xor_text = MathTex(
            r"\oplus=",
            color=POSITION_COLOR,
            font_size=LABEL_FONT_SIZE,
            stroke_width=1.5
        ).move_to(HALF_CENTER * DOWN).scale(1.5)

        self.play(appear(row), run_time=1.5)
        self.wait(1)

        self.play(disappear(labels_of(row)), appear(positions), run_time=1.2)
        self.wait(1)

        self.play(write(data_bits_text), run_time=1.2)
        self.wait(1)

        self.play(Create(xor_text))

        for i in range(len(data_bits) - 1):
            self.parity_in_data_bits(row, xor_text, data_bits, i)


    def parity_in_data_bits(self, row, xor_text, data_bits, parity_index):
        data_cubes = data_cubes_of(row)
        parity_cubes = parity_cubes_of(row)
        skipped_data_index = (len(data_bits) - 2) - parity_index
        data_boxes = boxes_of(data_cubes)
        skipped_box = data_boxes[skipped_data_index]
        previous_bit = None

        right_bit = make_bit(0, PARITY_COLOR).scale(1.5).next_to(xor_text, RIGHT)
        self.play(Create(right_bit), skipped_box.animate.set_fill_color(RED))

        parity = 0
        for idx in range(len(data_bits)):
            if (idx == skipped_data_index):
                continue
            parity = data_bits[idx] ^ parity

            animations = []
            next_bit = make_bit(data_bits[idx], POSITION_COLOR).scale(1.5).next_to(xor_text, LEFT)

            if previous_bit is not None:
                animations.append(FadeOut(previous_bit, run_time=0.5))
            parity_result = make_bit(parity, PARITY_COLOR).scale(1.5).move_to(right_bit)
            animations.append(LaggedStart(
                drop_down(next_bit),
                Transform(right_bit, parity_result),
                lag_ratio=0.3,
            ))
            animations.append(FadeToColor(data_boxes[idx], GREEN, rate_func=there_and_back))
            self.play(animations)

            previous_bit = next_bit
        x: Point3D = PARITY_SYMBOL_OFFSET
        parity_bit = make_bit(parity, PARITY_COLOR).move_to(labels_of(parity_cubes)[parity_index].get_center() + (x * DOWN))
        self.play(FadeOut(previous_bit), skipped_box.animate.set_fill_color(CUBE_FILL_COLOR), Transform(right_bit, parity_bit, run_time=2.0))


