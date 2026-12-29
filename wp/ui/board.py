"""The board of the main window (package 70, stage 4): the header, the three columns of the body, the hint line and the
bottom strip stand where wp/ui/layout_spec.py puts them for the size of the window, but every size is asked from the REAL
widgets (Block.least_width / least_height / want_height) instead of the estimates of the wireframes.

arrange(width, height): the breakpoint by the logical width (the window width without the program scale); when the widths
do not fit (a big scale, a long word) the next narrower scheme; inside a scheme the squeeze steps of the spec: smaller
gaps, then the secondary things fold. No text and no button ever gets smaller, the blocks scroll inside. Only when even
the last step does not fit does the board get larger than the window (the window scrolls it).
The layout profile says what is hidden, moved, ordered or sized by the player (wp/ui/layout_profile.py); nothing here is
ever written back to it (D31). expand(bid): one block takes the whole body, the header stays."""
import copy
import json

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QScrollArea, QStyle, QStyleOption, QWidget

from wp.app import ui_data
from wp.panels import registry
from wp.ui import skins
from wp.ui import blocks, note_marks
from wp.ui import layout_profile as lp
from wp.ui import layout_spec as ls
from wp.ui.attacks_part import PART, AttacksPart
from wp.ui.header_block import Header
from wp.ui import screen_pick as sp

CLASSIC = "classic"
HEAD = ("identity", "experience_strip")            # the blocks of the header (always in it)
STRIP, HINT = "strip", "hint"
GAP = "space_2"                                    # between the blocks and inside a block (the wireframes: 8 px)
# from 1920 (breakpoint "air") the blocks stand twice as far apart while everything fits (addendum 1 items 6, 10: 16 px)
AIR = {"id": "air", "scale": 2, "fold": []}
EXTRA = {"min_w": 160, "pref_w": 320, "stretch": 1, "grow": 0}        # a panel of the player that the spec does not know


class Area(QScrollArea):
    """What scrolls the board. Package 90: its room changes without the window (a higher menu with the portraits, the line
    of words at the bottom): the board is measured again, or the scroll bars stay until the next press."""

    def __init__(self, win):
        super().__init__()
        self.win = win

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.contentsRect().size() != getattr(self.win, "room", None):
            self.win.adapt_soon()


class LivePlan(ls.Plan):
    """The plan of the spec with the real sizes of the widgets of one board."""

    def __init__(self, board, bp, squeeze, spec, body):
        super().__init__(dict(bp, body=body), squeeze, {"switch_pick": board.pick}, spec, None)
        self.board, self.cache = board, {}
        gap = max(1, int(board.gap * squeeze["scale"]))
        self.s = dict(self.s, gap=gap, outer=gap)
        self.top = gap

    def _of(self, what, bid, w, fn):
        key = (what, bid, w)
        if key not in self.cache:
            self.cache[key] = fn()
        return self.cache[key]

    def there(self, node):
        if isinstance(node, str):
            b = self.board.parts.get(node)
            return b is not None and b.here()
        return bool(self.kids(node)[1])

    def picked(self, node):
        there = [b for b in node["switch"] if self.there(b)]
        want = self.board.pick
        return want if want in there else (there or node["switch"])[0]

    def kids(self, node):
        if not isinstance(node, str) and "switch" in node and not any(self.there(b) for b in node["switch"]):
            return "col", ()
        return super().kids(node)

    def leaf_min_w(self, bid):
        low = self.bp["left"] if bid == "resources" else self.spec["blocks"][bid]["min_w"]
        own = self.board.sizes.get(bid, (0, 0))[0]
        return self._of("min", bid, 0, lambda: max(self.board.parts[bid].least_width(), int(low * self.board.scale), own))

    def leaf_height(self, bid, w):
        if bid == HINT:
            return self.board.hint.heightForWidth(w)
        own = self.board.sizes.get(bid, (0, 0))[1]
        return self._of("least", bid, w, lambda: max(self.board.parts[bid].least_height(w), own))

    def leaf_want(self, bid, w):
        if bid in self.board.sizes:
            return self.leaf_height(bid, w)
        return self._of("want", bid, w, lambda: max(self.board.parts[bid].want_height(w), self.leaf_height(bid, w)))

    def head(self, w):
        h = self.board.header
        got = h.plan(w, self.bp["stats"])
        self.stats, self.state = h.mode, h.state
        if STRIP in self.board.parts:
            self.board.parts[STRIP].set_main(h.state == "strip")
        return got

    def head_min_w(self):
        return self.board.header.least_width()

    def strip(self):
        return self.there(STRIP)


