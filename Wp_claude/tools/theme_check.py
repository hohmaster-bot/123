"""Package 67: the numbers behind the colours of the shipped themes (UI/DESIGN_ADDENDUM_1.md items 1-3, 12, 13).
Prints Markdown tables; writes nothing.
    python Wp_claude/tools/theme_check.py [contrast] [flasks] [vision] [overlay]        (nothing named = all)
contrast: every token pair of theme_schema.json with its ratio and limit; flasks: each resource colour against the empty
part, the outline against the block; vision: the closest pairs of the resource and of the AC layer colours after the
simulation of protanopia, deuteranopia and tritanopia (Machado 2009, CIEDE2000) with the sign that tells them apart;
overlay: the text on the plate of the Lite overlay over black and over white.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from wp.theme import contrast as ct  # noqa: E402
from wp.theme import themes, vision  # noqa: E402

SHOWN = ("dark", "light", "grey_blue")
TOP = 3                                # how many closest pairs of a group are printed


def shipped():
    return [(tid, themes.shipped().find(tid)) for tid in SHOWN]


def table(title, head, rows):
    print("\n### %s\n\n| %s |\n|%s" % (title, " | ".join(head), "---|" * len(head)))
    for r in rows:
        print("| %s |" % " | ".join(str(x) for x in r))


def contrast():
    every = [ct.check_pairs(t, themes.SCHEMA) for _tid, t in shipped()]
    table("Contrast", ("text", "background", "limit") + SHOWN,
          [(a[0], a[1], a[3]) + tuple("%.2f%s" % (x[2], "" if x[4] else " FAILS") for x in (a, b, c))
           for a, b, c in zip(*every)])


def flasks():
    every = [ct.flask_rows(t) for _tid, t in shipped()]
    table("Flasks: the full part against the empty part (the colour / the darkest place of the glass)",
          ("resource",) + SHOWN, [(r[0][0],) + tuple("%.2f / %.2f" % x[1:] for x in r) for r in zip(*every)])
    table("The outline of the flask against the block", SHOWN, [tuple(
        "%.2f" % ct.contrast_ratio(t["colors"]["control_outline"], t["colors"]["surface"]) for _tid, t in shipped())])


def pairs():
    """(theme, group, kind, the pairs) of every check."""
    for tid, t in shipped():
        for group, tokens in vision.GROUPS.items():
            for kind in (vision.NORMAL,) + tuple(vision.KINDS):
                yield tid, group, kind, vision.closest(t, tokens, kind)


def colour_vision():
    signs = vision.marks(themes.SCHEMA)
    table("Colour vision: the closest pairs (CIEDE2000; below %d = easy to mix up)" % vision.CLOSE,
          ("theme", "colours", "vision", "pairs below %d" % vision.CLOSE, "the closest", "without a sign"),
          [(tid, group, kind, sum(p[0] < vision.CLOSE for p in got),
            "; ".join("%s %s - %s %s: %.1f" % (signs[a][1], a, signs[b][1], b, d) for d, a, b in got[:TOP]),
            len(vision.unmarked(got, signs))) for tid, group, kind, got in pairs()])


def overlay():
    table("The plate of the Lite overlay (overlay_opacity): the text over black / over white",
          ("theme", "opacity", "over black", "over white"),
          [(tid, t["overlay_opacity"]) + tuple("%.2f" % v for v in ct.overlay_contrast(t)[1].values())
           for tid, t in shipped()])


PARTS = {"contrast": contrast, "flasks": flasks, "vision": colour_vision, "overlay": overlay}

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for name in sys.argv[1:] or PARTS:
        PARTS[name]()
