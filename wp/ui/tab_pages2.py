"""The heavy content tabs (package 35 P4): Inventory (package 52: wp/ui/tab_gear.py), Training, Skills, Feats, Catalogs (wp/ui/tab_pages.py has the
common Page and the module rules). Inventory: items, weight, worn / in hands, the load; Equip / Take off
(equip_item / unequip_item). Training: training points, level, base slots, reactions, comfort, attention and the item
qualifications (buy_item_qualification). Skills: name, tier, ranks, bonus; +1 rank (buy_skill_rank). Feats: the
character's feats with charges and cooldown; a star makes one a favourite (set_favorite). Catalogs: wp/ui/tab_catalogs.py
(package 40).
"""
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout
from shiboken6 import isValid

from wp.app import ui_data
from wp.ui import components as cp
from wp.ui import params_logic as pl
from wp.ui import roll_copy as rc
from wp.ui import tab_logic as tl
from wp.ui.flow_layout import fill_width, fit_columns
from wp.ui.tab_pages import Page

NEWLINE = "\n"


# package 52: the Inventory tab moved to wp/ui/tab_gear.py (with the Doll and Base tabs)
from wp.ui.tab_gear import InventoryPage  # noqa: E402,F401


class SkillsPage(Page):
    TAB = "skills"
    COLS = ("name", "tier", "ranks", "bonus", "copy")
    ACTIONS = ("rank_up", "sources")
    EDITABLE = True                    # package 42 P2: the skill form (tier, ranks by hand, flags; editor mode)
    REMOVABLE = True                   # package 58 (GP24): Remove a skill (editor mode, remove_taken)
    BONUS_COL = 3

    def target(self):
        row = self.selected()
        return None if row is None else ("skills", row[0])

    def removable(self):
        return self.target()

    def show_data(self, tr, s):
        rows = tl.skill_rows(s.view("skills"))
        self.summary.setText(tr("tabs_page.skills.summary", tp=s.view("training")["training"], n=len(rows)))
        self._drop_copies()
        self.fill(rows, [(tl.skill_name(tr, name), tl.label(tr, "tier." + tier, tier), ranks, pl.signed(bonus), "")
                         for name, tier, ranks, bonus in rows])
        self._copies(tr, [name for name, *_rest in rows])
        for r, (name, _tier, _ranks, _bonus) in enumerate(rows):     # package 58 (GP24): the sources on hover
            self.table.item(r, self.BONUS_COL).setToolTip(self.sources_tip(tr, s, name))
        if "sources" in self.buttons:
            self.buttons["sources"].setToolTip(tr("tabs_page.skills.sources_hint"))

    def _drop_copies(self):
        """The buttons of the rows before are gone from sight at once, not only when Qt deletes them."""
        for b in getattr(self, "copy_buttons", {}).values():
            if isValid(b):
                b.hide()
        for r in range(self.table.rowCount()):
            self.table.removeCellWidget(r, self.COLS.index("copy"))
        self.copy_buttons = {}

    def _copies(self, tr, names):
        """Package 79b E: every skill row has the copy sign and the right mouse button."""
        win = self.block.win
        if win is None:
            return
        self.copy_buttons = {}
        for r, name in enumerate(names):
            def do(sid=name):
                return rc.copy_check(win, "skill:" + sid, tl.skill_name(win.tr, sid))
            self.copy_buttons[name] = rc.button(win, do)
            self.table.setCellWidget(r, self.COLS.index("copy"), self.copy_buttons[name])
        fit_columns(self.table)
        fill_width(self.table)
        rc.context(win, self.table.viewport(), (("roll.copy", self.copy_selected),))
        self.table.viewport().number_of = lambda: "" if self.selected() is None else "skill:" + self.selected()[0]

    def copy_selected(self):
        row = self.selected()
        if row is None:
            return None
        return rc.copy_check(self.block.win, "skill:" + row[0], tl.skill_name(self.block.win.tr, row[0]))

    def sources_tip(self, tr, s, name):
        """"Ranks +1, Intelligence +2, advanced +3, <record> +1": every part of the bonus with its source."""
        from wp.ui.sources_dialog import row_label
        v = s.view("sources", number="skill:" + name)
        parts = [tr("tabs_page.skills.source_part", name=row_label(tr, s, r["name"]), value=pl.signed(r["value"]))
                 for r in v["rows"] if r["value"] and r["counted"]]
        return tr("tabs_page.skills.sources_tip", total=pl.signed(v["total"]), parts=", ".join(parts) or "0")

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        if key == "sources":               # package 58 (GP24): the Sources window of the skill bonus
            from wp.ui.sources_dialog import open_sources
            return None if self.block.win is None else open_sources(self.block.win, "skill:" + row[0])
        return self.run("buy_skill_rank", name=row[0])


