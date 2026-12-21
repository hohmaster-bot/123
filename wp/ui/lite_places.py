"""Where the plates of a Lite page stand while the player has not moved them (package 76 B). Plain arithmetic, no Qt.

flow(plates, wide, tall, left, top, gap, keep) -> {kind: (x, y, width, height)}: the panels of the page in their order, one under
another; when the next one does not fit in the height it stands in a new column to the right; without room for a column it goes
where most is left and the plates of that column get lower (their lists scroll). keep = (x, y, right) of the quick access panel at
the bottom, or None: a column over it ends above it.
A plate = (kind, width, height, the least height)."""
from typing import NamedTuple


class Plate(NamedTuple):
    kind: str
    w: int
    h: int
    low: int


class _Column:
    def __init__(self, x):
        self.x, self.plates = x, []

    def width(self, more=0):
        return max([p.w for p in self.plates] + [more])

    def used(self, gap, more=()):
        return sum(p.h + gap for p in self.plates + list(more)) - gap


def flow(plates, wide, tall, left, top, gap, keep=None):
    def room(col, more=0):
        over = keep is not None and col.x < keep[2] and col.x + col.width(more) > keep[0]
        return (min(tall, keep[1] - gap) if over else tall) - top

    def fits(col, p):
        return col.used(gap, (p,)) <= room(col, p.w)

    def tight(col, p):
        """How much is missing when everything in the column is as low as it can be."""
        return sum(q.low + gap for q in col.plates + [p]) - room(col, p.w)

    columns = [_Column(left)]
    for p in plates:
        now = columns[-1]
        x = now.x + now.width() + gap
        if not now.plates or fits(now, p):
            now.plates.append(p)
        elif x + p.w <= wide:
            columns.append(_Column(x))
            columns[-1].plates.append(p)
        else:
            some = [c for c in columns if p.w <= c.width() or c is now]
            free = [c for c in some if fits(c, p)]
            (free[0] if free else min(some, key=lambda c: tight(c, p))).plates.append(p)
    out = {}
    for col in columns:
        over, high = col.used(gap) - room(col), {p.kind: p.h for p in col.plates}
        for p in sorted(col.plates, key=lambda p: p.low - p.h):        # the one with most to give first
            cut = max(0, min(over, p.h - p.low))
            high[p.kind], over = p.h - cut, over - cut
        y = top
        for p in col.plates:
            out[p.kind] = (col.x, y, p.w, high[p.kind])
            y += high[p.kind] + gap
    return out
