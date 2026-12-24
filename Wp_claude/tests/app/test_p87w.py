"""Package 87A M6b: the geometry of the wheel of the attacks without a window: 430 px across, every circle at least 30 px and
inside its weapon, the middle holds its circles, nothing overlaps, for 1-4 weapons, 3-12 kinds and 70-150 %; what is under the
mouse. Run: python Wp_claude/tests/app/test_p87w.py"""
import math
import os
import sys
from types import SimpleNamespace as NS

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import radial as geo  # noqa: E402
from wp.app import strike_wheel as sw  # noqa: E402

S = Suite("test_p87w")
SCALES = (0.7, 1.0, 1.25, 1.5)
AIR = 0.5


def arm(boosts=1, hurts=True):
    return NS(hurts=hurts, boosts=tuple(("b%d" % i, "+1d8", "") for i in range(boosts)))


def every():
    for scale in SCALES:
        for n in range(3, 13):
            d = sw.Disc(scale, n)
            for i in range(n):
                for count in range(1, 5):
                    yield d, i, sw.row(d, i, count)


@S.case("size", "at 100 % 430 px across, circles 32 px wide", (430, 32))
def _():
    d = sw.Disc(1.0, 12)
    return 2 * d.reach, 2 * d.circle


@S.case("content", "the content of every weapon is inside its slice (all corners)", [])
def _():
    bad = []
    for d, i, spans in every():
        for span in spans:
            x, y, w, h = sw.box(d, span)
            for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h), (x + w / 2, y), (x + w / 2, y + h)):
                off = (geo.angle(px, py) - span[0]) % 360
                if not (d.kinds + AIR <= math.hypot(px, py) <= d.cells - AIR and AIR < off < sw.SPAN - AIR):
                    bad.append((d.scale, d.count, i, round(px), round(py)))
    return bad[:3]


@S.case("circles", "hit and hurt are inside the slice and apart; the add-on is behind it, inside the wheel", [])
def _():
    bad = []
    for d, i, spans in every():
        for span in spans:
            got, r = sw.circles(d, span, arm()), d.circle
            hit, hurt, boost = got[sw.HIT], got[sw.HURT], got[sw.BOOST + "b0"]
            if math.dist(hit, hurt) < 2 * r or any(not d.kinds < math.hypot(*c) - r or math.hypot(*c) + r > d.cells + AIR for c in (hit, hurt)):
                bad.append(("pair", d.scale, d.count, i))
            if math.hypot(*boost) + r > d.reach + AIR or math.hypot(*boost) - r < d.cells - AIR:
                bad.append(("boost", d.scale, d.count, i))
    return bad[:3]


@S.case("middle", "two or three circles inside the middle, apart", (True, True, [sw.HIT]))
def _():
    out = []
    for boosts in (0, 1):
        d = sw.Disc(1.0, 6)
        got = list(sw.middle(d, arm(boosts)).values())
        out.append(all(math.hypot(*c) + d.circle <= d.mid + AIR for c in got)
                   and all(math.dist(a, b) >= 2 * d.circle for k, a in enumerate(got) for b in got[k + 1:]))
    return tuple(out) + (list(sw.middle(sw.Disc(1.0, 6), arm(0, False))),)


@S.case("under", "the mouse: middle, kind, weapon, circle; behind the kinds the kind stays held although its row is wider",
        (("middle", "hit"), ("kind", 2, -1, ""), ("weapon", 2, 0, "hurt"), ("weapon", 2, 0, ""), ("", 2)))
def _():
    found = tuple(NS(weapons=(arm(),) * 3) for _n in range(12))
    d = sw.Disc(1.0, 12)
    spot = sw.at(*sw.middle(d, arm())[sw.HIT], d, found, None, arm())
    kind = sw.at(*sw.polar(75, 60), d, found, None, None)
    spans = sw.row(d, 2, 3)
    c = sw.at(*sw.circles(d, spans[0], arm())[sw.HURT], d, found, 2, None)
    x, y, w, _h = sw.box(d, spans[0])
    beside = sw.at(x + w / 2, y + 6, d, found, 2, None)
    away = sw.at(*sw.polar(140, 240), d, found, 2, None)
    return (spot.zone, spot.part), tuple(kind), tuple(c), tuple(beside), (away.zone, away.kind)


if __name__ == "__main__":
    sys.exit(S.run())
