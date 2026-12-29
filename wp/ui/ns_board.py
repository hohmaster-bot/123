"""The board of the new main screen (package 94): the same machine as wp/ui/board.py (real widgets measured, the profile of the
player over the spec) with the spec "screen_new" of layout_spec.json: other sizes, other columns and a foot row (the quick cells and
the reminders) under the three columns. The distances are those of the grid: 8 between columns, 6 between blocks of a column; the
block of the attacks is a part of the block of the actions (AttacksPart) and stands under the statuses."""
import copy


from wp.app import ui_data
from wp.panels import registry
from wp.ui import blocks
from wp.ui import layout_profile as lp
from wp.ui import layout_spec as ls
from wp.ui import ns_kit as nk
from wp.ui import ns_second
from wp.ui import screen_pick as sp
from wp.ui.board import CLASSIC, HEAD, Board, LivePlan
from wp.ui.ns_head import NewHeader

ATTACKS, REMINDERS, HOME = "attacks", "reminders", "resources"
TYPES = {"identity": ("wp.ui.ns_head", "NewIdentity"), "experience_strip": ("wp.ui.ns_head", "NewExperience"),
         "resources": ("wp.ui.ns_resources", "NewResources"), "ac_block": ("wp.ui.ns_cells", "NewAc"),
         "parameters": ("wp.ui.ns_cells", "NewParameters"), "statuses": ("wp.ui.ns_statuses", "NewStatuses"),
         "combat": ("wp.ui.ns_combat", "NewCombat"), "tabs": ("wp.ui.ns_tabs", "NewTabs"),
         "quick_access": ("wp.ui.ns_quick", "NewQuick"), "reminders": ("wp.ui.ns_reminders", "NewReminders")}


def spec():
    """The common spec with what the new screen says differently."""
    out, new = copy.deepcopy(ls.SPEC), copy.deepcopy(ls.SPEC["screen_new"])
    for bid, fields in new["blocks"].items():
        out["blocks"][bid] = dict(out["blocks"].get(bid, {}), **fields)
    for key in ("squeeze", "breakpoints", "attacks_part", "px"):
        out[key] = new[key]
    return out


class NewPlan(LivePlan):
    def __init__(self, board, bp, squeeze, spec_, body):
        super().__init__(board, bp, squeeze, spec_, body)
        s = board.scale
        self.s = dict(self.s, gap=nk.px(s, "col_gap"), outer=nk.px(s, "outer_x"))
        self.rows_gap = self.top = nk.px(s, "row_gap")

    def leaf_min_w(self, bid):
        got = super().leaf_min_w(bid)
        if bid == "tabs" and self.bp.get("narrow_tabs"):
            return self.board.parts[bid].least_width()
        if bid == "quick":                         # as wide as the column of the attacks and the actions above it
            return int(self.bp["center"] * self.board.scale)
        if bid == "resources":
            return max(int(self.bp["left"] * self.board.scale), self.board.sizes.get(bid, (0, 0))[0])
        return got

    def min_w(self, node):
        """The middle column and the quick cells under it are exactly as wide as the spec says."""
        got = super().min_w(node)
        if not isinstance(node, str) and node.get("id") == "center":
            return max(got if self.board.moved else 0, int(self.bp["center"] * self.board.scale))
        return got

    def run(self, width, height):
        out = super().run(width, height)
        out["rects"] = {b: self._foot(b, r, out) for b, r in out["rects"].items()}
        return out

    def _foot(self, bid, rect, out):
        return rect


