"""Package 66, part A (the owner's answers of 2026-12-15, UI/DESIGN_DECISIONS_2026-12-15.md): the layout spec of the
Fullscreen mode after the corrections. Four data cases (tools/demo_characters.py), no Qt needed for the arithmetic.
- "More" exists only when the tabs do not fit; from 1920 every tab stands in the row;
- the six abilities stand right after the name block; OT, pain, morale and load under the name, the strip only when the
  header has no room (one place, never both, never an empty strip);
- the Parameters show the speed, the load stands in the state line; the morale is the final scale;
- the resource column: the combat resources with the rerolls, then the group of plain numbers;
- the action squares: as many as the maximum, they wrap;
- 1024-1365: three columns, AC or Parameters by a switch, the tabs not smaller than the old block at 1366;
- the statuses take the height they need, the free height goes to the tabs on a wide window.
Run: python Wp_claude/tests/ui/test_p66a.py"""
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
from wp.app.session import Session  # noqa: E402
from wp.commands import action_cmds, dispatch, reaction_cmds  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Status  # noqa: E402
from wp.ui import layout_facts, layout_need as need, layout_spec as ls  # noqa: E402

try:
    import ds_wireframes  # noqa: E402
    MEASURE = ds_wireframes.measure
    ds_wireframes.app()
except ImportError:                    # without PySide6: the estimate of the spec
    MEASURE = need.estimate

S = Suite("test_p66a")
TMP = tempfile.mkdtemp(prefix="wp_p66a_")
SIZES = ((1024, 700), (1280, 720), (1366, 768), (1920, 1080), (2560, 1440))
WIDTHS = tuple(range(1024, 2701, 7)) + (1365, 1366, 1919, 1920, 2559, 2560)
OLD_BLOCK, OLD_WORK = (434, 442), (426, 410)     # the old tab block and its working area at 1366 x 768 (package 66 A6)
SCROLL = i18n.t("layout.scroll", "ru", n="#", all="").split("#")[0]   # "shown ..." of a list that scrolls
FULL = 14                                        # the tabs of the program


def tr(key, **params):
    return i18n.t(key, "ru", **params)


def facts_of(cid, ch, hint=False):
    s = Session(os.path.join(TMP, cid, "characters"), os.path.join(TMP, cid, "settings"))
    s.character = ch
    if not hint:
        s.settings("hint_dismiss", hint_id=layout_facts.HINT)
    return dict(layout_facts.facts(s), tr=tr)


CHARS = {cid: make() for cid, make in demo.CASES}
FACTS = {cid: facts_of(cid, ch) for cid, ch in CHARS.items()}
NEW = facts_of("new", CHARS["warrior"], hint=True)


def big(text, px):
    """A measure of a much larger text: the header gets too narrow for the state line."""
    return MEASURE(text, px) * 3 // 2


def items(bid, got):
    return ds_inner.items(bid, got, tr)


def texts(bid, got):
    return [it["text"] for it in items(bid, got)]


SOME = [(cid, w, h, ls.plan(w, h, f, MEASURE)) for cid, f in FACTS.items() for w, h in SIZES]


@S.case("more-only-when-needed", "package 66 A1: the row holds every tab when the sum of their widths fits and then "
        "there is no \"More\"; else the row and \"More\" together hold each tab once, in the order", [])
def _():
    out = []
    for cid, f in FACTS.items():
        for w in WIDTHS:
            got = ls.plan(w, 768, f, MEASURE)
            ids, s = ls.tabs(f), got["sizes"]
            room = got["rects"]["tabs"][2] - 2 * s["frame"]
            total = sum(MEASURE(tr("tab." + t), s["body"]) + 2 * s["tab_pad"] for t in ids) + s["tab_gap"] * (len(ids) - 1)
            row, more = need.tab_row(ids, got["rects"]["tabs"][2], got["ctx"])
            drawn = [it["text"] for it in items("tabs", got) if it["kind"] == "tab"]
            want = [tr("tab." + t) for t in row] + ([tr("layout.block.more") + " \u25be"] if more else [])
            if row + more != ids or (total <= room) != (not more) or drawn != want:
                out.append((cid, w, len(more)))
    return out


@S.case("every-tab-from-1920", "package 66 A1: at 1920 and 2560 every tab shows (14; the fighter without spells 13)",
        {("clementine", 1920): FULL, ("warrior", 1920): FULL - 1, ("clementine", 2560): FULL, ("heavy", 1920): FULL})
def _():
    out = {}
    for cid, w, h, got in SOME:
        if (cid, w) in (("clementine", 1920), ("warrior", 1920), ("clementine", 2560), ("heavy", 1920)):
            out[cid, w] = len([it for it in items("tabs", got) if it["kind"] == "tab"])
    return out


