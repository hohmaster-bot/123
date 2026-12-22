"""Packages 65 and 66: what stands INSIDE the blocks of the wireframes (tools/ds_wireframes.py), as plain rectangles.

items(block, got, tr) -> [dict(x, y, w, h, kind, text, px, align, lines)] for a plan of wp/ui/layout_spec.py, in window
coordinates; every text wraps inside its own rectangle, so a test can prove that nothing is cut and nothing overlaps
(tests/ui/test_p65b.py). No Qt, no rules: names and numbers come from the facts of the character."""
from wp.ui import layout_need as need
from wp.ui import layout_spec as ls

PX = "\u00d7"


class Box(object):
    """Collects the items of one block."""

    def __init__(self, bid, got, tr):
        self.bid, self.got, self.tr, self.p = bid, got, tr, got["ctx"]
        self.x, self.y, self.w, self.h = got["rects"][bid]
        self.s, self.f, self.out = self.p.s, self.p.facts, []
        self.left, self.right = self.x + self.s["pad"], self.x + self.w - self.s["pad"]

    def width(self, text, px):
        return self.p.measure(str(text), px)

    def add(self, x, y, w, h, kind, text="", px=0, align="left"):
        px = px or self.s["body"]
        n = need.lines(text, px, w, self.p.measure) if text else 0
        self.out.append({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "kind": kind, "text": str(text), "px": px,
                         "align": align, "lines": n})

    def head(self, title, note=""):
        """The title line: the title left, the summary of the block right (section 10.1)."""
        y, s = self.y + self.s["pad"], self.s
        tw = self.width(title, s["label"]) + 4
        self.add(self.left, y, tw, s["head"], "title", title, s["label"])
        if note:
            size = self.width(self.tag(), s["caption"]) + 8
            self.add(self.left + tw + 8, y, self.right - self.left - tw - 16 - size, s["head"], "muted", note,
                     s["caption"])
        return y + s["head"]

    def tag(self):
        return "%d%s%d" % (self.w, PX, self.h)

    def rows(self, items, y, heights, paint, counter=True, bottom=0):
        """A list that scrolls inside when it is longer than its room (section 7): whole rows + a counter (or the count
        already stands in the title line). Returns the lower edge of the list."""
        bottom = bottom or self.y + self.h - self.s["pad"]
        n = need.scroll(heights, bottom - y)
        if n < len(items) and counter:
            n = need.scroll(heights, bottom - y - self.s["line"])
        for it, h in zip(items[:n], heights[:n]):
            paint(it, y, h)
            y += h
        if n < len(items) and counter:
            self.add(self.left, bottom - self.s["line"], self.right - self.left, self.s["line"], "muted",
                     self.tr("layout.scroll", n=n, all=len(items)), self.s["caption"])
            return bottom
        return y


def header(b):
    """Portrait, the name block, the six abilities right after it, the experience bar (takes the rest), the button."""
    s, f, mode, p = b.s, b.f, b.got["stats"], b.p
    y = b.y + s["pad"] // 2
    side = 2 * s["head"]
    b.add(b.left, y, side, side, "cell")
    nx, nw = b.left + side + s["gap"], need.name_width(b.w, p)
    n = need.lines(f["name"], s["label"], nw, p.measure)
    b.add(nx, y, nw, n * s["name_line"], "title", f["name"], s["label"])
    at = y + n * s["name_line"]
    low = need.lines(need.who(p), s["caption"], nw, p.measure) * s["line"]
    b.add(nx, at, nw, low, "muted", need.who(p), s["caption"])
    if b.got["state"] == "header":
        state(b, nx, at + low, s["press"])
    x0, sw = nx + nw + s["gap"], need.stats_width(mode, p)
    stats(b, x0, y, sw, mode)
    sheet = need.sheet_button(p)
    x2, x1 = b.right - sheet, x0 + sw + s["gap"]
    b.add(x2, y + 6, sheet, s["main"], "button", b.tr("layout.sheet_button"), s["body"], "center")
    xp = x2 - s["gap"] - x1
    b.add(x1, y, xp, s["head"], "text", b.tr("layout.xp", have=f["xp"][0], next=f["xp"][1]), s["caption"])
    b.add(x1, y + s["head"], xp, 8, "tube")


def state(b, x, y, h):
    """OT, pain, morale, load: the line under the name, or the bottom strip (one place per window size)."""
    for text, w in zip(need.state_texts(b.p), need.state_widths(b.p)):
        b.add(x, y, w, h, "text", text, b.s["body"])
        x += w + b.s["inner"]


def stats(b, x, y, w, mode):
    s, f, gap = b.s, b.f, b.s["inner"] // 2
    if mode == "numbers":
        b.add(x, y + 8, w, 24, "number", " ".join(str(v) for _a, v, _m in f["abilities"]), s["number"])
        return
    cw, six = need.stat_cell(b.p), mode == "six"
    capw = 0 if six else b.width("\u0421\u0438\u043b", s["caption"])
    for i, (a, v, m) in enumerate(f["abilities"]):
        row, col = (0, i) if six else divmod(i, 3)
        cx = x + col * (cw + capw + gap)
        cy = y + row * (s["head"] + 2)
        b.add(cx, cy, cw if six else capw, 14, "muted", b.tr("stat_short." + a), s["caption"],
              "center" if six else "left")
        b.add(cx + capw, cy + (14 if six else -2), cw, 24, "number", "%d (%+d)" % (v, m), s["number"], "center")


