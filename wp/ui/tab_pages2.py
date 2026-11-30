"""The heavy content tabs (package 35 P4): Inventory, Training, Skills, Feats, Catalogs (wp/ui/tab_pages.py has the
common Page and the module rules). Inventory: items, weight, worn / in hands, the load; Equip / Take off
(equip_item / unequip_item). Training: training points, level, base slots, reactions, comfort, attention and the item
qualifications (buy_item_qualification). Skills: name, tier, ranks, bonus; +1 rank (buy_skill_rank). Feats: the
character's feats with charges and cooldown; a star makes one a favourite (set_favorite). Catalogs: a read-only browser
of every catalog kind (shipped, override and own entries; game-module data, nothing hard-coded).
"""
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout

from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import params_logic as pl
from wp.ui import tab_logic as tl
from wp.ui.tab_pages import Page, yes

NEWLINE = "\n"


class InventoryPage(Page):
    TAB = "inventory"
    COLS = ("name", "weight", "quantity", "worn", "in_hands", "state")
    ACTIONS = ("equip", "unequip", "effects")

    def show_data(self, tr, s):
        v = s.view("items")
        rows = tl.item_rows(s.character.items, v["items"])
        ld = v["load"]
        cat = pl.load_category(ld["carried_l"], ld["light_max_l"], ld["heavy_max_l"])
        self.summary.setText(tr("tabs_page.inventory.summary", load=tr("load.of", values=(ld["carried_l"],
                                                                                       ld["heavy_max_l"])),
                                cat=tr("load." + cat)))
        self.fill(rows, [(name, weight, qty, yes(tr, worn), yes(tr, hands), state)
                         for _iid, name, weight, qty, worn, hands, state in rows])
        links = s.view("links")                  # package 37: what the item holds (hover)
        danger = s.theme(self.block.win.system_dark() if self.block.win is not None else None)["colors"]["danger"]
        for r, row in enumerate(rows):
            self.table.item(r, 0).setToolTip(tl.link_tooltip(links, "item:" + row[0], tr, danger))

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        if key == "effects":
            return self.open_effects("items", row[0])
        return self.run("equip_item" if key == "equip" else "unequip_item", iid=row[0])


class SkillsPage(Page):
    TAB = "skills"
    COLS = ("name", "tier", "ranks", "bonus")
    ACTIONS = ("rank_up",)

    def show_data(self, tr, s):
        rows = tl.skill_rows(s.view("skills"))
        self.summary.setText(tr("tabs_page.skills.summary", tp=s.view("training")["training"], n=len(rows)))
        self.fill(rows, [(name, tier, ranks, pl.signed(bonus)) for name, tier, ranks, bonus in rows])

    def act(self, key):
        row = self.selected()
        return None if row is None else self.run("buy_skill_rank", name=row[0])


class FeatsPage(Page):
    TAB = "feats"
    COLS = ("name", "charges", "cooldown")
    ACTIONS = ("favorite", "fire", "link", "effects")
    INDENT = "    "                    # a dependent ability under its holder (package 37)

    def __init__(self, block):
        super().__init__(block)
        self.condition_boxes = {}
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
        self.fill(rows, [(self.INDENT * d + (title or fid), "" if charges is None else charges,
                          "" if cooldown is None else cooldown) for (fid, title, charges, cooldown), d in rows_depth])
        texts = {f.fid: f.text for f in s.character.feats}
        danger = s.theme(self.block.win.system_dark() if self.block.win is not None else None)["colors"]["danger"]
        for r, (fid, _t, _c, _cd) in enumerate(rows):
            self.table.item(r, 0).setToolTip(tl.link_tooltip(links, "feat:" + fid, tr, danger, texts.get(fid, "")))
        self.holder.clear()
        self.holder.addItem(tr("links.none"), "")
        for ref, v in sorted(links.items()):
            self.holder.addItem("%s (%s)" % (v["name"], tr("links.kind." + v["collection"])), ref)
        self._conditions(tr, s)

    def _conditions(self, tr, s):
        """Package 36 (decision 7): the manual conditions of the feats as checkboxes."""
        while self.extra.count():
            w = self.extra.takeAt(0).widget()
            if w is not None:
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
        if key == "effects":               # package 38 P5: the effect editor of the ability
            return self.open_effects("feats", row[0])
        if key == "link":                  # package 37: link the selected ability to the chosen holder ("" = none)
            return self.run("set_held_by", collection="feats", oid=row[0], holder=self.holder.currentData() or "")
        if key == "fire":                  # package 36: the manual triggers of the ability (a button on its card)
            ts = tl.manual_triggers(self.session.character.feats, row[0])
            r = None
            for tid in ts:
                r = self.run("fire_trigger", source="feat:" + row[0], tid=tid)
            return r
        return self.run("set_favorite", kind="feat", oid=row[0], on=True)