@S.case("abilities-after-the-name", "package 66 A2: the abilities begin right after the name block (one gap), and the "
        "experience bar begins right after them: no hole in the header at any width", [])
def _():
    out = []
    for cid, f in FACTS.items():
        for w in WIDTHS:
            got = ls.plan(w, 768, f, MEASURE)
            p, gap = got["ctx"], got["sizes"]["gap"]
            its = items("header", got)
            name = next(it for it in its if it["text"] == f["name"])
            stats = [it for it in its if it["kind"] == "number"]
            bar = next(it for it in its if it["kind"] == "tube")
            sx = min(it["x"] for it in stats)
            if sx - (name["x"] + name["w"]) != gap or bar["x"] - sx - need.stats_width(got["stats"], p) != gap:
                out.append((cid, w))
    return out


@S.case("state-line-one-place", "package 66 A2: OT, pain, morale and load stand under the name and there is no strip "
        "(every width, every case); with a much larger text at 1024 they go to the strip and the header has none: "
        "one place, never both", ([], True, ["", "strip"], 4, 0))
def _():
    bad = []
    for cid, f in FACTS.items():
        for w in WIDTHS:
            got = ls.plan(w, 768, f, MEASURE)
            line = need.state_texts(got["ctx"])
            if "strip" in got["rects"] or [t for t in texts("header", got) if t in line] != list(line):
                bad.append((cid, w))
    got = ls.plan(1024, 1080, FACTS["heavy"], big)
    line = need.state_texts(got["ctx"])
    strip = [t for t in texts("strip", got) if t in line] if "strip" in got["rects"] else []
    return (bad, got["state"] == "strip", ["", "strip" if "strip" in got["rects"] else "none"], len(strip),
            len([t for t in texts("header", got) if t in line]))


@S.case("final-morale", "package 66 A2: the morale element shows the FINAL scale (typed 1 + the effect \"count morale 2 "
        "higher\" = 3); pain stands right before it", ["%s 0" % tr("number.pain"), "%s +3" % tr("number.morale")])
def _():
    ch = dispatch(CHARS["warrior"], "start_combat").state
    ch = dispatch(ch, "set_morale", value=1).state
    ch = dispatch(ch, "add_entry", collection="statuses", record=Status("mood", sid="mood", effects=(
        Effect("morale_scale", 2),))).state
    line = texts("header", ls.plan(1366, 768, facts_of("mood", ch), MEASURE))
    at = line.index("%s 0" % tr("number.pain"))
    return line[at:at + 2]


@S.case("speed-not-load", "package 66 A3: the Parameters show the final speed (20 of Klementin) and not the load; the "
        "load stands in the state line", (True, False, "20", True))
def _():
    got = ls.plan(1366, 768, FACTS["clementine"], MEASURE)
    its = items("params", got)
    names = [it["text"] for it in its]
    speed = names[names.index(tr("number.speed")) + 1]
    return (tr("number.speed") in names, any(t.startswith(tr("number.load")) for t in names), speed,
            any(t.startswith(tr("number.load")) for t in texts("header", got)))


@S.case("two-groups", "package 66 A4 (Q464, Q461): the combat resources first, a line, then comfort, training, attention "
        "and one example of an own counter, all below the pools; the rerolls are a resource row only where the character "
        "has one (heavy 1 / 1)", ([], ["heavy"], "1 / 1", True))
def _():
    bad, have = [], []
    for cid, w, h, got in SOME:
        f, its = FACTS[cid], items("resources", got)
        want = ["%s (%d)" % (tr("resource." + k), f["account"][k]) for k in ("comfort", "training", "attention")]
        low = [it for it in its if it["text"] in want]
        example = [it for it in its if it["kind"] == "example"]
        upper = [it for it in its if it["kind"] in ("button", "number")]
        if [it["text"] for it in low] != want or len(example) != 1 or min(it["y"] for it in low) < max(
                it["y"] + it["h"] for it in upper):
            bad.append((cid, w))
        if any(it["text"] == tr("layout.res.rerolls") for it in its) and cid not in have:
            have.append(cid)
    got = ls.plan(1366, 768, FACTS["heavy"], MEASURE)
    names = texts("resources", got)
    rows = [r["id"] for r in ls.SPEC["resource_rows"]]
    return bad, have, names[names.index(tr("layout.res.rerolls")) + 1], "comfort" not in rows


@S.case("squares", "package 66 A5, RULES/combat.md: the squares are as many as the maximum (3 and 1; the swift one 3 + 2 = "
        "5 and 1 + 2 = 3), all inside the panel at every size", ({"clementine": (3, 1), "warrior": (3, 1),
                                                                 "heavy": (3, 1), "swift": (5, 3)}, [], True))
