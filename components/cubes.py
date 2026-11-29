import numpy as np
from manim import *
from manim.typing import *

from components.style import *

# Hamming(7,4) layout: p1 p2 d1 p3 d2 d3 d4
SLOT_COUNT = 7
DATA_SLOTS = [2, 4, 5, 6]
PARITY_SLOTS = [0, 1, 3]


def make_box(color: str) -> RoundedRectangle:
    return RoundedRectangle(
        width=CUBE_SIZE,
        height=CUBE_SIZE,
        corner_radius=CUBE_CORNER_RADIUS,
        fill_color=CUBE_FILL_COLOR,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=BORDER_WIDTH,
    )


def make_label(letter: str, index: int, color: str) -> MathTex:
    return MathTex(
        f"{letter}_{{{index}}}",
        color=color,
        font_size=LABEL_FONT_SIZE,
    )


def make_cube(letter: str, index: int, color: str, text_offset: Point3D = ORIGIN) -> VGroup:
    box = make_box(color)
    label = make_label(letter, index, color).move_to(box.get_center() + text_offset)
    return VGroup(box, label)


def make_cube_row(letter: str, count: int, color: str, text_offset: Point3D = ORIGIN) -> VGroup:
    return VGroup(*(make_cube(letter, i, color, text_offset) for i in range(1, count + 1)))

def make_data_cubes() -> VGroup:
    return make_cube_row("d", len(DATA_SLOTS), DATA_COLOR)


def make_parity_cubes() -> VGroup:
    return make_cube_row("p", len(PARITY_SLOTS), PARITY_COLOR, PARITY_SYMBOL_OFFSET)


def slot_positions(count: int = SLOT_COUNT) -> list[np.ndarray]:
    step = CUBE_SIZE + CUBE_SPACING
    offset = (count - 1) / 2
    return [RIGHT * step * (i - offset) for i in range(count)]


def place_in_slots(cubes: VGroup, slot_indices: list[int]) -> VGroup:
    slots = slot_positions()
    for cube, slot in zip(cubes, slot_indices):
        cube.move_to(slots[slot])
    return cubes


def order_by_slot(data_cubes: VGroup, parity_cubes: VGroup) -> VGroup:
    by_slot = dict(zip(DATA_SLOTS, data_cubes)) | dict(zip(PARITY_SLOTS, parity_cubes))
    return VGroup(*(by_slot[slot] for slot in sorted(by_slot)))


def make_hamming_row() -> VGroup:
    """All seven cubes in their final slots, ordered p1 p2 d1 p3 d2 d3 d4."""
    data_cubes = place_in_slots(make_data_cubes(), DATA_SLOTS)
    parity_cubes = place_in_slots(make_parity_cubes(), PARITY_SLOTS)
    return order_by_slot(data_cubes, parity_cubes)


def boxes_of(cubes: VGroup) -> VGroup:
    return VGroup(*(cube[0] for cube in cubes))


def labels_of(cubes: VGroup) -> VGroup:
    return VGroup(*(cube[1] for cube in cubes))


def make_position_number(position: int) -> MathTex:
    return MathTex(str(position), color=POSITION_COLOR, font_size=POSITION_FONT_SIZE)


def make_position_numbers(cubes: VGroup) -> VGroup:
    """Numbers 1..n placed above each cube."""
    return VGroup(
        *(
            make_position_number(i).next_to(cube, UP, buff=POSITION_BUFF)
            for i, cube in enumerate(cubes, start=1)
        )
    )

def parity_cubes_of(row: VGroup) -> VGroup:
    return VGroup(*(row[slot] for slot in PARITY_SLOTS))


def data_cubes_of(row: VGroup) -> VGroup:
    return VGroup(*(row[slot] for slot in DATA_SLOTS))


def make_bit(value: int, color: str) -> MathTex:
    return MathTex(str(value), color=color, font_size=LABEL_FONT_SIZE)


def make_bits_in(cubes: VGroup, bits: list[int], color: str) -> VGroup:
    """One bit value centered inside each cube."""
    return VGroup(
        *(make_bit(bit, color).move_to(cube[0].get_center()) for cube, bit in zip(cubes, bits))
    )
