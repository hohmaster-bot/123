"""Package 65, stage 1, with the owner's answers of package 66 (UI/DESIGN_SYSTEM.md sections 6, 7, 10.7, 16): the layout SPEC of the Fullscreen mode
(wp/ui/layout_spec.py, layout_need.py, layout_facts.py, wp/ui/data/layout_spec.json) - no Qt needed. Four data cases
(tools/demo_characters.py): Klementin, a warrior without magic, a heavy character (12 pools, 17 statuses, long names),
a warrior with 5 actions and 3 reactions. Checked on every window width from 1024 to 2700 and on five sizes:
- no horizontal scroll: the least widths of the visible columns fit the window;
- no empty stripe between the columns wider than space_6 (24 px);
- the abilities of the header: 6 in a row, 3 + 3 or numbers only, never 5 + 1;
- every inventory control that goes to the main window has a block in the spec;
- an empty section is not there (no mana, no spells, no pools), nothing of the heavy character is cut;
- the spec is NOT wired into the window (stage 4).
Run: python Wp_claude/tests/ui/test_p65b.py"""
import glob
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

import demo_characters as demo  # noqa: E402
import ds_inner  # noqa: E402
import ds_pages  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui import layout_facts, layout_need as need, layout_spec as ls  # noqa: E402

try:
    import ds_wireframes  # noqa: E402
    MEASURE = ds_wireframes.measure
    ds_wireframes.app()
except ImportError:                    # without PySide6: the estimate of the spec
    MEASURE = need.estimate

S = Suite("test_p65b")
TMP = tempfile.mkdtemp(prefix="wp_p65b_")
SIZES = ((1024, 700), (1280, 720), (1366, 768), (1920, 1080), (2560, 1440))
# "issledovanie zaklinaniy", the ability of the book
RESEARCH = ("\u0438\u0441\u0441\u043b\u0435\u0434\u043e\u0432\u0430\u043d\u0438\u0435 "
            "\u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u0439")
WIDTHS = tuple(range(1024, 2701, 3)) + (1365, 1366, 1919, 1920, 2559, 2560)


def tr(key, **params):
    return i18n.t(key, "ru", **params)


def _facts(cid, make):
    s = Session(os.path.join(TMP, cid, "characters"), os.path.join(TMP, cid, "settings"))
    s.character = make()
    return dict(layout_facts.facts(s), tr=tr)


FACTS = {cid: _facts(cid, make) for cid, make in demo.CASES}


def plans(sizes):
    return [(cid, w, h, ls.plan(w, h, f, MEASURE)) for cid, f in FACTS.items() for w, h in sizes]


ALL = plans([(w, 700 if w < 1366 else 768) for w in WIDTHS])
SOME = plans(SIZES)


@S.case("columns", "section 7 with the owner's Q466: 1024-1365 three columns (left 240), 1366-1919 three (260), from 1920 three (280); the "
        "right "
        "column gets twice the centre from 1920 when nobody is at the minimum (2560)",
        [(3, 240), (3, 240), (3, 260), (3, 260), (3, 280), (3, 280), (3, 280), True])
def _():
    out = []
    for w in (1024, 1365, 1366, 1919, 1920, 2559, 2560):
        cols = ls.plan(w, 1080, FACTS["clementine"])["columns"]
        out.append((len(cols), cols[0][1]))
    cols = ls.plan(2560, 1440, FACTS["clementine"])["columns"]
    return out + [abs(cols[2][1] - 2 * cols[1][1]) <= 2]


@S.case("no-horizontal-scroll", "section 7: the least widths of the visible columns fit EVERY width from 1024 (with "
        "the "
        "window edges), and no block reaches outside the window", [])
def _():
    out = []
    for cid, w, h, got in ALL:
        outer = got["sizes"]["outer"]
        if got["min_w"] + 2 * outer > w or max(x + bw for x, _y, bw, _h in got["rects"].values()) > w - outer:
            out.append((cid, w))
    return out


@S.case("no-wide-gap", "section 16 point 6: no empty stripe wider than space_6 = 24 px between the columns or at the "
        "window edges, and the column is filled by its blocks (every width, the four characters); package 74: only the free height "
        "above the quick panel, which stands at the bottom, is empty", [])
def _():
    out = []
    for cid, w, h, got in ALL + SOME:
        if ls.widest_gap(got) > 24:
            out.append((cid, w, "columns"))
        y0, bh = got["body"]
        for y in range(y0 + 1, y0 + bh, 40):                  # a line of the window: the empty stripes on it
            row = sorted((x, x + bw) for x, ry, bw, rh in list(got["rects"].values()) + [got["free"][b] for b in got["free"] if b == "quick"]
                         if ry <= y < ry + rh + got["sizes"]["gap"])
            edges = [0] + [e for pair in row for e in pair] + [w]
            if row and max(edges[i + 1] - edges[i] for i in range(0, len(edges), 2)) > 24:
                out.append((cid, w, y))
                break
    return out


