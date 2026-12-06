"""The catalog window / tab (package 35 P4, package 39 D38, package 40 P3; moved here from tab_pages2.py).

Two tabs: ENTRIES (package 39: two filters that work together, SOURCE ("All" + every label found in the loaded
files) and TYPE ("All" + every catalog kind); the rows show the type and the source of each entry; a module tag that
disagrees with its file label is a warning under the summary; Buy / Add / Effects) and READY PACKS (package 40,
owner decision 3: the packs in sections by pack kind, each with its number of entries and the sum of their prices;
Add = every entry free, Buy = pays that sum and checks every entry's conditions; a race pack sets the race name).
Buy / Add are greyed with the reason on hover by a dry run (ui_data.catalog_offer).
"""
from PySide6.QtWidgets import QComboBox, QTabBar

from wp.app import ui_data
from wp.i18n import i18n
from wp.ui.tab_pages import Page

NEWLINE = "\n"
ENTRIES, PACKS = 0, 1                  # the two tabs
EDITING = ("edit_entry", "new_entry", "duplicate", "delete", "reset", "export_file", "import_file")


class CatalogsPage(Page):
    TAB = "catalogs"
    COLS = ("id", "name", "type", "source", "layer")
    ACTIONS = ("buy", "add", "effects", "new_file") + EDITING   # Buy / Add (39), a new user file (40), editing (41)
    EDITOR_ACTIONS = EDITING            # package 41 P3: only in the editor mode (owner decision 2)
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        self.tabs = QTabBar()
        self.tabs.addTab("")
        self.tabs.addTab("")
        self.tabs.currentChanged.connect(lambda _=0: self._show())
        self.source = QComboBox()
        self.source.addItem("", ui_data.ALL)
        self.source.currentIndexChanged.connect(lambda _=0: self._show())
        self.kind = QComboBox()
        self.kind.addItem("", ui_data.ALL)
        for k in ui_data.catalog_kinds():
            self.kind.addItem(k, k)
        self.kind.currentIndexChanged.connect(lambda _=0: self._show())
        self.extra.addWidget(self.tabs)
        self.extra.addWidget(self.source)
        self.extra.addWidget(self.kind)
        self.field_boxes = {}               # package 42 P5: the field filters of the chosen type (circle, class ...)
        self.field_kind = None
        self.extra.addStretch(1)
        self.labels = {}
        self.table.itemSelectionChanged.connect(self.update_take)

    def packs_tab(self):
        return self.tabs.currentIndex() == PACKS

    def show_packs(self, on=True):
        self.tabs.setCurrentIndex(PACKS if on else ENTRIES)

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
        self.tabs.setTabText(ENTRIES, tr("tabs_page.catalogs.tab_entries"))
        self.tabs.setTabText(PACKS, tr("tabs_page.catalogs.tab_packs"))
        self.kind.setItemText(0, tr("tabs_page.catalogs.all_types"))
        for i, k in enumerate(ui_data.catalog_kinds()):
            self.kind.setItemText(i + 1, tr("tabs_page.catalog_kind." + k))
        labels = ui_data.catalog_index(s)["sources"]
        self.labels = {lb.id: self.label_text(tr, lb) for lb in labels}
        self._sources(tr, labels)
        self.kind.setVisible(not self.packs_tab())
        for box in self.field_boxes.values():
            box.setVisible(not self.packs_tab())
        self.buttons["effects"].setVisible(not self.packs_tab())
        if self.packs_tab():
            self._packs(tr, s)
        else:
            self._entries(tr, s)
        self.update_take()
        self.buttons["new_file"].setEnabled(bool(self.kind.currentData()) and not self.packs_tab())

    def _field_filters(self, tr, values):
        """Package 42 P5: one chooser per filter field of the chosen type (All + the values found), kept while the
        type stays; built again for another type."""
        kind = self.kind.currentData() or ui_data.ALL
        if kind != self.field_kind:
            for box in self.field_boxes.values():
                self.extra.removeWidget(box)
                box.deleteLater()
            self.field_boxes, self.field_kind = {}, kind
            for f in values:
                box = QComboBox()
                box.currentIndexChanged.connect(lambda _=0: self._show())
                self.extra.insertWidget(self.extra.indexOf(self.kind) + 1 + len(self.field_boxes), box)
                self.field_boxes[f] = box
        for f, box in self.field_boxes.items():
            keep = box.currentData()
            box.blockSignals(True)
            box.clear()
            box.addItem(tr("tabs_page.catalogs.all_values", field=tr("catalog.field." + f)), ui_data.ALL)
            for v in values.get(f, ()):
                box.addItem(v, v)
            i = box.findData(keep)
            box.setCurrentIndex(i if i >= 0 else 0)
            box.blockSignals(False)
            box.setVisible(not self.packs_tab())

    def field_choice(self):
        return {f: b.currentData() for f, b in self.field_boxes.items() if b.currentData()}

    def _entries(self, tr, s):
        source, kind = self.source.currentData() or ui_data.ALL, self.kind.currentData() or ui_data.ALL
        self._field_filters(tr, ui_data.catalog_index(s, source, kind)["field_values"])
        ix = ui_data.catalog_index(s, source, kind, fields=self.field_choice())
        rows = sorted(ix["rows"], key=lambda r: (r.kind, r.id))
        text = tr("tabs_page.catalogs.summary", n=len(rows))
        if ix["warnings"]:
            text += NEWLINE + tr("tabs_page.catalogs.warnings", n=len(ix["warnings"]),
                               list=", ".join("%s (%s / %s)" % (eid, mod, lab) for _k, eid, mod, lab in ix["warnings"]))
        self.summary.setText(text)
        races = ui_data.race_labels(s)
        self.fill(rows, [(r.id, self.row_name(tr, r, races), tr("tabs_page.catalog_kind." + r.kind),
                          self.labels.get(r.source, r.source), tr("tabs_page.layer." + r.layer)) for r in rows])

    def _packs(self, tr, s):
        """Sections by pack kind: a title row, then the packs (id, name, entries and price, source, layer)."""
        ix = ui_data.catalog_index(s, self.source.currentData() or ui_data.ALL, ui_data.PACKS)
        packs = sorted(ix["rows"], key=lambda r: (str(r.entry.get("pack_kind", "")), r.name, r.id))
        rows, texts, kind = [], [], None
        for r in packs:
            pk = str(r.entry.get("pack_kind", ""))
            if pk != kind:
                kind = pk
                rows.append(None)
                texts.append(("", tr("tabs_page.catalogs.pack_kind." + pk), "", "", ""))
            n, price = ui_data.pack_info(s, r.id)
            rows.append(r)
            texts.append((r.id, r.name, tr("tabs_page.catalogs.pack_entries", n=n, price=price),
                          self.labels.get(r.source, r.source), tr("tabs_page.layer." + r.layer)))
        self.summary.setText(tr("tabs_page.catalogs.pack_summary", n=len(packs)))
        self.fill(rows, texts)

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

    def new_file(self):
        """Package 40 P5 (decision 6): a new user catalog file of the chosen type; its source label is asked."""
        kind = ui_data.PACKS if self.packs_tab() else self.kind.currentData()
        win = self.block.win
        if not kind or win is None:
            return None
        label = win.ask_text(self._tr("tabs_page.catalogs.new_file"), self._tr("tabs_page.catalogs.new_file_label"))
        if not label.strip():
            return None
        r = self.session.new_catalog_file(kind, label.strip())
        if not r.ok:
            win.refusal(r)
        self._show()
        return r

    def kind_of_view(self):
        return ui_data.PACKS if self.packs_tab() else self.kind.currentData()

    def _done(self, r, ok_key=None, **params):
        win = self.block.win
        if r is None:
            return None
        if not r.ok:
            if win is not None:
                win.refusal(r)
        elif ok_key and win is not None:
            win.info(self._tr("menu.catalog"), self._tr(ok_key, **params))
        self._show()
        return r

    def edit(self, key):
        """Package 41 P3 (decision 1): the catalog entry editing of the editor mode; every change goes to the user
        files (D21), the shipped files never change."""
        from wp.app import catalog_files as cf
        from wp.ui.form_dialog import open_form
        win, s, row = self.block.win, self.session, self.selected()
        if win is None:
            return None
        if key == "new_entry":
            kind = self.kind_of_view()
            if not kind:
                return None
            path = cf.file_of(s, kind, self.source.currentData() or "")
            return open_form(win, "catalog:" + kind, "", title=self._tr("tabs_page.catalogs.new_entry"), path=path)
        if key == "import_file":
            src = win.ask_path(self._tr("tabs_page.catalogs.import_file"))
            if not src:
                return None
            r = cf.import_file(s, src)
            return self._done(r, "tabs_page.catalogs.imported", n=r.info.get("entries", 0),
                              renamed=", ".join("%s -> %s" % x for x in r.info.get("renamed", ())) or "-")
        if key == "export_file":
            kind, label = self.kind_of_view(), self.source.currentData() or ""
            if not kind or not label:
                return None
            dest = win.ask_path(self._tr("tabs_page.catalogs.export_file"), save=True)
            return self._done(cf.export_file(s, kind, label, dest) if dest else None)
        if row is None:
            return None
        if key == "edit_entry":
            return open_form(win, "catalog:" + row.kind, row.id, title=self._tr("tabs_page.catalogs.edit_entry"))
        cmd = {"duplicate": ("catalog_duplicate_entry", {}), "delete": ("catalog_remove_entry", {"user_only": True}),
               "reset": ("catalog_reset_entry", {})}[key]
        return self._done(s.catalog_command(row.kind, cmd[0], eid=row.id, **cmd[1]))

    def act(self, key):
        if key in EDITING:
            return self.edit(key)
        if key == "new_file":
            return self.new_file()
        row = self.selected()
        if row is None:
            return None
        if key in ("buy", "add"):
            p = ui_data.take_params(self.session, row.kind, row.id)
            if p is None:
                return None
            if ui_data.needs_sub(self.session, row.kind, row.id):   # package 44 P4: a family asks the sub-skill name
                win = self.block.win
                sub = win.ask_text(self._tr("tabs_page.catalogs.sub_title"),
                                   self._tr("tabs_page.catalogs.sub_label")) if win is not None else ""
                p = dict(p, sub=sub.strip())       # no name -> the command refuses (skill_needs_sub)
            return self.run(ui_data.take_command(row.kind, key), **p)
        if row.kind not in ui_data.effect_catalog_kinds():
            return None
        return self.open_effects(catalog=(row.kind, row.id))
