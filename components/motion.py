from manim import *


def appear(group: VGroup) -> LaggedStart:
    return LaggedStart(
        *(FadeIn(element, shift=UP * 0.3, scale=0.8, rate_func=smooth) for element in group),
        lag_ratio=0.25,
    )

def drop_down(element: Mobject) -> LaggedStart:
    return LaggedStart(
        FadeIn(element, shift=DOWN * 0.5, scale=0.8, rate_func=smooth),
        lag_ratio=0.25,
    )



def write(group: VGroup) -> LaggedStart:
    return LaggedStart(
        *(Create(element) for element in group),
        lag_ratio=0.25,
    )


def disappear(group: VGroup) -> LaggedStart:
    return LaggedStart(
        *(FadeOut(element, shift=DOWN * 0.2, rate_func=smooth) for element in group),
        lag_ratio=0.1,
    )