def _():
    rule = {cid: (action_cmds.actions_max(ch), reaction_cmds.reactions_max(ch)) for cid, ch in CHARS.items()}
    bad, rows = [], set()
    for cid, w, h, got in SOME:
        x, y, bw, bh = got["rects"]["actions"]
        sq = [it for it in items("actions", got) if it["kind"] == "square"]
        out = [it for it in sq if it["x"] + it["w"] > x + bw or it["y"] + it["h"] > y + bh]
        if len(sq) != sum(rule[cid]) or out:
            bad.append((cid, w, len(sq)))
        if cid == "swift" and w == 1024:
            rows = {it["y"] for it in sq}
    return rule, bad, len(rows) > 1        # 5 + 3 squares of a 320 px panel stand in more than one line


@S.case("small-window", "package 66 A6 (Q466): at 1024x700 and 1280x720 AC or the Parameters (never both), the switch "
        "names both, switching moves nothing; the tabs stand top right and are not smaller than the old block 434x442 "
        "with the working area 426x410", [])
def _():
    out = []
    for cid, f in FACTS.items():
        for w, h in SIZES[:2]:
            a = ls.plan(w, h, dict(f, switch_pick="ac"), MEASURE)
            b = ls.plan(w, h, dict(f, switch_pick="params"), MEASURE)
            ra, rb = dict(a["rects"]), dict(b["rects"])
            one = ("ac" in ra) != ("params" in ra) and "params" in rb and "ac" not in rb
            same = ra.pop("ac", 1) == rb.pop("params", 2) and ra == rb
            titles = {tr("layout.block.ac"), tr("layout.block.params")} <= set(texts("ac", a))
            x, y, tw, th = ra["tabs"]
            work = next(it for it in items("tabs", a) if it["kind"] == "work")
            right = x + tw == w - a["sizes"]["outer"] and y == min(r[1] for k, r in ra.items() if k != "header")
            big_enough = tw >= OLD_BLOCK[0] and th >= OLD_BLOCK[1] and work["w"] >= OLD_WORK[0] and work["h"] >= OLD_WORK[1]
            if not (one and same and titles and right and big_enough and len(a["columns"]) == 3 and a["fits"]):
                out.append((cid, w, one, same, titles, right, (tw, th)))
    return out


@S.case("wide-side-by-side", "package 66 answer 9: from 1366 AC and the Parameters stand side by side, no switch", [])
def _():
    return [(cid, w) for cid, w, h, got in SOME if w >= 1366 and not (
        got["rects"]["ac"][1] == got["rects"]["params"][1] and not got["switch"])]


@S.case("free-height", "package 66 A7: the statuses are never higher than their rows need; from 1920 the tabs take the "
        "whole height of the column (969 of 1080 for Klementin), no status is scrolled there", ([], [969, 969], []))
def _():
    high, hidden = [], []
    for cid, w, h, got in SOME:
        r = got["rects"]["statuses"]
        if r[3] > need.wanted("statuses", r[2], got["ctx"]):
            high.append((cid, w))
        if cid == "clementine" and w >= 1920 and any(t.startswith(SCROLL) for t in texts("statuses", got)):
            hidden.append(w)
    tabs = [ls.plan(1920, 1080, FACTS["clementine"], MEASURE)["rects"]["tabs"][3]]
    body = ls.plan(1920, 1080, FACTS["clementine"], MEASURE)["body"][1]
    return high, tabs + [body], hidden


@S.case("removed-and-added", "package 66 A8: no \"Navyki\" list button and no experience journal button on any picture, "
        "the rare actions stand under one button; the menu line names the Rules menu", (set(), True, True))
def _():
    gone = ("\u041d\u0430\u0432\u044b\u043a\u0438 \u25be",
            "\u0416\u0443\u0440\u043d\u0430\u043b \u043e\u043f\u044b\u0442\u0430")
    seen, rare = set(), True
    for cid, w, h, got in SOME:
        every = [t for bid in got["rects"] for t in texts(bid, got)]
        seen |= {t for t in every if t in gone}
        rare = rare and every.count(tr("layout.act.rare")) == 1
    return seen, rare, "menu.rules" in ls.SPEC["menu"]


@S.case("hint-line", "package 66 (Q462): the first-run line with its button stands at the bottom edge, over the strip "
        "when there is one, and is gone after the button", (True, True, False, True))
def _():
    got = ls.plan(1280, 720, NEW, MEASURE)
    x, y, w, h = got["rects"]["hint"]
    low = y + h == 720 - got["sizes"]["outer"]
    both = ls.plan(1024, 1080, dict(FACTS["heavy"], hint="hint.first_run"), big)["rects"]
    return (low, tr("hint.understood") in texts("hint", got),
            "hint" in ls.plan(1280, 720, FACTS["warrior"], MEASURE)["rects"],
            "strip" in both and both["hint"][1] + both["hint"][3] <= both["strip"][1])


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
