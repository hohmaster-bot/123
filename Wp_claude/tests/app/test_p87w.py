"""Package 87B B-1.8: the geometry of the wheel of the attacks without a window: 424 px across, every part inside its ring and
apart from the others, 1-8 cells, 70-150 %; the pages; what is under the mouse in each part.
Run: python Wp_claude/tests/app/test_p87w.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import strike_wheel as sw  # noqa: E402

S = Suite("test_p87w")
SCALES = (0.7, 1.0, 1.25, 1.5)


def cell(hit="+5", hurts=True, boosts=()):
    return sw.Cell(("special", "x"), "Peak", hit, hurts, {}, tuple(boosts))


ONLY = sw.Boost("scout", "Scout", "+1d8")
MORE = sw.Boost("enemy", "Enemy", "+2", "+9")


def every():
    for scale in SCALES:
        for n in range(1, 9):
            d = sw.Disc(scale, n)
            for i in range(n):
                yield d, i


def middle_of(span, far):
    return sw.polar(far, sum(span) / 2)


@S.case("size", "at 100 % 424 px across: 58, 62-128, 128-168, 172-212", (424, 58, 62, 128, 168, 172))
def _():
    d = sw.Disc(1.0, 8)
    return 2 * d.reach, d.mid, d.inner, d.big, d.halves, d.ring


@S.case("parts", "the middle of every part of every cell is that part", [])
def _():
    bad = []
    for d, i in every():
        found = tuple(cell(boosts=(ONLY, MORE)) for _n in range(d.count))
        big = sw.at(*sw.polar((d.inner + d.big) / 2, i * d.step), d, found, None, None)
        if tuple(big) != (sw.CELL, i, sw.BOTH, -1):
            bad.append(("big", d.count, i))
        for part, span in sw.half_spans(d, i, found[i]).items():
            got = sw.at(*middle_of(span, (d.big + d.halves) / 2), d, found, None, None)
            if tuple(got) != (sw.CELL, i, part, -1):
                bad.append((part, d.count, i, tuple(got)))
        for (k, part), span in zip(sw.ring_parts(found[i]), sw.ring_spans(d, i, found[i])):
            got = sw.at(*middle_of(span, (d.ring + d.reach) / 2), d, found, i, None)
            if tuple(got) != (sw.RING, i, part, k):
                bad.append(("ring", part, d.count, i, tuple(got)))
    return bad[:3]


@S.case("ring", "only what a boost changes: the damage alone = one part; both = three; none = no ring; never more than a circle",
        (((0, "hurt"),), ((0, "hit"), (0, "both"), (0, "hurt")), (), True))
def _():
    d = sw.Disc(1.0, 8)
    many = cell(boosts=(MORE,) * 5)
    whole = sum(b - a for a, b in sw.ring_spans(d, 0, many))
    return sw.ring_parts(cell(boosts=(ONLY,))), sw.ring_parts(cell(boosts=(MORE,))), sw.ring_parts(cell()), whole <= 360.001


@S.case("one part", "without a damage or without a roll the part that is left is as wide as the cell",
        ({"hit": (-22.5, 22.5)}, {"hurt": (-22.5, 22.5)}))
def _():
    d = sw.Disc(1.0, 8)
    return sw.half_spans(d, 0, cell(hurts=False)), sw.half_spans(d, 0, cell(hit=""))


@S.case("middle", "the T: below both, above left the attack, above right the damage; one of them alone takes the whole top",
        ("both", "hit", "hurt", "hurt", "both"))
def _():
    d = sw.Disc(1.0, 8)
    out = [sw.at(x, y, d, (cell(),), None, cell()).part for x, y in ((0, 25), (-20, -35), (20, -35))]
    out.append(sw.at(-20, -35, d, (cell(),), None, cell(hit="")).part)
    return tuple(out) + (sw.at(0, 0, d, (cell(),), None, cell()).part,)


@S.case("held", "over the ring the cell stays held although its boosts are wider than it; beside them nothing is lit", (0, ""))
def _():
    d, found = sw.Disc(1.0, 8), tuple(cell(boosts=(MORE,)) for _n in range(8))
    a, b = sw.ring_spans(d, 0, found[0])[-1]
    return (sw.at(*sw.polar(190, b - 1), d, found, 0, None).cell, sw.at(*sw.polar(230, 0), d, found, 0, None).zone)


@S.case("pages", "8 on a page without a turn; 9 = 7 + 'more 2', 2 + 'to the first'; every attack once",
        ([8], [8, 3], ["2", "0"], True))
def _():
    many = tuple(sw.Cell(("special", str(n)), str(n)) for n in range(20))
    nine = sw.pages(many[:9])
    names = [c.name for p in sw.pages(many) for c in p if c.key[0] != sw.MORE]
    return ([len(p) for p in sw.pages(many[:8])], [len(p) for p in nine], [p[-1].key[1] for p in nine],
            names == [str(n) for n in range(20)])


if __name__ == "__main__":
    sys.exit(S.run())