class CatalogsPage(Page):
    """Package 39 (owner decisions 2, 3; D38): two filters that work together, SOURCE ("All" + every label found in
    the loaded files) and TYPE ("All" + every catalog kind); the rows show the type and the source of each entry; a
    module tag that disagrees with its file label is shown as a warning under the summary."""
    TAB = "catalogs"
    COLS = ("id", "name", "type", "source", "layer")
    ACTIONS = ("buy", "add", "effects")             # package 39 P3 (decision 5): Buy / Add on every entry

    def __init__(self, block):
        super().__init__(block)
        self.source = QComboBox()
        self.source.addItem("", ui_data.ALL)
        self.source.currentIndexChanged.connect(lambda _=0: self._show())
        self.kind = QComboBox()
        self.kind.addItem("", ui_data.ALL)
        for k in ui_data.catalog_kinds():
            self.kind.addItem(k, k)
        self.kind.currentIndexChanged.connect(lambda _=0: self._show())
        self.extra.addWidget(self.source)
        self.extra.addWidget(self.kind)
        self.extra.addStretch(1)
        self.labels = {}
        self.table.itemSelectionChanged.connect(self.update_take)

    def label_text(self, tr, lb):
        key = "catalog_source." + lb.id
        if tr(key) != key:
            return tr(key)
        lang = self.block.win.lang() if self.block.win is not None else "ru"
        return lb.name_i18n.get(lang) or lb.name or lb.id

    def _sources(self, tr, labels):
        keep = self.source.currentData()
        self.source.blockSignals(True)
        self.source.clear()
        self.source.addItem(tr("tabs_page.catalogs.all_sources"), ui_data.ALL)
        for lb in labels:
            self.source.addItem(self.label_text(tr, lb), lb.id)
        i = self.source.findData(keep)
        self.source.setCurrentIndex(i if i >= 0 else 0)
        self.source.blockSignals(False)

    def show_data(self, tr, s):
        self.kind.setItemText(0, tr("tabs_page.catalogs.all_types"))
        for i, k in enumerate(ui_data.catalog_kinds()):
            self.kind.setItemText(i + 1, tr("tabs_page.catalog_kind." + k))
        labels = ui_data.catalog_index(s)["sources"]
        self.labels = {lb.id: self.label_text(tr, lb) for lb in labels}
        self._sources(tr, labels)
        ix = ui_data.catalog_index(s, self.source.currentData() or ui_data.ALL, self.kind.currentData() or ui_data.ALL)
        rows = sorted(ix["rows"], key=lambda r: (r.kind, r.id))
        text = tr("tabs_page.catalogs.summary", n=len(rows))
        if ix["warnings"]:
            text += NEWLINE + tr("tabs_page.catalogs.warnings", n=len(ix["warnings"]),
                               list=", ".join("%s (%s / %s)" % (eid, mod, lab) for _k, eid, mod, lab in ix["warnings"]))
        self.summary.setText(text)
        races = {rid: name for rid, name, _layer in ui_data.catalog_rows(s, "races")}
        self.fill(rows, [(r.id, self.row_name(tr, r, races), tr("tabs_page.catalog_kind." + r.kind),
                          self.labels.get(r.source, r.source), tr("tabs_page.layer." + r.layer)) for r in rows])
        self.update_take()

    def row_name(self, tr, r, races):
        """A race ability shows its race (decision 4: the field race names it)."""
        race = r.entry.get("race") if r.kind == "race_abilities" else None
        return tr("tabs_page.catalogs.of_race", name=r.name, race=races.get(race, race)) if race else r.name

    def update_take(self):
        """Buy / Add are greyed with the reason on hover when the selected entry cannot be taken (a dry run)."""
        row = self.selected()
        offer = ui_data.catalog_offer(self.session, row.kind, row.id) if row is not None and self.session else {}
        lang = self.block.win.lang() if self.block.win is not None else "ru"
        for key in ("buy", "add"):
            refusal = offer.get(key, True) if row is not None else True
            self.buttons[key].setEnabled(refusal is None)
            self.buttons[key].setToolTip(i18n.text_for(refusal, lang) if refusal not in (None, True) else "")

    def act(self, key):
        row = self.selected()
        if row is None:
            return None
        if key in ("buy", "add"):
            p = ui_data.take_params(self.session, row.kind, row.id)
            return None if p is None else self.run("catalog_" + key, **p)
        if row.kind not in ui_data.effect_catalog_kinds():
            return None
        return self.open_effects(catalog=(row.kind, row.id))