def resources(b):
    s, f, tr = b.s, b.f, b.tr
    y = b.head(tr("layout.block.resources")) + s["inner"] // 2
    for r in need.resource_rows(f, b.p.spec):
        big = r["id"] == "hp"
        px, line = (s["big"], 28) if big else (s["label"], 18)
        cur = "%d / %d" % tuple(f[r["id"]])
        nw = b.width(cur, px) + 4
        b.add(b.left, y, b.right - b.left - nw - 4, line, "text", tr(r["title"]), s["label"])
        b.add(b.right - nw, y, nw, line, "number", cur, px, "right")
        if r["id"] in ("spirit", "rerolls"):                 # a thin flask with the buttons beside it
            thin(b, y + line)
        else:
            b.add(b.left, y + line + 2, b.right - b.left, 20 if big else 14, "tube")
            buttons(b, y + line + 2 + (20 if big else 14) + 4, r["buttons"])
        y += r["height"] + s["inner"]
    hs = [need.pool_height(n, b.w, b.p) for n, _c, _m in f["pools"]]
    group, high = need.account(b.w, b.p)
    low = b.y + b.h - s["pad"] - high
    end = b.rows(f["pools"], y, hs, lambda it, at, h: pool(b, it, at, h), bottom=low)
    account(b, group, min(low, end))