@S.case("abilities-never-5-1", "section 10.7: the six abilities stand 6 in a row or 3 + 3, or numbers only when narrow "
        "(1024-1365); the cells of one picture row: 6, 3 and 3, never 5 and 1", (set(), {"numbers"}, {(6,)}))
def _():
    bad, narrow, wide = set(), set(), set()
    for cid, w, h, got in ALL:
        cells = [it for it in ds_inner.items("header", got, tr) if it["text"].endswith(")") and it["kind"] == "number"]
        rows = {}
        for it in cells:
            rows[it["y"]] = rows.get(it["y"], 0) + 1
        shape = tuple(rows[y] for y in sorted(rows))
        if shape not in ((), (6,), (3, 3)):
            bad.add((cid, w, shape))
        (narrow if w < 1366 else wide).add(got["stats"] if w < 1366 else shape)
    return bad, narrow, wide


@S.case("three-plus-three", "section 10.7: when six in a row does not fit, the header takes 3 + 3 (a header of 900 px)",
        ("six", "three", "numbers"))
def _():
    ctx = ls.plan(1366, 768, FACTS["clementine"])["ctx"]
    six = need.header_fixed(ctx) + need.stats_width("six", ctx)
    three = need.header_fixed(ctx) + need.stats_width("three", ctx)
    return tuple(need.header_plan(w, ctx)[0] for w in (six, six - 1, three - 1))


@S.case("inventory-has-a-block", "section 15 stage 1: every control of UI/inventory.json whose target is the main "
        "window "
        "has a block in the spec; every block of the spec has a Russian and an English title", ([], []))
def _():
    ui = os.path.join(HERE, "..", "..", "UI")
    with open(os.path.join(ui, "inventory.json"), encoding="utf-8") as f:
        controls = json.load(f)["controls"]
    with open(os.path.join(ui, "inventory_rules.json"), encoding="utf-8") as f:
        main = json.load(f)["main_window"]
    blocks = ls.SPEC["blocks"]
    missing = sorted({c["target"] for c in controls if c["target"] in main and c["target"] not in blocks}
                     | (set(main) - set(blocks)))
    titles = [b for b in blocks for lang in ("ru", "en") if i18n.raw(blocks[b]["title"], lang) in (None, "")]
    return missing, titles


@S.case("empty-is-hidden", "principles 4 and 10: the warrior has no mana, spirit and pool rows, no Spells tab, no "
        "favourites "
        "and no reminders block; Klementin has the mana row and the Spells tab; the rows come from the data",
        (["hp", "balance"], False, False, ["hp", "balance", "spirit", "mana"], True, 2, 12))
def _():
    w, c, h = FACTS["warrior"], FACTS["clementine"], FACTS["heavy"]
    rects = ls.plan(1920, 1080, w)["rects"]
    return ([r["id"] for r in need.resource_rows(w, ls.SPEC)], "spells" in ls.tabs(w),
            "favorites" in rects or "reminders" in rects, [r["id"] for r in need.resource_rows(c, ls.SPEC)],
            "spells" in ls.tabs(c), len(c["pools"]), len(h["pools"]))


def _rows_of(it, measure):
    """The lines of a wrapped text, counted here by itself (not by the code under test)."""
    rows = [""]
    for word in it["text"].split(" "):
        joined = (rows[-1] + " " + word).strip()
        if measure(joined, it["px"]) <= it["w"] or not rows[-1]:
            rows[-1] = joined
        else:
            rows.append(word)
    return len(rows)


@S.case("nothing-cut", "section 16: on the five sizes every text stands whole in its own place (wrapped, not cut), "
        "every "
        "item is inside its block, two items of a block never overlap; the heavy names too", [])
def _():
    return cut(SOME, MEASURE)


@S.case("wide-font", "package 77: the cells of the AC and of the parameters hold their words with a font 12 % wider (DejaVu Sans of Linux)", [])
def _():
    def wider(text, px):
        return int(MEASURE(text, px) * 1.12)
    out = [(cid, w, h, ls.plan(w, h, f, wider)) for cid, f in FACTS.items() for w, h in SIZES]
    return cut(out, wider, ("ac", "params"))


def cut(cases, measure, only=()):
    out = []
    for cid, w, h, got in cases:
        for bid, (x, y, bw, bh) in got["rects"].items():
            its = ds_inner.items(bid, got, tr) if not only or bid in only else []
            for it in its:
                line = {14: 19, 12: 14, 13: 16}.get(it["px"], it["px"])
                if it["text"] and (_rows_of(it, measure) * line > it["h"] + 4 or max(
                        measure(t, it["px"]) for t in it["text"].split()) > it["w"] + 1):
                    out.append((cid, w, bid, "cut", it["text"]))
                if it["x"] < x or it["y"] < y or it["x"] + it["w"] > x + bw or it["y"] + it["h"] > y + bh:
                    out.append((cid, w, bid, "outside", it["text"] or it["kind"]))
            boxes = [i for i in its if i["kind"] in ("button", "main", "tab", "square", "title", "number")]
            for n, a in enumerate(boxes):
                for b in boxes[n + 1:]:
                    if (a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"]
                            and b["y"] < a["y"] + a["h"]):
                        out.append((cid, w, bid, "overlap", a["text"], b["text"]))
    return out


