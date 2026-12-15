"""Package 65: what stands INSIDE the blocks of the wireframes (tools/ds_wireframes.py), as plain rectangles.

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

    def rows(self, items, y, heights, paint, counter=True):
        """A list that scrolls inside when it is longer than its room (section 7): whole rows + a counter (or the count
        already stands in the title line)."""
        bottom = self.y + self.h - self.s["pad"]
        n = need.scroll(heights, bottom - y)
        if n < len(items) and counter:
            n = need.scroll(heights, bottom - y - self.s["line"])
        for it, h in zip(items[:n], heights[:n]):
            paint(it, y, h)
            y += h
        if n < len(items) and counter:
            self.add(self.left, bottom - self.s["line"], self.right - self.left, self.s["line"], "muted",
                     self.tr("layout.scroll", n=n, all=len(items)), self.s["caption"])
        return n


def header(b):
    s, f, mode = b.s, b.f, b.got["stats"]
    y, p = b.y + s["pad"] // 2, b.p
    side = 2 * s["head"]
    b.add(b.left, y, side, side, "cell")
    sheet = b.width(b.tr("layout.sheet_button"), s["body"]) + 2 * s["pad"]
    sw, xp = need.stats_width(mode, p), s["xp_w"]
    x2 = b.right - sheet
    b.add(x2, y + 6, sheet, s["main"], "button", b.tr("layout.sheet_button"), s["body"], "center")
    x1 = x2 - s["gap"] - xp
    b.add(x1, y, xp, s["head"], "text", b.tr("layout.xp", have=f["xp"][0], next=f["xp"][1]), s["caption"])
    b.add(x1, y + s["head"], xp, 8, "tube")
    x0 = x1 - s["gap"] - sw
    stats(b, x0, y, sw, mode)
    nx = b.left + side + s["gap"]
    nw = x0 - s["gap"] - nx
    n = need.lines(f["name"], s["label"], nw, p.measure)
    b.add(nx, y, nw, n * s["name_line"], "title", f["name"], s["label"])
    who = " \u00b7 ".join(x for x in (f["class"], "%s %s" % (b.tr("layout.level_word"), f["level"]), f["race"]) if x)
    b.add(nx, y + n * s["name_line"], nw, s["line"], "muted", who, s["caption"])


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
        if r["id"] in ("spirit", "comfort"):                 # a thin flask with the buttons beside it
            thin(b, y + line)
        else:
            b.add(b.left, y + line + 2, b.right - b.left, 20 if big else 14, "tube")
            buttons(b, y + line + 2 + (20 if big else 14) + 4, r["buttons"])
        y += r["height"] + s["inner"]
    hs = [need.pool_height(n, b.w, b.p) for n, _c, _m in f["pools"]]
    b.rows(f["pools"], y, hs, lambda it, at, h: pool(b, it, at, h))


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
    y = b.head(title, note) + s["inner"]
    cw = (b.right - b.left - 2 * s["inner"]) // 3
    for i, (label, value) in enumerate(zip(labels, values)):
        row, col = divmod(i, 3)
        cx, cy = b.left + col * (cw + s["inner"]), y + row * (s["cell_h"] + s["inner"])
        b.add(cx, cy, cw, s["cell_h"], "cell")
        b.add(cx + 1, cy + 3, cw - 2, 16, "muted", label, s["caption"], "center")
        b.add(cx + 2, cy + 24, cw - 4, 32, "number", value, s["number"], "center")


def ac(b):
    m = b.f["modes"]
    note = b.tr("ac.modes", flat=m["flat_footed"], touch=m["touch"])
    grid(b, b.tr("layout.block.ac"), note, [b.tr(k) for k in b.p.spec["ac_cells"]], b.f["ac"])


def params(b):
    keys = b.p.spec["param_cells"]
    grid(b, b.tr("layout.block.params"), "", [b.tr(k) for k in keys], [b.f["numbers"][k] for k in keys])


def statuses(b):
    s, f, tr = b.s, b.f, b.tr
    x, y = b.left, b.y + s["pad"]
    if b.got["fold"]:              # principle 3: the filters become one button, the secondary blocks become counters
        texts = [tr("layout.status.short", n=len(f["statuses"])), "+"]
        texts += ["%s %d" % (tr("layout.short." + k), n) for k, n in (
            ("favorites", len(f["favorites"])), ("reminders", f["reminders"])) if n]
    else:
        title = tr("layout.block.statuses")
        tw = b.width(title, s["label"]) + 8
        b.add(x, y, tw, s["row"], "title", title, s["label"])
        x += tw + s["inner"]
        texts = [tr(k) for k in b.p.spec["status_filters"]]
    for t in texts:
        w = max(24, b.width(t, s["body"]) + 2 * s["inner"])
        b.add(x, y, w, s["row"], "button", t, s["body"], "center")
        x += w + 4
    y += s["row"] + s["inner"]
    if not f["statuses"]:
        b.add(b.left, y, b.right - b.left, 24, "muted", tr("layout.status.empty"), s["body"])
        return
    hs = [need.status_height(n, b.w, b.p) for n, _on in f["statuses"]]
    b.rows(f["statuses"], y, hs, lambda it, at, h: status(b, it, at, h), not b.got["fold"])


def status(b, it, y, h):
    name, on = it
    b.add(b.left, y, b.right - b.left - b.s["status_tail"], h - 4, "text", ("\u25cf " if on else "\u25cb ") + name,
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
    pinned, more = ls.tabs(b.f, b.p.spec)
    x, y = b.x + 4, b.y + 2
    mw = b.width(tr("layout.block.more") + " \u25be", s["body"]) + 2 * s["inner"]
    for t in pinned:
        w = b.width(tr("tab." + t), s["body"]) + 2 * s["inner"]
        if x + w > b.x + b.w - mw - 8:
            break
        b.add(x, y, w, s["tab"] - 4, "tab", tr("tab." + t), s["body"], "center")
        x += w + 4
    b.add(x, y, mw, s["tab"] - 4, "tab", tr("layout.block.more") + " \u25be", s["body"], "center")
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
    s, keys = b.s, b.p.spec["strip_cells"]
    w = (b.w - 2 * s["pad"] - 100) // len(keys)
    for i, k in enumerate(keys):
        b.add(b.left + i * w, b.y + 4, w - 8, s["row"] - 8, "text", "%s %s" % (b.tr(k), b.f["numbers"][k]), s["body"])


PAINT = {"header": header, "resources": resources, "ac": ac, "params": params, "statuses": statuses, "quick": quick,
         "favorites": favorites, "reminders": reminders, "tabs": tabs, "actions": actions, "strip": strip}


def items(bid, got, tr):
    b = Box(bid, got, tr)
    PAINT[bid](b)
    return b.out
