"""Package 65: the rectangles of the two other views for the wireframes (tools/ds_wireframes.py): the character sheet
(UI/DESIGN_SYSTEM.md section 8) and the Lite overlay (section 9). Data: "sheet" and "lite" of
wp/ui/data/layout_spec.json + the facts of the character; an empty section is not there. No Qt."""
from wp.ui import layout_need as need
from wp.ui.layout_spec import SPEC

WINDOW = 1024                   # the sheet picture is as wide as the smallest window
LITE_WINDOW = (1366, 768)


def item(x, y, w, h, kind, text="", px=13, align="left", **more):
    return dict({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "kind": kind, "text": text, "px": px,
                 "align": align}, **more)


# ------------------------------------------------------------------ the character sheet
def sections(facts, spec=SPEC):
    """The sections this character has, with their number of text lines."""
    out = []
    for sec in spec["sheet"]["sections"]:
        if sec.get("show") and not facts.get(sec["show"]):
            continue
        n = sec.get("lines", 0) + int(facts.get(sec.get("count", ""), 0)) + int(facts.get(sec.get("extra", ""), 0))
        out.append((sec, n))
    return tuple(out)


def sheet_width(window, spec=SPEC):
    """The page: 760 to 900 px, in the middle of the window."""
    sh = spec["sheet"]
    return max(sh["min_w"], min(sh["pref_w"], window - 2 * sh["gap"]))


def sheet(facts, tr, measure, window=WINDOW, spec=SPEC):
    """(items, width, height): one long page, two sub-columns, the full-width sections above and below."""
    sh, out = spec["sheet"], []
    w = sheet_width(window, spec)
    x0, gap = (window - w) // 2, sh["gap"]
    half = (w - gap) // 2
    y = {"left": gap, "right": gap}
    for sec, n in sections(facts, spec):
        col = sec["col"]
        if col == "full":
            top, x, sw = max(y.values()), x0, w
        else:
            top, x, sw = y[col], x0 + (half + gap if col == "right" else 0), half
        title = facts["name"] if sec["id"] == "title" else tr(sec["title"])
        extra = sh["line"] * (need.lines(title, 14, sw - 2 * sh["pad"] - 90, measure) - 1)
        cols = sec.get("names", 1)                 # lists of names stand in two columns of the full width
        h = sh["head"] + extra + (n + cols - 1) // cols * sh["line"] + sh["pad"]
        out.append(item(x, top, sw, h, "panel", name=tr(sec["title"]) if sec["id"] == "title" else ""))
        out.append(item(x + sh["pad"], top + 4, sw - 2 * sh["pad"] - 90, sh["head"] + extra - 4, "title", title, 14))
        for i in range(n):
            cw = (sw - 2 * sh["pad"]) // cols
            out.append(item(x + sh["pad"] + i % cols * cw, top + sh["head"] + extra + i // cols * sh["line"] + 6,
                            cw * 3 // 5, 8, "tube"))
        end = top + h + gap
        y = {"left": end, "right": end} if col == "full" else dict(y, **{col: end})
    return out, window, max(y.values())


# ------------------------------------------------------------------ the Lite overlay
def lite(facts, tr, measure, spec=SPEC):
    """(items, width, height): the folded pill and the default panels on the owner's screen."""
    lt, out = spec["lite"], []
    pad, gap, b = lt["pad"], lt["gap"], lt["button"]
    w, h = LITE_WINDOW
    pill = lt["pill"]
    text = " \u00b7 ".join("%s %d/%d" % ((tr("resource." + k),) + facts[k]) for k in ("hp", "balance"))
    name_w = min(measure(facts["name"], lt["number"]), 260)
    pw = max(pill["w"], name_w + measure(text, lt["number"]) + 4 * pad)
    ph = pill["h"] + 20 * (need.lines(facts["name"], lt["number"], name_w, measure) - 1)
    out.append(item(16, 16, pw, ph, "panel", name=tr(pill["title"])))
    out.append(item(16 + pad, 16, name_w + 4, ph, "title", facts["name"], lt["number"]))
    out.append(item(16 + pad + name_w + 2 * pad, 16, pw - name_w - 4 * pad, ph, "number", text, lt["number"]))
    y = 16 + ph + 40
    for panel in lt["panels"]:
        if panel.get("show") and not facts.get(panel["show"]):
            continue
        x, top = (16, y) if panel["id"] != "quick" else panel["pos"]
        inner, ih = PANELS[panel["id"]](facts, tr, measure, x + pad, top + pad, panel["w"] - 2 * pad, lt)
        out.append(item(x, top, panel["w"], ih + 2 * pad + 18, "panel", name=tr(panel["title"])))
        out += inner
        if panel["id"] != "quick":
            y = top + ih + 2 * pad + 18 + gap * 2
    return out, w, h


def life(f, tr, measure, x, y, w, lt):
    out, top = [], y
    n = need.lines(f["name"], lt["number"], w, measure)
    out.append(item(x, y, w, 22 * n, "title", f["name"], lt["number"]))
    y += 22 * n + 2
    for key, px in (("hp", lt["hp"]), ("balance", lt["number"])) + ((("mana", lt["number"]),) if f["mana_max"] else ()):
        out.append(item(x, y, w // 2, 26, "text", tr("resource." + key), lt["caption"]))
        out.append(item(x + w // 2, y, w - w // 2, 26, "number", "%d / %d" % tuple(f[key]), px, "right"))
        out.append(item(x, y + 26, w, 6, "tube"))
        y += 38
    half = (w - lt["gap"]) // 2
    out.append(item(x, y, half, lt["button"], "main", tr("layout.lite.damage"), 13, "center"))
    out.append(item(x + half + lt["gap"], y, half, lt["button"], "main", tr("layout.lite.heal"), 13, "center"))
    return out, y + lt["button"] - top


def fight(f, tr, measure, x, y, w, lt):
    out = [item(x, y, w, 24, "title", tr("layout.lite.round", n=1), lt["number"])]
    at = x
    for i in range(f["actions"] + f["reactions"]):
        at += 12 if i == f["actions"] else 0
        out.append(item(at, y + 30, 28, 28, "square"))
        at += 32
    out.append(item(x, y + 66, w, lt["button"], "button", tr("combat.zero"), 13, "center"))
    return out, 66 + lt["button"]


def statuses(f, tr, measure, x, y, w, lt):
    out, top = [], y
    rows = [n for n, on in f["statuses"] if on] or [n for n, _on in f["statuses"]][:1]
    room = LITE_WINDOW[1] - y - 60
    for i, name in enumerate(rows):
        h = 4 + 18 * need.lines(name, 14, w - 40, measure)
        if y + h - top > room:
            out.append(item(x, y, w, 18, "muted", tr("layout.scroll", n=i, all=len(rows)), lt["caption"]))
            y += 18
            break
        out.append(item(x, y, w - 40, h, "text", name, 14))
        y += h
    return out, y - top


def quick(f, tr, measure, x, y, w, lt):
    cols = max(1, (w + 8) // 56)
    out = [item(x + i % cols * 56, y + i // cols * 56, 48, 48, "cell", str((i + 1) % 10), lt["caption"], "center")
           for i in range(f["quick"])]
    return out, (f["quick"] + cols - 1) // cols * 56 - 8


PANELS = {"life": life, "fight": fight, "statuses": statuses, "quick": quick}