class Board(QWidget):
    screen = sp.OLD                    # package 94: which of the two main screens this is (screen_pick.py)

    def __init__(self, win, hint):
        super().__init__()
        self.setObjectName("central")
        self.win, self.hint = win, hint
        self.pixmap, self.alpha, self.path = None, 0, ""
        self.gap, self.scale, self.level, self.pick, self.expanded, self.done = 8, 1.0, 0, "ac", None, None
        self.squeezed = None
        self.spec = self.make_spec()
        self.header = self.make_header()
        self.header.setParent(self)
        hint.setParent(self)
        self.hint.here = lambda: not hint.isHidden()
        self.parts, self.blocks, self.sizes = {HINT: hint}, {}, {}       # parts: by the spec id; blocks: by the profile id
        self.build()

    def make_spec(self):
        out = copy.deepcopy(ls.SPEC)
        out["squeeze"] = [dict(out["squeeze"][0], **AIR)] + out["squeeze"]
        return out

    def make_header(self):
        return Header()

    # ------------------------------------------------------------ the blocks from the profile
    @staticmethod
    def signature(session):
        return json.dumps([dict(i) for i in session.profile(CLASSIC).get("panels", ())], sort_keys=True)

    def build(self):
        shipped = ui_data.shipped_panels(CLASSIC)
        items = [i for i in lp.merge([dict(i) for i in self.win.session.profile(CLASSIC).get("panels", ())], shipped)
                 if i.get("visible", True) and registry.known(i.get("panel", ""))]
        spec_id = {b["panel"]: sid for sid, b in self.spec["blocks"].items() if b.get("panel")}
        for it in items:
            iid = it.get("id", it.get("panel"))
            b = blocks.make(it["panel"], it, self.win.shell)
            b.attach(self.win)
            self.blocks[iid] = b
            if it["panel"] in HEAD:
                self.header.add(b)
                continue
            sid = spec_id.get(iid, iid)
            self.spec["blocks"].setdefault(sid, dict(EXTRA, title="panel." + it["panel"]))
            self.parts[sid] = b
            b.setParent(self)
        self.attacks = self._attacks_part()
        found = {spec_id.get(k, k): v for k, v in lp.changes([i for i in items if i["panel"] not in HEAD], shipped).items()}
        home = {spec_id[i["id"]]: (i.get("dock"), self.spec["blocks"][spec_id[i["id"]]].get("home_y", lp._y(i)))
                for i in shipped if i["id"] in spec_id}
        self.sizes = {k: v["size"] for k, v in found.items() if v.get("size")}
        rule = self.spec["attacks_part"]
        moved = any("dock" in v or "y" in v for v in found.values()) or any(b in found for b in (rule["after"], rule["of"]))
        if moved:                              # package 80: a screen the player arranged stays as he left it
            self.attacks = None
            self.parts.pop(PART, None)
        self.bodies = {bp["id"]: lp.tree(bp["body"], found, home) for bp in self.spec["breakpoints"]}
        self.header.setVisible(any(h in self.blocks for h in HEAD))

    def _attacks_part(self):
        """Package 80: the part the list of attacks goes into (nothing without the block of actions)."""
        rule = self.spec["attacks_part"]
        combat = self.parts.get(rule["of"])
        if combat is None or not hasattr(combat, "holder"):
            return None
        self.spec["blocks"][PART] = dict(rule["block"])
        part = self.parts[PART] = AttacksPart(combat, rule)
        part.setParent(self)
        return part

    def _body(self, bp, split):
        """The body of a breakpoint; split = the attacks stand under the statuses."""
        body = self.bodies[bp["id"]]
        if not split or self.attacks is None:
            return body
        after = self.spec["attacks_part"]["after"]
        out = {"row": []}
        for col in body["row"]:
            nodes = list(col["col"])
            if after in nodes:
                nodes.insert(nodes.index(after) + 1, PART)
            out["row"].append(dict(col, col=nodes))
        return out

    def set_look(self, gap, scale):
        self.gap, self.scale, self.squeezed = gap, scale, None
        self.header.scale = scale

    def expand(self, bid):
        """bid = a block of the profile or None."""
        self.expanded = next((s for s, b in self.parts.items() if bid is not None and b is self.blocks.get(bid)), None)

    # ------------------------------------------------------------ the rectangles
    def _squeeze(self, level):
        """The gaps and the folded parts of one step of the spec (the sizes of the texts and the buttons stay)."""
        step = self.spec["squeeze"][level]
        gap = max(1, int(self.gap * step["scale"]))
        if (level, gap) == self.squeezed:
            return
        self.squeezed, self.level = (level, gap), level
        self.header.set_gap(min(gap, self.gap))
        for b in self.parts.values():
            if b is not self.hint:
                b.set_gap(min(gap, self.gap))
                b.set_fold(frozenset(step["fold"]), bool(step.get("one_row")))
                if hasattr(b, "set_cell"):     # package 74: the cells of the quick panel, 48 or 40 px
                    b.set_cell(step["quick"])

    def _plans(self, width, height, first):
        """Every plan worth a try, the best first: (level, breakpoint, plan)."""
        rows = self.spec["breakpoints"]
        at = rows.index(ls.breakpoint(int(width / self.scale), self.spec))
        for bp in reversed(rows[:at + 1]):
            for level in range(max(first, 0 if bp.get("air") else 1), len(self.spec["squeeze"])):
                yield level, bp
            first = 0

    def plan(self, width, height, keep=False):
        """keep = only the content changed: start from the step of now (no search from the beginning)."""
        last = None
        for level, bp in self._plans(width, height, self.level if keep else 0):
            self._squeeze(level)
            got = self._try(width, height, level, bp)
            if got["fits"]:
                return got
            if got["fits_w"] or last is None or not last[2]["fits_w"]:
                if last is None or not last[2]["fits_w"] or last[1] is bp:
                    last = (level, bp, got)
            if got["fits_w"] and level == len(self.spec["squeeze"]) - 1:
                break                          # the width fits: a narrower scheme is only higher
        self._squeeze(last[0])
        return self._try(width, height, last[0], last[1])

    def _try(self, width, height, level, bp):
        """One plan of one step of one breakpoint. The attacks leave the block of actions below the width of the rule,
        and above it when five of them would not fit there."""
        rule, part = self.spec["attacks_part"], self.attacks
        squeeze = self.spec["squeeze"][level]
        if self.expanded in self.parts:
            if part is not None:
                part.give_back()
            body = {"row": [{"id": "one", "stretch": 1, "col": [self.expanded]}]}
            return LivePlan(self, bp, squeeze, self.spec, body).run(width, height)
        inside = part is None or bp["from"] >= rule["inside_from"]
        if part is not None:
            part.give_back() if inside else part.take()
        got = LivePlan(self, bp, squeeze, self.spec, self._body(bp, not inside)).run(width, height)
        if part is not None and inside:
            rect = got["rects"].get(rule["of"])
            if rect is not None and not part.fits(rect[2], rect[3], rule["rows"]):
                part.take()
                got = LivePlan(self, bp, squeeze, self.spec, self._body(bp, True)).run(width, height)
        return got

    def arrange(self, width, height, keep=False):
        """Place everything; returns the plan. The board is as large as the window, or as its content needs."""
        got = self.plan(width, height, keep)
        self.done = got
        shown = dict(got["rects"])
        for sid, b in self.parts.items():
            b.setVisible(sid in shown)
        for group, pick in got["switch"]:
            self._switch(group, pick)
        if not got["switch"] and self.expanded not in self.parts:     # package 79: hidden blocks keep their switch,
                                                                      # or the way back measures them without it
            for b in self.parts.values():
                if hasattr(b, "set_switch"):
                    b.set_switch((), "")
        w = max(width, max((x + bw for x, _y, bw, _h in shown.values()), default=0) + got["sizes"]["outer"])
        low = max((y + h for sid, (_x, y, _w, h) in shown.items() if sid not in (STRIP, HINT)), default=0)
        tail = [sid for sid in (HINT, STRIP) if sid in shown]
        need = low + sum(shown[s][3] + got["sizes"]["gap"] for s in tail) + got["sizes"]["outer"]
        h = max(height, need)
        if h > height:                         # the body is higher than the window: the hint and the strip follow it
            y = low + got["sizes"]["gap"]
            for sid in tail:
                x, _y, bw, bh = shown[sid]
                shown[sid] = (x, y, bw, bh)
                y += bh + got["sizes"]["gap"]
        self.setFixedSize(w, h)
        for sid, r in shown.items():
            (self.header if sid == "header" else self.parts[sid]).setGeometry(*r)
        note_marks.place_all(self.win)
        return got

    def _switch(self, group, pick):
        names = tuple((b, self.win.tr(self.spec["blocks"][b]["title"])) for b in group if b in self.parts)
        for b, _t in names:
            self.parts[b].set_switch(names, pick, self.choose)

    def choose(self, bid):
        """The switch "AC | Parameters" of a narrow window."""
        self.pick = bid
        self.win.adapt()

    # ------------------------------------------------------------ what stands where (tests, the layout editor)
    def columns(self):
        """((spec id, ...), ...): the blocks of every column of the last plan, top to bottom."""
        out = []
        for x, w in self.done["columns"]:
            col = [(r[1], r[0], sid) for sid, r in self.done["rects"].items()
                   if sid not in ("header", STRIP, HINT) and x <= r[0] < x + w]
            out.append(tuple(sid for _y, _x, sid in sorted(col)))
        return tuple(out)

    # ------------------------------------------------------------ the background (package 35 P3)
    def set_picture(self, path, alpha):
        if path != self.path:
            pm = QPixmap(path) if path else None
            self.pixmap = pm if pm is not None and not pm.isNull() else None
            self.path = path
        self.alpha = int(alpha)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        opt = QStyleOption()
        opt.initFrom(self)
        self.style().drawPrimitive(QStyle.PE_Widget, opt, p, self)
        if self.pixmap is None and skins.now() is not None:
            skins.now().desk(p, self.rect())
        if self.pixmap is not None:
            scaled = self.pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            p.drawPixmap(0, 0, scaled)
            p.fillRect(self.rect(), QColor(0, 0, 0, self.alpha))
        p.end()