class NewBoard(Board):
    screen = sp.NEW

    def make_spec(self):
        return spec()

    def make_header(self):
        return NewHeader()

    def build(self):
        shipped = ui_data.shipped_panels(CLASSIC, sp.PANELS_NEW)
        own = [dict(i) for i in self.win.session.profile(CLASSIC).get(sp.PANELS_NEW, ()) or ()]
        items = [i for i in lp.merge(own, shipped) if i.get("visible", True) and registry.known(i.get("panel", ""))]
        spec_id = {b["panel"]: sid for sid, b in self.spec["blocks"].items() if b.get("panel")}
        for it in items:
            iid = it.get("id", it.get("panel"))
            b = blocks.make(it["panel"], it, self.win.shell, TYPES)
            b.attach(self.win)
            self.blocks[iid] = b
            if it["panel"] in HEAD:
                self.header.add(b)
                continue
            sid = spec_id.get(iid, iid)
            self.spec["blocks"].setdefault(sid, {"min_w": 160, "pref_w": 320, "stretch": 1, "grow": 0, "title": "panel." + it["panel"]})
            b.setParent(self)
            if sid == REMINDERS and it.get("dock") not in lp.COLUMNS and self.parts.get(HOME) is not None:
                self.parts[HOME].take_reminders(b)         # package 94B V5: they are the last part of the left column
                b.hide()
                continue
            self.parts[sid] = b
        combat = self.parts.get(self.spec["attacks_part"]["of"])
        self.attacks = None
        if combat is not None:
            self.parts[ATTACKS] = combat.attacks_block
            combat.attacks_block.setParent(self)
        found = {spec_id.get(k, k): v for k, v in
                 lp.changes([i for i in items if i["panel"] not in HEAD], shipped, foot=True).items()}
        home = {spec_id[i["id"]]: (i.get("dock"), lp._y(i)) for i in shipped if i["id"] in spec_id}
        self.sizes = {k: v["size"] for k, v in found.items() if v.get("size")}
        self.moved = any("dock" in v for v in found.values())
        self.bodies = {bp["id"]: self._tree(bp, found, home) for bp in self.spec["breakpoints"]}
        self.header.setVisible(any(h in self.blocks for h in HEAD))

    def _tree(self, bp, found, home):
        """The three columns with the changes of the player, the attacks under the statuses, the foot row under everything."""
        body = lp.tree(bp["body"], found, home)
        after = self.spec["attacks_part"]["after"]
        for col in body["row"]:
            if after in col["col"] and ATTACKS in self.parts:
                col["col"].insert(col["col"].index(after) + 1, ATTACKS)
            elif "actions" in col["col"] and after not in lp.leaves(body) and ATTACKS in self.parts:
                col["col"].insert(col["col"].index("actions"), ATTACKS)
        ids = dict(zip(lp.COLUMNS, [n.get("id", "") if not isinstance(n, str) else "" for n in bp["body"]["row"]]))
        for col in body["row"]:
            col["id"] = ids.get(col["id"], col["id"])
        gone = {b for b, c in found.items() if c.get("dock") in lp.COLUMNS}
        foot = [b for b in bp["foot"] if b not in gone and b in self.parts]
        tail = [b for b in bp.get("tail", ()) if b not in gone and b in self.parts]
        next(c for c in body["row"] if c["id"] == "center")["col"].extend(tail)
        return {"col": [body] + ([{"row": foot, "id": "foot"}] if foot else [])}

    # ------------------------------------------------------------ the rectangles
    def _squeeze(self, level):
        step = self.spec["squeeze"][level]
        if (level, self.scale) == self.squeezed:
            return
        self.squeezed, self.level = (level, self.scale), level
        tight = "cells" in step["fold"]
        self.header.set_scale(self.scale)
        for sid, b in self.parts.items():
            if b is not self.hint:
                if hasattr(b, "set_scale"):
                    b.set_scale(self.scale, tight)
                else:
                    b.set_gap(nk.px(self.scale, "pad_x"))

    def _plans(self, width, height, first):
        rows = self.spec["breakpoints"]
        at = rows.index(ls.breakpoint(int(width / self.scale), self.spec))
        for bp in reversed(rows[:at + 1]):
            for level in range(first, len(self.spec["squeeze"])):
                yield level, bp
            first = 0

    def _try(self, width, height, level, bp):
        squeeze = self.spec["squeeze"][level]
        tabs = self.parts.get("tabs")
        if tabs is not None:
            tabs.set_narrow(bool(bp.get("narrow_tabs")) and self.expanded != "tabs")
        if self.expanded in self.parts:
            body = {"row": [{"id": "one", "stretch": 1, "col": [self.expanded]}]}
        else:
            body = self.bodies[bp["id"]]
        got = NewPlan(self, bp, squeeze, self.spec, body).run(width, height)
        if self.expanded not in self.parts:
            got["rects"] = ns_second.split(self, got["rects"], width)
        return got

    def arrange(self, width, height, keep=False):
        got = super().arrange(width, height, keep)
        for b in self.parts.values():
            done = getattr(b, "arranged", None)
            if done is not None:
                done()
        if getattr(self.win, "creatures", None) is not None:
            self.win.creatures.fit()
        return got
