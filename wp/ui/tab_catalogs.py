"""The catalog window / tab (package 35 P4, package 39 D38, package 40 P3; moved here from tab_pages2.py).

Two tabs: ENTRIES (package 39: two filters that work together, SOURCE ("All" + every label found in the loaded
files) and TYPE ("All" + every catalog kind); the rows show the type and the source of each entry; a module tag that
disagrees with its file label is a warning under the summary; Buy / Add / Effects) and READY PACKS (package 40,
owner decision 3: the packs in sections by pack kind, each with its number of entries and the sum of their prices;
Add = every entry free, Buy = pays that sum and checks every entry's conditions; a race pack sets the race name).
Buy / Add are greyed with the reason on hover by a dry run (ui_data.catalog_offer).
Package 79b part C: the columns of each kind (wp/app/catalog_columns.py), sorting by a click on a header (kept while the
window is open), the weapons under folding headers of their groups, a price that cannot be paid in the warning colour,
the rare buttons under "More". An entry's id is only in the hover, in the editor mode.
Package 46: a search box (P2: by the Russian / English name, live, with every filter, in both tabs); the types are
TABS (P3: All + one per kind; the type chooser stays hidden as the state), each tab with ITS filters (data:
wp/catalog/data/catalog_filters.json; a choice or a from / to range); the module filter (P4: the module list).
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QPushButton, QTabBar

from wp.app import gear_data, ui_data
from wp.app import module_view as mv
from wp.app import skill_rows
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.catalog_list import CatalogList, OneLine
from wp.ui.tab_pages import Page

SPELLS = "spells"
CLASSES = "classes"
ENTRIES, PACKS = 0, 1                  # the two tabs
EDITING = ("edit_entry", "new_entry", "duplicate", "delete", "reset", "export_file", "import_file")


class CatalogsPage(CatalogList, Page):
    TAB = "catalogs"
    COLS = ("name",)                       # the real columns follow the tab (catalog_columns)
    ACTIONS = ("buy", "buy_open", "add", "to_self", "effects", "copy_code", "paste_code", "new_file", "class_card") + EDITING   # Buy / Add (39), a new user file (40),
    # editing (41), the class card of the character's class (package 51, Q380: editor mode)
    # package 79b: "Create..." and "Create from this" work in play too
    EDITOR_ACTIONS = ("edit_entry", "delete", "reset", "export_file", "import_file", "class_card")   # the rest: editor mode
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        self.tabs = QTabBar()
        self.tabs.addTab("")
        self.tabs.addTab("")
        self.tabs.currentChanged.connect(lambda _=0: self._show())
        self.search = QLineEdit()           # package 46 P2: the search by name (live, with every other filter)
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(lambda _="": self._show())
        self.source = popups.Combo()
        self.source.addItem("", ui_data.ALL)
        self.source.currentIndexChanged.connect(lambda _=0: self._show())
        self.kind = popups.Combo()             # the chosen type; package 46 P3: driven by the type tabs (hidden)
        self.kind.addItem("", ui_data.ALL)
        for k in ui_data.catalog_kinds():
            self.kind.addItem(k, k)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        self.kind.setVisible(False)
        self.types = QTabBar()              # package 46 P3: one tab per catalog type, All first
        self.types.setUsesScrollButtons(True)
        self.types.setExpanding(False)
        self.types.addTab("")
        for _k in ui_data.catalog_kinds():
            self.types.addTab("")
        self.types.currentChanged.connect(self._type_changed)
        self.extra.addWidget(self.tabs)
        self.extra.addWidget(self.search, 1)
        self.extra.addWidget(self.source)
        self.extra.addWidget(self.kind)
        lay = self.layout()
        at = lay.indexOf(self.table)
        lay.insertWidget(at, self.types)
        self.filter_row = QHBoxLayout()     # the filters of the shown tab (package 46 P3: data, catalog_filters.json)
        lay.insertLayout(at + 1, self.filter_row)
        self.field_boxes = {}               # choice filters: field -> chooser (package 42 P5)
        self.range_boxes = {}               # range filters: field -> (from, to) (package 46 P3)
        self.field_kind = None
        self.filter_row.addStretch(1)
        self.labels = {}
        self.one_line = OneLine(self.table)
        self.sort, self.folded, self.cols = {}, set(), ()     # both kept while the window is open
        head = self.table.horizontalHeader()
        head.setSectionsClickable(True)
        head.sectionClicked.connect(self.sort_by)
        self.table.cellClicked.connect(self.row_clicked)
        self.table.itemSelectionChanged.connect(self.update_take)
        self._more_menu()
        self.others = cp.by_key(QPushButton(), "other_modules")     # package 86 F4
        self.others.clicked.connect(lambda _=False: self.choose_module(mv.ALL))
        self.others.hide()
        lay.addWidget(self.others, 0, Qt.AlignLeft)

    def _type_changed(self, i):
        if self.kind.currentIndex() != i:
            self.kind.setCurrentIndex(i)

    def _kind_changed(self, i):
        if self.types.currentIndex() != i:
            self.types.blockSignals(True)
            self.types.setCurrentIndex(i)
            self.types.blockSignals(False)
        self._show()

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
        self.search.setPlaceholderText(tr("tabs_page.catalogs.search"))
        self.kind.setItemText(0, tr("tabs_page.catalogs.all_types"))
        self.types.setTabText(0, tr("tabs_page.catalogs.all_types"))
        for i, k in enumerate(ui_data.catalog_kinds()):
            self.kind.setItemText(i + 1, tr("tabs_page.catalog_kind." + k))
            self.types.setTabText(i + 1, tr("tabs_page.catalog_kind." + k))
            self.types.setTabVisible(i + 1, ui_data.kind_shown(s, k))
        labels = ui_data.catalog_index(s)["sources"]
        self.labels = {lb.id: self.label_text(tr, lb) for lb in labels}
        self._sources(tr, labels)
        self.types.setVisible(not self.packs_tab())
        self.buttons["effects"].setVisible(not self.packs_tab())
        if self.packs_tab():
            self._packs(tr, s)
        else:
            self._entries(tr, s)
        self.update_take()
        cp.grey(self.buttons["new_file"], bool(self.kind.currentData()) and not self.packs_tab(), "no_kind")

    def filter_kind(self):
        return ui_data.PACKS if self.packs_tab() else (self.kind.currentData() or ui_data.ALL)

    def value_text(self, tr, s, field, v):
        """The text of a filter value: a module, race or class by its name, else the value."""
        if field == "module":
            key = "catalog_module." + v
            return tr(key) if tr(key) != key else ui_data.module_name(v)
        if field == "race":
            return ui_data.race_labels(s).get(v, v)
        if field == "organisation":
            return str((ui_data.catalog_entry(s, "organizations", v) or {}).get("name") or v)
        if field == "class":
            e = ui_data.catalog_entry(s, "classes", v)
            return str(e.get("name") or v) if e else v
        key = "choice.%s.%s" % (field, v)       # package 60 P4: a stored choice value by its Russian word
        return tr(key) if tr(key) != key else v

    def _clear_filters(self):
        for box in list(self.field_boxes.values()) + [b for pair in self.range_boxes.values() for b in pair]:
            self.filter_row.removeWidget(box)
            box.hide()                      # off the screen now (deleteLater waits for the event loop)
            box.setParent(None)
            box.deleteLater()
        self.field_boxes, self.range_boxes = {}, {}

    def _box(self):
        box = popups.Combo()
        box.currentIndexChanged.connect(lambda _=0: self._show())
        self.filter_row.insertWidget(self.filter_row.count() - 1, box)
        return box

    @staticmethod
    def _fill_box(box, first, items):
        keep = box.currentData()
        box.blockSignals(True)
        box.clear()
        box.addItem(first, ui_data.ALL)
        for text, v in items:
            box.addItem(text, v)
        i = box.findData(keep)
        box.setCurrentIndex(i if i >= 0 else 0)
        box.blockSignals(False)

    def _field_filters(self, tr, s, ix):
        """Package 42 P5 / 46 P3: the filters of the shown tab (data: ix["filters"]): a chooser per choice filter (All
        + the values), a from / to pair per range filter; kept while the tab stays, built again for another tab."""
        kind = self.filter_kind()
        if kind != self.field_kind:
            self._clear_filters()
            self.field_kind = kind
            for f in ix["filters"]:
                if f.get("type") == "range":
                    self.range_boxes[f["field"]] = (self._box(), self._box())
                else:
                    self.field_boxes[f["field"]] = self._box()
        values = ix["field_values"]
        for f, box in self.field_boxes.items():
            name = tr("catalog.field." + f)
            if f == "module":                  # package 86 F4: one choice for every list of the program
                self._module_box(tr, s, box)
                continue
            self._fill_box(box, tr("tabs_page.catalogs.all_values", field=name),
                           [(self.value_text(tr, s, f, v), v) for v in values.get(f, ())])
            if f == "shop":                    # package 93 5.6: only where there is a common shop
                box.setVisible(bool(box.currentData()) or any(r.entry.get("shop") for r in ix["rows"]))
                box.setToolTip(gear_data.shop_rules(tr))
        for f, (lo, hi) in self.range_boxes.items():
            name = tr("catalog.field." + f)
            nums = values.get(f, ())
            self._fill_box(lo, tr("tabs_page.catalogs.range_from", field=name),
                           [(tr("tabs_page.catalogs.range_from_value", field=name, value=v), v) for v in nums])
            self._fill_box(hi, tr("tabs_page.catalogs.range_to", field=name),
                           [(tr("tabs_page.catalogs.range_to_value", field=name, value=v), v) for v in nums])

    def _module_box(self, tr, s, box):
        mid = mv.mid_of(s)
        box.blockSignals(True)
        box.clear()
        for v, text in mv.options(tr, mid):
            box.addItem(text, v)
        box.setCurrentIndex(max(0, box.findData(mv.choice(mid))))
        box.blockSignals(False)
        if not box.property("module"):
            box.setProperty("module", True)
            box.currentIndexChanged.disconnect()
            box.currentIndexChanged.connect(lambda _=0, b=box: self.choose_module(b.currentData()))

    def choose_module(self, value):
        mv.put(mv.mid_of(self.session), value)
        self._show()

    def field_choice(self):
        out = {f: b.currentData() for f, b in self.field_boxes.items() if b.currentData()}
        for f, (lo, hi) in self.range_boxes.items():
            if lo.currentData() or hi.currentData():
                out[f] = (lo.currentData() or None, hi.currentData() or None)
        return out

    def _index(self, s, kind):
        """The index of the shown tab with its filters and the search (package 46 P2 / P3)."""
        source, text = self.source.currentData() or ui_data.ALL, self.search.text()
        return ui_data.catalog_index(s, source, kind, text=text, fields=self.field_choice())

    def retranslate(self, tr):
        super().retranslate(tr)
        self.more.setText(tr("catalog_col.more"))

    def _show(self):
        super()._show()
        if self._tr is not None and self.session is not None and self.session.character is not None:
            card = self.buttons["class_card"]                 # only on the classes tab
            card.setVisible(bool(self.session.editor_mode) and not self.packs_tab()
                            and self.kind.currentData() == CLASSES)

    def update_take(self):
        """Buy / Add are greyed with the reason on hover when the selected entry cannot be taken (a dry run)."""
        row = self.selected()
        offer = ui_data.catalog_offer(self.session, row.kind, row.id) if row is not None and self.session else {}
        lang = self.block.win.lang() if self.block.win is not None else "ru"
        for key in ("buy", "add"):
            refusal = offer.get(key, True) if row is not None else True
            self.buttons[key].setEnabled(refusal is None)
            self.buttons[key].setToolTip(i18n.text_for(refusal, lang) if refusal not in (None, True) else "")
        cp.grey(self.buttons["duplicate"], row is not None, "no_row")
        self.buttons["to_self"].setVisible(row is not None and row.kind == SPELLS and self.session.character is not None)
        cost = gear_data.money_price(row.kind, row.entry) if row is not None else None
        if cost is not None and offer.get("buy") is None and self.session.character is not None:    # package 69
            self.buttons["buy"].setToolTip(self._tr("gear.money_price", price=cost,
                                                    have=self.session.character.coins))
        self._two_prices(row, cost, offer.get("buy", True))

    def _two_prices(self, row, cost, refusal):
        """Package 93 5.6: a thing of a common shop has two prices, with the check and without it, as two buttons."""
        dear = gear_data.unchecked_price(row.kind, row.entry) if row is not None else None
        both, one = self.buttons["buy_open"], self.buttons["buy"]
        both.setVisible(dear is not None)
        one.setText(self._tr("tabs_page.catalogs.buy"))
        if dear is None:
            return
        money = lambda n: gear_data.money_text(self._tr, self.session, n)
        ch = self.session.character
        have = self._tr("gear.money_have", have=money(ch.coins)) if ch is not None else ""
        one.setText(self._tr("shop.buy", price=money(cost)))
        both.setText(self._tr("shop.buy_open", price=money(dear)))
        both.setEnabled(refusal is None)
        if refusal is None:
            rules = gear_data.shop_rules(self._tr)
            one.setToolTip("\n".join((self._tr("shop.buy_tip"), rules, have)))
            both.setToolTip("\n".join((self._tr("shop.buy_open_tip"), rules, have)))
        else:
            both.setToolTip(one.toolTip())

    def new_file(self):
        """Package 40 P5 (decision 6): a new user catalog file of the chosen type; its source label is asked."""
        kind = ui_data.PACKS if self.packs_tab() else self.kind.currentData()
        win = self.block.win
        if win is None:
            return None
        if not kind:
            return self.say("tabs_page.catalogs.pick_type")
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

    def copy_code(self, row):
        """Package 62 (gear.md "Item codes / sharing"): the code of the selected entry to the clipboard (and shown)."""
        from wp.app import catalog_files as cf
        from wp.ui import share_ui
        return share_ui.copy(self.block.win, cf.entry_code(self.session, row.kind, row.id), row.name)

    def paste_code(self):
        from wp.ui import share_ui
        win = self.block.win
        if win is None:
            return None
        r = share_ui.paste(win, self.session, lambda command, **params: self._done(self.session.dispatch(command, **params)))
        if r is not None and r.ok:
            self._show()
        return r

    def _sample(self, sid):
        """An example of the named skill of this family: a smith is a craft, never an acting (package 101, A10)."""
        key = "skill.sample." + sid.rstrip("_123")
        return self._tr(key) if self._tr(key) != key else "..."

    def edit(self, key):
        """Package 41 P3 (decision 1): the catalog entry editing of the editor mode; every change goes to the user
        files (D21), the shipped files never change."""
        from wp.app import catalog_files as cf
        from wp.ui.form_dialog import open_form
        win, s, row = self.block.win, self.session, self.selected()
        if win is None:
            return None
        if key == "new_entry":             # package 79b: the chooser; the entry goes into the file of the source
            from wp.app import create as cr
            from wp.ui.create_dialog import open_chooser
            label, kind = self.source.currentData() or "", self.kind_of_view()
            if kind and not cr.group_of(kind):     # package 80: a kind "Create..." has no type for (packs ...): the form
                return open_form(win, "catalog:" + kind, "", title=self._tr("tabs_page.catalogs.new_entry"),
                                 path=cf.file_of(s, kind, label))
            return open_chooser(win, "" if self.packs_tab() else self.kind.currentData() or "",
                                path_of=lambda k: cf.file_of(s, k, label))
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
                return self.say("tabs_page.catalogs.pick_source")
            dest = win.ask_path(self._tr("tabs_page.catalogs.export_file"), save=True)
            return self._done(cf.export_file(s, kind, label, dest) if dest else None)
        if row is None:
            return None
        if key == "duplicate":             # package 79b: the form of its type filled from the entry
            from wp.app import create as cr
            from wp.ui.create_dialog import open_view
            view = cr.view_of(row.kind, row.entry)
            if view:
                return open_view(win, view, pattern=row.id, path=s.catalog(row.kind).user.entry_files.get(row.id, ""))
        if key == "edit_entry":
            return open_form(win, "catalog:" + row.kind, row.id, title=self._tr("tabs_page.catalogs.edit_entry"))
        cmd = {"duplicate": ("catalog_duplicate_entry", {}), "delete": ("catalog_remove_entry", {"user_only": True}),
               "reset": ("catalog_reset_entry", {})}[key]
        return self._done(s.catalog_command(row.kind, cmd[0], eid=row.id, **cmd[1]))

    def act(self, key):
        if key == "class_card":            # package 51 (Q380): the numbers of the character's class record
            from wp.ui.form_dialog import open_form
            win = self.block.win
            if win is None or self.session.character is None or self.session.character.class_info is None:
                return None
            return open_form(win, "class", title=self._tr("menu.class_card"))
        if key in EDITING:
            return self.edit(key)
        if key == "new_file":
            return self.new_file()
        if key == "paste_code":            # package 62: an entry code of another player -> a new user entry
            return self.paste_code()
        row = self.selected()
        if key == "copy_code":
            return self.copy_code(row) if row is not None else None
        if row is None:
            return None
        if key == "to_self":               # package 72: an enemy's spell on the character too
            from wp.ui.status_add import to_self
            return to_self(self.block.win, row.entry, self.run) if row.kind == SPELLS else None
        if key in ("buy", "buy_open", "add"):
            open_, key = key == "buy_open", "buy" if key == "buy_open" else key
            p = ui_data.take_params(self.session, row.kind, row.id)
            if p is None:
                return None
            if key == "buy" and (p.get("entry") or {}).get("purchase") and self.block.win is not None:   # package 55 (GP07)
                from wp.app import purchase_forms as pf
                from wp.ui.purchase_dialog import open_purchase
                return open_purchase(self.block.win, pf.CATALOG + row.id)
            if ui_data.needs_sub(self.session, row.kind, row.id):   # package 44 P4: a family asks the sub-skill name
                win = self.block.win
                sub = win.ask_text(self._tr("tabs_page.catalogs.sub_title"),
                                   self._tr("tabs_page.catalogs.sub_label", name=skill_rows.named(self._tr, row.id + ":").rstrip(": "), sample=self._sample(row.id))) if win is not None else ""
                p = dict(p, sub=sub.strip())       # no name -> the command refuses (skill_needs_sub)
            if open_:                              # package 93 5.6; before the question: it names what is taken
                p = dict(p, unchecked=True)
            from wp.ui import weapon_ask
            p = weapon_ask.strength(self.block.win, p)               # package 87D: a composite bow is made for a Str
            if p is None:
                return None
            cmd = ui_data.take_command(row.kind, key)
            if ui_data.rules_change(self.session, cmd, p):     # package 47: switching the rule set warns first
                win = self.block.win
                if win is None or not win.ask(self._tr("tabs_page.catalogs.mechanics_ask",
                                                       name=p["entry"].get("name", row.id))):
                    return None
            before = {c[0] for c in self.session.view("choices")["choices"]}
            r = self.run(cmd, **p)
            if r is not None and r.ok and self.block.win is not None:     # package 51 (G3): a new ability that asks
                new = [fid for fid, _t, _k, picked, _o in self.session.view("choices")["choices"]
                       if fid not in before and not picked]
                if new:                                                     # a choice opens the choice window
                    from wp.ui.dialogs import open_choices
                    open_choices(self.block.win, new[0] if len(new) == 1 else "")
            return r
        if row.kind not in ui_data.effect_catalog_kinds():
            return None
        return self.open_effects(catalog=(row.kind, row.id))
