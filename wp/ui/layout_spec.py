"""The layout spec of the new Fullscreen mode (packages 65 and 66, UI/DESIGN_SYSTEM.md sections 6, 7 with the owner's
changes in UI/DESIGN_DECISIONS_2026-12-15.md): pure data + arithmetic.

The numbers live in wp/ui/data/layout_spec.json: per block the title (an i18n key), the minimal and preferred width, the
stretch, the order and the visibility rule; the breakpoints of section 7; the sizes of section 12.3. This module answers
"which blocks, where, how big" for ANY window size and ANY character (facts of wp/ui/layout_facts.py). No Qt here.

Package 70 (stage 4): the main window is built from it. wp/ui/board.py takes Plan with its own measuring: the leaf_*
methods, head() and there() ask the real widgets there; the wireframe tool (tools/ds_wireframes.py) keeps the estimates
of wp/ui/layout_need.py.

plan(width, height, facts) -> {"breakpoint", "squeeze", "rects": {block: (x, y, w, h)}, "columns": ((x, w), ...),
"stats": the form of the abilities, "state": "header" or "strip" (where OT, pain, morale and load stand), "switch":
((block ids, the shown one), ...), "fits": bool, "ctx": the plan itself for wp/ui/layout_need.py}. When the working area of the tabs would get lower than
its minimum, the plan squeezes in the order of principle 3: the gaps first, then the secondary things fold into
counters ("squeeze" in the data)."""
import io
import json
import os

from wp.ui import layout_need as need

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "layout_spec.json")


