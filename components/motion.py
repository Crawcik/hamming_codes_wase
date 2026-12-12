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


def highlight_in(group: VGroup) -> LaggedStart:
    return LaggedStart(
        *(FadeIn(element, scale=0.9, rate_func=smooth) for element in group),
        lag_ratio=0.2,
    )


def fly_copies(sources: VGroup, targets: VGroup) -> LaggedStart:
    """Copies of each source move into the matching target."""
    return LaggedStart(
        *(TransformFromCopy(source, target, path_arc=-PI / 6) for source, target in zip(sources, targets)),
        lag_ratio=0.15,
    )


def disappear(group: VGroup) -> LaggedStart:
    return LaggedStart(
        *(FadeOut(element, shift=DOWN * 0.2, rate_func=smooth) for element in group),
        lag_ratio=0.1,
    )
