from manim import *

from components.math import *
from components.style import *

FORMULA_FONT_SIZE = 48
PARITY_PART_INDICES = (1, 5)


def parity_symbol(parity: int | None) -> str:
    return "p" if parity is None else str(parity)


def power_symbol(parity: int | None) -> str:
    exponent = "p-1" if parity is None else str(parity - 1)
    return f"2^{{{exponent}}}"


def total_symbol(total: int | None) -> str:
    return "n" if total is None else str(total)


def run_formula_parts(parity: int | None, total: int | None) -> list[str]:
    r"""R_p = { b < n wedge floor(b / 2^(p-1)) mod 2 = 1 } - positions checked by parity bit b."""
    return [
        r"R_{", parity_symbol(parity), r"} = \Big\{\, b < ", total_symbol(total),
        r" \;\wedge\; \Big\lfloor b \,/\, ", power_symbol(parity),
        r" \Big\rfloor \bmod 2 = 1 \,\Big\}",
    ]


def color_parity_parts(formula: MathTex) -> MathTex:
    for index in PARITY_PART_INDICES:
        formula[index].set_color(HIGHLIGHT_COLOR)
    return formula


def make_run_formula(parity: int | None = None, total: int | None = None) -> MathTex:
    """General formula when called without arguments, filled-in values otherwise."""
    formula = MathTex(
        *run_formula_parts(parity, total),
        color=POSITION_COLOR,
        font_size=FORMULA_FONT_SIZE,
    )
    return color_parity_parts(formula)


def xor_chain_parts(values: list[int]) -> list[str]:
    """[v0, ⊕, v1, ⊕, ..., vn] as separate parts."""
    parts = []
    for index, value in enumerate(values):
        if index > 0:
            parts.append(r"\oplus")
        parts.append(str(value))
    return parts


def xor_formula_parts(parity: int, values: list[int]) -> list[str]:
    r"""\bigoplus_{b in R_p} x_b = v0 ⊕ v1 ⊕ ... = result"""
    left = rf"\bigoplus_{{b \in R_{{{parity}}}}} x_b"
    return [left, "="] + xor_chain_parts(values) + ["=", str(xor_all(values))]


def make_xor_formula(parity: int, values: list[int]) -> MathTex:
    formula = MathTex(
        *xor_formula_parts(parity, values),
        color=POSITION_COLOR,
        font_size=FORMULA_FONT_SIZE,
    )

    formula[-1].set_color(HIGHLIGHT_COLOR if xor_all(values) == 0 else ERROR_COLOR)
    return formula


def xor_lead_of(formula: MathTex) -> VGroup:
    """`⊕ x_b =` part on the left."""
    return VGroup(formula[0], formula[1])


def xor_values_of(formula: MathTex) -> VGroup:
    """Value parts of the chain, without ⊕ signs."""
    return VGroup(*formula[2:-2:2])


def xor_operators_of(formula: MathTex) -> VGroup:
    return VGroup(*formula[3:-2:2])


def xor_result_of(formula: MathTex) -> VGroup:
    """Final `= result` part."""
    return VGroup(formula[-2], formula[-1])
