from manim import *

from components.cubes import *
from components.formulas import *
from components.motion import *
from components.style import *

# Extended Hamming (15,11) + overall parity bit at position 0
TOTAL_BITS = 16
PARITY_COUNT = 4

def get_15_11_row():
    row = make_extended_row(TOTAL_BITS).move_to(HALF_CENTER * UP)
    return row, make_position_numbers(row, start=0)


class ParityCorrectionSetup(Scene):
    def construct(self):
        row, positions = get_15_11_row()

        self.play(appear(row), run_time=2)
        self.play(appear(positions), run_time=1.5)
        self.wait(1)

        formula = make_run_formula().move_to(HALF_CENTER * DOWN)
        self.play(Write(formula), run_time=2)
        self.wait(1)

        parity = 1
        i = 1
        while i < TOTAL_BITS:
            highlights = make_column_highlights(row, positions, mask=i)
            formula_for_mask = make_run_formula(parity, TOTAL_BITS).move_to(formula)
            self.play(Transform(formula, formula_for_mask), run_time=1.0)
            self.play(highlight_in(highlights), run_time=1.0)
            self.wait(1)
            self.play(FadeOut(highlights))
            i = i*2
            parity = parity + 1


class CorrectionExample:
    """Shared flow for correction examples. Mix with Scene and set `bits`."""
    bits: list[int] = []

    def construct(self):
        row, positions = get_15_11_row()
        self.add(row, positions)

        bits_text = make_extended_bits_in(row, self.bits)
        self.play(write(bits_text), run_time=2)
        self.wait(1)

        for parity in range(PARITY_COUNT, 0, -1):
            self.show_parity_check(row, positions, self.bits, bits_text, parity)

        self.wait(1)
        self.correct_error(row, bits_text)

    def correct_error(self, row, bits_text):
        bad = error_position(self.bits)
        overall_bit = bits_text[0]
        bad_bit = bits_text[bad]
        fixed_bit = make_fitted_bit(1 - self.bits[bad], row[bad], HIGHLIGHT_COLOR).move_to(bad_bit)

        self.play(FadeToColor(overall_bit, color=ERROR_COLOR), run_time=1)
        self.wait(1)
        self.play(FadeToColor(bad_bit, color=ERROR_COLOR))
        self.wait(1)
        self.play(LaggedStart(
            Transform(bad_bit, fixed_bit),
            FadeToColor(overall_bit, color=HIGHLIGHT_COLOR), lag_ratio=0.2),
            run_time=1.5)
        self.wait(1)


    def show_parity_check(self, row, positions, bits, bits_text, parity):
        mask = parity_mask(parity)
        checked = positions_with_bit(TOTAL_BITS, mask)
        checked_bits = [bits[i] for i in checked]
        highlights = make_column_highlights(row, positions, mask)
        formula = make_xor_formula(parity, checked_bits).move_to(HALF_CENTER * DOWN)
        checked_bits_text = VGroup(*(bits_text[i] for i in checked))

        self.play(highlight_in(highlights), run_time=1.0)
        self.play(Write(xor_lead_of(formula)), run_time=1.2)
        self.play(
            fly_copies(checked_bits_text, xor_values_of(formula)),
            FadeIn(xor_operators_of(formula), lag_ratio=0.15),
            run_time=2.0,
        )
        self.play(Write(xor_result_of(formula)), run_time=1.0)
        self.wait(1)
        self.play(FadeOut(formula), FadeOut(highlights))

        if xor_all(checked_bits) == 0:
            self.play(FadeToColor(checked_bits_text, color=HIGHLIGHT_COLOR))


class ParityCorrectionExample1(CorrectionExample, Scene):
    # NOTE: bit 6 bad
    bits = [1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1]


class ParityCorrectionExample2(CorrectionExample, Scene):
    # NOTE: bit 8 bad (a parity bit)
    bits = [1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 0]