def account(b, group, y):
    """The second group: a line, its title, the plain numbers; the player's own counter is an example (not built)."""
    s = b.s
    b.add(b.left, y + s["inner"] // 2, b.right - b.left, s["sep"], "tube")
    if "account" not in b.got["fold"]:
        b.add(b.left, y + s["sep"] + s["inner"] // 2 + 2, b.right - b.left, s["line"], "muted",
              b.tr(b.p.spec["account"]["title"]), s["caption"])
    for x, gy, w, text, kind in group:
        b.add(b.left + x, y + gy, w, s["press"] - 2, kind, text, s["body"])


def thin(b, y):
    bw = 34
    b.add(b.left, y + 8, b.right - b.left - 2 * bw - 12, 8, "tube")
    b.add(b.right - 2 * bw - 4, y, bw, 24, "button", "\u22121", b.s["body"], "center")
    b.add(b.right - bw, y, bw, 24, "button", "+1", b.s["body"], "center")


def buttons(b, y, keys):
    texts = [b.tr(k) if "." in k else k for k in keys]
    ws = ls.share(b.right - b.left - 4 * (len(texts) - 1),
                  [(b.width(t, b.s["caption"]) + 6, 1) for t in texts])
    x = b.left
    for t, w in zip(texts, ws):
        b.add(x, y, w, b.s["button"], "button", t, b.s["caption"], "center")
        x += w + 4


def pool(b, it, y, h):
    name, cur, top = it
    b.add(b.left, y, b.right - b.left - b.s["pool_tail"], h - b.p.spec["pool_row"] + 18, "text", name, b.s["label"])
    b.add(b.right - 40, y, 40, 18, "number", "%d / %d" % (cur, top), b.s["caption"], "right")
    thin(b, y + h - 28)


def grid(b, title, note, labels, values):
    s = b.s
    y = (switch(b, note) if any(b.bid in ids for ids, _on in b.got["switch"]) else b.head(title, note)) + s["inner"]
    # package 77: the columns of the window share the width by their words (a wide font moves them, it cuts nothing)
    room = b.right - b.left - 2 * s["inner"]
    wide = ls.share(room, [(max(b.width(t, s["caption"]) for t in labels[c::3]) + 2, 1) for c in range(3)])
    for i, (label, value) in enumerate(zip(labels, values)):
        row, col = divmod(i, 3)
        cw = wide[col]
        cx, cy = b.left + sum(wide[:col]) + col * s["inner"], y + row * (s["cell_h"] + s["inner"])
        b.add(cx, cy, cw, s["cell_h"], "cell")
        b.add(cx + 1, cy + 3, cw - 2, 16, "muted", label, s["caption"], "center")
        b.add(cx + 2, cy + 24, cw - 4, 32, "number", value, s["number"], "center")


def switch(b, note):
    """One place for two blocks (the owner, Q466): their names are two buttons, the shown one is pressed."""
    x, y, s = b.left, b.y + b.s["pad"], b.s
    for ids, on in b.got["switch"]:
        for bid in ids:
            text = b.tr("layout.block." + bid)
            w = b.width(text, s["body"]) + 2 * s["inner"]
            b.add(x, y - 2, w, s["press"], "main" if bid == on else "button", text, s["body"], "center")
            x += w + s["sep"]
    if note:
        b.add(x + s["inner"], y, b.right - x - s["inner"], s["head"], "muted", note, s["caption"], "right")
    return y + s["head"]


def ac(b):
    m = b.f["modes"]
    note = b.tr("ac.modes", flat=m["flat_footed"], touch=m["touch"])
    grid(b, b.tr("layout.block.ac"), note, [b.tr(k) for k in b.p.spec["ac_cells"]], b.f["ac"])


def params(b):
    keys = b.p.spec["param_cells"]
    grid(b, b.tr("layout.block.params"), "", [b.tr(k) for k in keys], [b.f["numbers"][k] for k in keys])


def statuses(b):
    s, f = b.s, b.f
    y = b.y + s["pad"]
    head, high = need.status_head(b.w, b.p)
    for x, hy, w, kind, text in head:
        b.add(b.left + x, y + hy, w, s["row"], kind, text, s["label"] if kind == "title" else s["body"],
              "left" if kind == "title" else "center")
    y += high + s["inner"]
    if not f["statuses"]:
        b.add(b.left, y, b.right - b.left, s["empty_row"], "muted", b.tr("layout.status.empty"), s["body"])
        return
    hs = [need.status_height(n, b.w, b.p) for n, _on in f["statuses"]]
    b.rows(f["statuses"], y, hs, lambda it, at, h: status(b, it, at, h), "filters" not in b.got["fold"])


def status(b, it, y, h):
    name, on = it
    b.add(b.left, y, b.right - b.left - b.s["status_tail"], h - 4, "text", need.MARKS[bool(on)] + name,
          b.s["body"])
    b.add(b.right - 70, y, 70, 24, "button", b.tr("layout.status.end" if on else "layout.status.on"), b.s["caption"],
          "center")


def quick(b):
    s, f = b.s, b.f
    cols, rows = need.quick_grid(b.w, b.p)
    fit = max(1, (b.h - 2 * s["pad"] + s["inner"]) // (s["quick"] + s["inner"]))
    for i in range(f["quick"]):
        row, col = divmod(i, cols)
        if row >= min(rows, fit):
            break
        b.add(b.left + col * (s["quick"] + s["inner"]), b.y + s["pad"] + row * (s["quick"] + s["inner"]),
              s["quick"], s["quick"], "cell", str((i + 1) % 10) if i < 10 else "", s["caption"], "center")


def line(b, key, n):
    text = "%s (%d) \u25b8" % (b.tr(key), n)
    b.add(b.left, b.y + 4, b.width(text, b.s["body"]) + 4, 20, "text", text, b.s["body"])


def favorites(b):
    line(b, "layout.block.favorites", len(b.f["favorites"]))


def reminders(b):
    line(b, "layout.block.reminders", b.f["reminders"])


def tabs(b):
    s, tr = b.s, b.tr
    shown, more = need.tab_row(ls.tabs(b.f, b.p.spec), b.w, b.p)
    x, y = b.x + s["frame"], b.y + 2
    row = [(need.tab_width(t, b.p), tr("tab." + t)) for t in shown]
    if more:
        row.append((need.more_width(b.p), tr("layout.block.more") + " \u25be"))
    for w, text in row:
        b.add(x, y, w, s["tab"] - 4, "tab", text, s["body"], "center")
        x += w + s["tab_gap"]
    top = b.y + s["tab"] + 2
    b.add(b.x + 4, top, b.w - 8, b.y + b.h - top - 4, "work")
    if b.p.bp.get("two_tabs"):
        b.add(b.x + b.w // 2, top, 1, b.y + b.h - top - 4, "dash")
        b.add(b.x + b.w // 2 + 12, top + 12, b.w // 2 - 24, 20, "muted", tr("layout.two_tabs"), s["body"])


def actions(b):
    flow, _h = need.action_flow(b.w, b.p)
    for x, y, w, h, kind, text in flow:
        b.add(b.x + x, b.y + y, w, h, {"square": "square", "label": "muted", "main": "main"}.get(kind, "button"), text,
              b.s["body"], "center")


def strip(b):
    state(b, b.left, b.y + 2, b.s["press"])


def hint(b):
    """The first-run line over the bottom edge: gone after "Understood!" (the owner, Q462)."""
    s, bw = b.s, need.hint_button(b.p) - 2 * b.s["pad"] - b.s["gap"]
    b.add(b.left, b.y + 2, b.right - b.left - bw - s["gap"], b.h - 4, "text", b.tr(b.f["hint"]), s["body"])
    b.add(b.right - bw, b.y + (b.h - s["button"]) // 2, bw, s["button"], "button", b.tr("hint.understood"), s["body"],
          "center")


PAINT = {"header": header, "resources": resources, "ac": ac, "params": params, "statuses": statuses, "quick": quick,
         "favorites": favorites, "reminders": reminders, "tabs": tabs, "actions": actions, "hint": hint,
         "strip": strip}


def items(bid, got, tr):
    b = Box(bid, got, tr)
    PAINT[bid](b)
    return b.out
