"""Package 83 part F: the geometry of the outer ring (wp/app/radial.py), on numbers. A wheel of 4 sectors at 100 %:
outer 190, inner 52, band 90, beyond 24, back 6. Run: python Wp_claude/tests/model/test_p83i.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import radial as geo  # noqa: E402

S = Suite("test_p83i")
RING = geo.wheel(4)


def at(far, deg):
    return far * math.sin(math.radians(deg)), -far * math.cos(math.radians(deg))


def cells(i, n=3):
    """Sector 0 has 3 cells, the others none."""
    return geo.row(RING, i, n, geo.ARC_NAME) if i == 0 else ()


def move(far, deg, held=None, of=cells):
    x, y = at(far, deg)
    return geo.move(x, y, RING, held, of)


def band(k):
    """A point in the middle of the band at the middle of cell k of sector 0."""
    s, e = cells(0)[k]
    return RING.outer + 45, (s + e) / 2


@S.case("size", "the ring is 90 px wide", (190.0, 280.0))
def _():
    return RING.outer, geo.reach(RING)


@S.case("page", "a page holds 12 cells at most; less when the least arc asks for it", (12, 12, True))
def _():
    deg = math.degrees(96 / (190 + 45))
    return (geo.per_page(RING, geo.ARC_NAME) if 360 / deg >= 12 else 12, geo.per_page(RING, geo.ARC_ICON),
            geo.per_page(geo.wheel(4), geo.ARC_NAME) == min(12, int(360 // deg)))


@S.case("row", "3 cells stand between the lines of a 90 degree sector; 8 go over them, centred on it", (
        (-45, -15, 15, 45), True, 0.0))
def _():
    three = cells(0)
    eight = geo.row(RING, 0, 8, geo.ARC_NAME)
    wide = eight[-1][1] - eight[0][0]
    return tuple(round(x) for x in (three[0][0], three[0][1], three[1][1], three[2][1])), wide > 90, round(
        (eight[0][0] + eight[-1][1]) / 2, 6)


@S.case("inside", "inside the wheel the direction chooses; in the middle nothing", ((None, 0, None), (None, 1, None), (
        None, None, None)))
def _():
    return move(120, 0), move(120, 90), move(30, 0)


@S.case("band", "in the band the sector is held and the direction chooses a cell; moving along never jumps", (
        (0, 0, 0), (0, 0, 2), (0, 0, None), (None, 1, None)))
def _():
    far, a = band(0)
    b_far, b = band(2)
    return (move(far, a), move(b_far, b, held=0),
            move(235, 90, held=0),            # beside the cells: the inner item of the HELD sector
            move(235, 90))                    # a sector without cells is not held


@S.case("back", "a few px back inside keeps the cell; more frees the sector", ((0, 0, 1), (None, 1, None)))
def _():
    return move(190 - 4, 0, held=0), move(190 - 8, 90, held=0)


@S.case("far", "further out than the ring and its margin only the direction counts: the INNER item", (
        (None, 0, None), (0, 0, 1), False, True))
def _():
    far = 280 + 24
    return (move(far + 1, 0, held=0), move(far - 1, 0, held=0),
            geo.outside(*at(far - 1, 0), RING, True), geo.outside(*at(far + 1, 0), RING, True))


@S.case("plain", "a wheel without ways keeps its old edge", (False, True))
def _():
    return geo.outside(*at(189, 0), RING), geo.outside(*at(191, 0), RING)


@S.case("screen", "the plate finds room beside the ring: the centre moves only when neither side has it", (
        512, 434.0, 683))
def _():
    screen = (0, 0, 1024, 768)
    return (geo.room_beside(512, 280, 220, screen), geo.room_beside(500, 280, 302, screen),
            geo.room_beside(683, 280, 300, (0, 0, 1366, 768)))


if __name__ == "__main__":
    sys.exit(S.run())