def load(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


SPEC = load()


def blocks(spec=SPEC):
    """The block ids in their order."""
    return tuple(sorted(spec["blocks"], key=lambda b: spec["blocks"][b]["order"]))


def breakpoint(width, spec=SPEC):
    """The row of the breakpoint table for a window width (a narrower window = the first row)."""
    rows = spec["breakpoints"]
    for b in rows:
        if width >= b["from"] and (b["to"] is None or width <= b["to"]):
            return b
    return rows[0]


def shown(bid, facts, squeeze=None, spec=SPEC):
    """Is the block there for this character? An empty one is not (principles 4 and 10); a folded one is a counter."""
    rule = spec["blocks"][bid].get("show")
    if rule and not facts.get(rule):
        return False
    return not (squeeze and bid in squeeze["fold"])


def tabs(facts, spec=SPEC):
    """The tabs of a character in their order: a tab without data (no spells) is not there. How many stand in the row
    and how many under "More" is a question of the width (layout_need.tab_row)."""
    return tuple(t for t in spec["tab_order"] if t not in spec["tab_show"] or facts.get(spec["tab_show"][t]))


def sizes(squeeze, spec=SPEC):
    """The sizes under one squeeze step: the empty space and the list rows shrink (section 11, density), never below
    the press target of 24 px; the numbers and the buttons of a combat action keep their size."""
    s = dict(spec["sizes"])
    for k in ("gap", "pad", "inner"):
        s[k] = int(s[k] * squeeze["scale"])
    s["quick"], s["row"] = squeeze["quick"], squeeze["row"]
    return s


def share(total, parts):
    """Widths or heights of neighbours: parts = ((minimum, stretch), ...); the free space goes by the stretch, nobody
    gets less than the minimum. The sum is exactly total when somebody stretches."""
    out = [p[0] for p in parts]
    live = [i for i, p in enumerate(parts) if p[1] > 0]
    while live:
        free = total - sum(out[i] for i in range(len(parts)) if i not in live)
        weight = sum(parts[i][1] for i in live)
        low = [i for i in live if free * parts[i][1] / weight < parts[i][0]]
        if not low:
            rest = free
            for n, i in enumerate(live):
                out[i] = rest if n == len(live) - 1 else int(free * parts[i][1] / weight)
                rest -= out[i]
            return out
        live = [i for i in live if i not in low]
    return out


def column(room, parts):
    """The heights of a column: parts = ((least, wanted, grow rank), ...). Everybody gets the least, then the lists up
    to what they want (from the top), then the rest goes to the highest rank; without a rank to the last one."""
    out = [p[0] for p in parts]
    free = max(0, room - sum(out))
    for i, (least, want, _rank) in enumerate(parts):
        more = min(free, max(0, want - least))
        out[i], free = out[i] + more, free - more
    top = max(p[2] for p in parts)
    live = [i for i, p in enumerate(parts) if p[2] == top] if top else [len(parts) - 1]
    for n, i in enumerate(live):
        out[i] += free // len(live) + (free % len(live) if n == len(live) - 1 else 0)
    return out


class Plan(object):
    def __init__(self, bp, squeeze, facts, spec, measure):
        self.bp, self.squeeze, self.facts, self.spec, self.measure = bp, squeeze, facts, spec, measure
        self.s = sizes(squeeze, spec)
        self.rows_gap = None                 # package 94: another distance between the blocks of a column
        self.rects, self.columns, self.switches = {}, [], []
        self.free = {}                       # {block standing low: the empty rect above it}
        self.stats = self.state = ""
        self.top = self.s["menu"]              # the wireframe draws the menu bar too; the window has its own

    # ---------------------------------------------------------------- what a block needs (the window measures widgets)
    def leaf_min_w(self, bid):
        return self.bp["left"] if bid == "resources" else max(self.spec["blocks"][bid]["min_w"], need.min_width(bid, self))

    def leaf_height(self, bid, w):
        return need.height(bid, w, self)

    def leaf_want(self, bid, w):
        return need.wanted(bid, w, self)

    def head(self, w):
        """The height of the header at this width; picks the form of the abilities and the place of the state line."""
        self.stats, self.state = need.header_plan(w, self)
        return need.height("header", w, self)

    def head_min_w(self):
        return need.min_width("header", self)

    def strip(self):
        """Is the bottom strip there? Only when the header has no room for the state line."""
        return self.state == "strip"

    # ---------------------------------------------------------------- the tree
    def kids(self, node):
        """(direction, children that are shown) of a node; a block has no children."""
        if isinstance(node, str):
            return "", ()
        if "switch" in node:                   # one place for two blocks: the picked one is drawn
            return "col", (self.picked(node),)
        way = "row" if "row" in node else "col"
        return way, tuple(k for k in node[way] if self.there(k))

    def picked(self, node):
        want = self.facts.get("switch_pick")
        return want if want in node["switch"] else node["switch"][0]

    def there(self, node):
        if isinstance(node, str):
            return shown(node, self.facts, self.squeeze, self.spec)
        return bool(self.kids(node)[1])

    def between(self):
        return self.s["gap"] if self.rows_gap is None else self.rows_gap

    def min_w(self, node):
        way, kids = self.kids(node)
        if not way:
            return self.leaf_min_w(node)
        ws = [self.min_w(k) for k in kids]
        return sum(ws) + self.s["gap"] * (len(ws) - 1) if way == "row" else max(ws)

    def stretch(self, node):
        if isinstance(node, str):
            return self.spec["blocks"][node]["stretch"]
        return node.get("stretch", 1)

    def widths(self, kids, w):
        free = w - self.s["gap"] * (len(kids) - 1)
        return share(free, [(self.min_w(k), self.stretch(k)) for k in kids])

    def height(self, node, w):
        """The height a node needs at this width (the minimum: growing nodes take the rest)."""
        way, kids = self.kids(node)
        if not way:
            return self.leaf_height(node, w)
        if way == "row":
            return max(self.height(k, kw) for k, kw in zip(kids, self.widths(kids, w)))
        return sum(self.height(k, w) for k in kids) + self.between() * (len(kids) - 1)

    def want(self, node, w):
        """The height at which nothing of the node scrolls (a list block: all its rows)."""
        if isinstance(node, str):
            return self.leaf_want(node, w)
        way, kids = self.kids(node)
        if way == "row":
            return max(self.want(k, kw) for k, kw in zip(kids, self.widths(kids, w)))
        return sum(self.want(k, w) for k in kids) + self.between() * (len(kids) - 1)

    def grow(self, node):
        way, kids = self.kids(node)
        if not way:
            return self.spec["blocks"][node].get("grow", 0)
        return max(self.grow(k) for k in kids)

    def put(self, node, x, y, w, h):
        way, kids = self.kids(node)
        if not way:
            if self.spec["blocks"][node].get("low"):     # package 74: the free height stays above it
                own = min(h, self.want(node, w))
                self.free[node] = (x, y, w, h - own)
                y, h = y + h - own, own
            self.rects[node] = (x, y, w, h)
            return
        if "switch" in node:
            self.switches.append((tuple(node["switch"]), kids[0]))
        if way == "row":
            for k, kw in zip(kids, self.widths(kids, w)):
                self.put(k, x, y, kw, h)
                x += kw + self.s["gap"]
            return
        hs = column(h - self.between() * (len(kids) - 1),
                    [(self.height(k, w), self.want(k, w), self.grow(k)) for k in kids])
        for k, kh in zip(kids, hs):
            self.put(k, x, y, w, kh)
            y += kh + self.between()

    def run(self, width, height):
        s, body = self.s, self.bp["body"]
        x, w = s["outer"], width - 2 * s["outer"]
        head, top = self.head(w), self.top
        self.rects["header"] = (x, top, w, head)
        y = top + head + self.between()
        low = height - s["outer"]
        for bid in ("strip", "hint"):           # from the bottom up; the strip only when the header has no room
            if self.strip() if bid == "strip" else self.there(bid):
                bh = self.leaf_height(bid, w)
                self.rects[bid] = (x, low - bh, w, bh)
                low -= bh + s["gap"]
        h = low - y
        kids = self.kids(body)[1]
        at = x
        for kw in self.widths(kids, w):
            self.columns.append((at, kw))
            at += kw + s["gap"]
        self.put(body, x, y, w, h)
        fits_w = self.min_w(body) <= w and self.head_min_w() <= w
        return {"breakpoint": self.bp["id"], "squeeze": self.squeeze["id"], "rects": self.rects, "free": self.free, "sizes": s,
                "columns": tuple(self.columns), "width": width, "height": height, "fold": tuple(self.squeeze["fold"]),
                "stats": self.stats, "state": self.state, "switch": tuple(self.switches), "fits_w": fits_w,
                "fits": fits_w and self.height(body, w) <= h,
                "min_w": self.min_w(body), "body": (y, h), "ctx": self}


def plan(width, height, facts, measure=need.estimate, spec=SPEC):
    """The rectangles of every shown block at a window size for one character."""
    bp, out = breakpoint(width, spec), None
    for squeeze in spec["squeeze"]:
        out = Plan(bp, squeeze, facts, spec, measure).run(width, height)
        if out["fits"]:
            break
    return out


def widest_gap(got):
    """The widest empty horizontal stripe between the window edges and the columns, in px."""
    edges = [0]
    for x, w in got["columns"]:
        edges += [x, x + w]
    edges.append(got["width"])
    return max(edges[i + 1] - edges[i] for i in range(0, len(edges), 2))