@S.case("fits-and-order", "section 7: the five sizes fit in height with a working area of the tabs of at least 112 "
        "px; at 1024 (Q466) the middle column goes AC, statuses, actions, the right one tabs, quick access; blocks "
        "never overlap", ([], ["ac", "statuses", "actions"], ["tabs", "quick"], []))
def _():
    bad = [(cid, w) for cid, w, h, got in SOME if not got["fits"] or got["rects"]["tabs"][3] < 32 + 112]
    r = ls.plan(1024, 700, FACTS["heavy"])["rects"]
    cols = [sorted(ids, key=lambda b: r[b][1]) if len({r[b][0] for b in ids}) == 1 else "apart"
            for ids in (("actions", "statuses", "ac"), ("quick", "tabs"))]
    cross = []
    for cid, w, h, got in ALL + SOME:
        rs = sorted(got["rects"].items())
        for n, (a, (ax, ay, aw, ah)) in enumerate(rs):
            for b, (bx, by, bw, bh) in rs[n + 1:]:
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                    cross.append((cid, w, a, b))
    return bad, cols[0], cols[1], cross


@S.case("squeeze-order", "principle 3: short of height the gaps shrink first, then the secondary blocks fold into "
        "counters; the press targets never go below 24 px; what folds goes one after another (the heavy character at "
        "1024x700 with the first-run line: the last step)",
        (["normal", "gaps", "more", "last"], True, True, "normal", "last"))
def _():
    steps = [q["id"] for q in ls.SPEC["squeeze"]]
    small = [ls.sizes(q)[k] for q in ls.SPEC["squeeze"] for k in ("row", "button", "quick", "square", "main")]
    folds = [set(q["fold"]) for q in ls.SPEC["squeeze"]]
    return (steps, min(small) >= 24, all(a <= b for a, b in zip(folds, folds[1:])), ls.plan(1366, 768, FACTS["heavy"])["squeeze"],
            ls.plan(1024, 700, FACTS["heavy"])["squeeze"])


@S.case("sheet-and-lite", "sections 8 and 9: the sheet page is 760-900 px wide, the warrior has no empty section on it "
        "(no racials, no class abilities); the Lite of the warrior has no statuses panel and no mana",
        ([760, 808, 900, 900], True, ["fight", "life", "quick"], False, True))
def _():
    widths = [ds_pages.sheet_width(w) for w in (760, 840, 1024, 2560)]
    w, c = FACTS["warrior"], FACTS["clementine"]
    ids = {s["id"] for s, _n in ds_pages.sections(w)}
    empty = not ids & {"racials", "class_abilities", "quirks", "drives", "special_attacks"}

    def names(f):
        its = ds_pages.lite(f, tr, need.estimate)[0]
        return {i["name"] for i in its if i["kind"] == "panel"}, {i["text"] for i in its}
    panels, texts = names(w)
    shown = sorted(p["id"] for p in ls.SPEC["lite"]["panels"] if tr(p["title"]) in panels)
    return widths, empty, shown, tr("resource.mana") in texts, tr("resource.mana") in names(c)[1]


@S.case("bond-staff", "package 65 L4 (the owner's sheet: the bond item is the staff): Klementin has the staff "
        "ability and its pool, no book ability and no pool or ability of the book", (["volsh_bond_staff"], 2, []))
def _():
    ch = demo.clementine()
    bonds = sorted({f.fid.rstrip("_123") for f in ch.feats if f.fid.startswith("volsh_bond")})   # the bond + its parts
    book = [x for x in [p.name for p in ch.pools] + [f.title for f in ch.feats] if RESEARCH in x.lower()]
    return bonds, len(ch.pools), book


@S.case("no-names", "principle 10: the spec and its code name no character, class, race or module", [])
def _():
    words = ("clement", "klement", "volsh", "ragmal",
             "\u043a\u043b\u0435\u043c\u0435\u043d\u0442",
             "\u0440\u0430\u0433\u043c\u0430\u043b",
             "\u0432\u043e\u043b\u0448\u0435\u0431",
             "ranniag", "sample_fighter")
    out = []
    for path in glob.glob(os.path.join(ROOT, "wp", "ui", "layout_[nfs]*.py")) + [ls.PATH]:
        with open(path, encoding="utf-8") as f:
            text = f.read().lower()
        out += [(os.path.basename(path), x) for x in words if x in text]
    return out


@S.case("wired", "package 70 E (instead of 'not wired' of package 65): the window is built by the board, and the board reads "
        "the spec", (True, True))
def _():
    def text(name):
        with open(os.path.join(ROOT, "wp", "ui", name), encoding="utf-8") as f:
            return f.read()
    return "sp.board(self)" in text("window.py") and "Board(" in text("screen_pick.py"), "ls.SPEC" in text("board.py") and "ls.Plan" in text("board.py")


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