class FeatsPage(Page):
    TAB = "feats"
    COLS = ("name", "charges", "cooldown")
    ACTIONS = ("favorite", "fire", "link", "effects", "choice", "resource")
    REMOVABLE = True
    EDITABLE = True

    def removable(self):
        row = self.selected()
        return None if row is None else ("feats", row[0])
    INDENT = "    "                    # a dependent ability under its holder (package 37)

    def __init__(self, block):
        super().__init__(block)
        self.condition_boxes, self.menu, self.dialog = {}, None, None
        self.holder = QComboBox()          # package 37 (decision 5): the "held by" chooser of the selected feat
        self.links_box = QHBoxLayout()
        self.links_box.addWidget(self.holder, 1)
        self.layout().addLayout(self.links_box)

    def show_data(self, tr, s):
        links = s.view("links")
        flat = tl.feat_rows(s.view("sheet"))
        rows_depth = tl.nested(flat, links, lambda r: "feat:" + r[0])
        rows = [r for r, _d in rows_depth]
        n = len(ui_data.catalog_rows(s, "feats"))
        self.summary.setText(tr("tabs_page.feats.summary", n=len(rows), catalog=n))
        self.fill(rows, [(self.INDENT * d + (title or fid), "" if charges is None else "%d / %d" % tuple(charges),
                          "" if cooldown is None else cooldown) for (fid, title, charges, cooldown), d in rows_depth])
        texts = {f.fid: f.text for f in s.character.feats}
        danger = cp.danger_color(s, self.block.win)
        for r, (fid, _t, _c, _cd) in enumerate(rows):
            self.table.item(r, 0).setToolTip(tl.link_tooltip(links, "feat:" + fid, tr, danger, texts.get(fid, "")))
        self.holder.clear()
        self.holder.addItem(tr("links.none"), "")
        for ref, v in sorted((r, x) for r, x in links.items() if x["present"]):
            self.holder.addItem("%s (%s)" % (v["name"], tr("links.kind." + v["collection"])), ref)
        self._conditions(tr, s)

    def _conditions(self, tr, s):
        """Package 36 (decision 7): the manual conditions of the feats as checkboxes."""
        while self.extra.count():
            w = self.extra.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self.condition_boxes = {}
        for text in tl.manual_conditions(s.character.feats):
            box = QCheckBox(tr("tabs_page.condition", text=text))
            box.setChecked(text in s.character.manual_conditions)
            box.toggled.connect(lambda on, t=text: self.run("set_manual_condition", text=t, on=bool(on)))
            self.extra.addWidget(box)
            self.condition_boxes[text] = box

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        if key == "choice":                # package 51 (G3): the choice window of the ability (a skill, a stat)
            from wp.ui.dialogs import open_choices
            return None if self.block.win is None else open_choices(self.block.win, row[0])
        if key == "resource":              # package 68: the actions of the resource the ability gives
            from wp.ui.pool_rows import actions_menu
            self.menu = actions_menu(self, row[0])
            if self.menu is None:
                self.block.message.setText(self._tr("tabs_page.feats.no_resource"))
                return self.block.message.setVisible(True)
            if not self.block.win.quiet:
                self.menu.popup(self.buttons[key].mapToGlobal(self.buttons[key].rect().bottomLeft()))
            return self.menu
        if key == "effects":               # package 38 P5: the effect editor of the ability
            return self.open_effects("feats", row[0])
        if key == "link":                  # package 37: link the selected ability to the chosen holder ("" = none)
            return self.run("set_held_by", collection="feats", oid=row[0], holder=self.holder.currentData() or "")
        if key == "fire":                  # package 36: the manual triggers of the ability (a button on its card)
            ts = tl.manual_triggers(self.session.character.feats, row[0])
            r = None if ts else self.say("tabs_page.feats.no_trigger")
            for tid in ts:
                r = self.run("fire_trigger", source="feat:" + row[0], tid=tid)
            return r
        return self.run("set_favorite", kind="feat", oid=row[0], on=True)
