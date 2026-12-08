"""The Spells tab (package 42 P5, package 51 G4, package 53 rebuilt: the spell list).

Filters: circle, school, a name search and "known / all" (known = the character's spells: the book / the chosen list;
all = the spell catalog, package 53 Part 1: 2900+ classic spells). Known rows are grouped by circle (a title row per
circle) with the columns name, circle, school, live cost, upgrades and the row buttons "Cast", "Edit",
"Upgrades"; the bottom buttons do the same for the selected row, plus "Cantrip" (circle 0 without a record). All rows:
name, circle, school, live cost, the new spell price; "Buy" (catalog_buy: the learn_spell price) and "Add"
(catalog_add, the editor mode only).
The hover is the spell card: description, casting time, range, target / area, duration, save, SR, components, school,
the live cast numbers of the core (ui_data.cast_offer: a dry run of cast_spell, the armor rule included), the taken
upgrades and the source (the book / the catalog entry). Cast spends what cast_spell says; too little mana / no slot is
a warning, never a block (package 53). Edit opens the short form spells_own (play) or the full form (editor mode);
Upgrades opens the spell upgrade purchase (buy_spell_upgrade) with the price and the slots before buying.
No spell rule is computed here (D25).
"""
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget

from wp.app import spell_data as sd
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import tab_logic as tl
from wp.ui.tab_pages import Page

NEWLINE = "\n"
TAKEN_MARK = " " + chr(0x2713)       # a catalog spell the character already has
ROW_CIRCLE = 1                         # the page rows: (id, circle, name, record)
REC = 3
ROW_BUTTONS = ("cast", "edit_spell", "upgrades")
ACTIONS_COL = 1                        # the row buttons right after the name (a narrow block)


class SpellsPage(Page):
    TAB = "spells"
    COLS = ("name", "actions", "circle", "school", "cost", "upgrades")
    ACTIONS = ("cast", "cantrip", "edit_spell", "upgrades", "buy", "add")
    NEEDS_ROW = False
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.mode = QComboBox()
        self.circle = QComboBox()
        self.school = QComboBox()
        self.search = QLineEdit()
        for w in (self.mode, self.circle, self.school):
            w.currentIndexChanged.connect(lambda _i: self._show())
            self.extra.addWidget(w)
        self.search.textChanged.connect(lambda _t: self._show())
        self.extra.addWidget(self.search, 1)
        self.details = QLabel()
        self.details.setWordWrap(True)
        self.details.setObjectName("muted")
        self.layout().addWidget(self.details)
        self.table.itemSelectionChanged.connect(self.show_details)
        self.last = None                   # the last cast offer (tests)
        self._filling = False
        self.offers = {}

    # ------------------------------------------------------------ filters
    def known(self):
        return (self.mode.currentData() or sd.KNOWN) == sd.KNOWN

    def _combo(self, box, items, keep=True):
        cur = box.currentData()
        self._filling = True
        box.blockSignals(True)
        box.clear()
        for value, text in items:
            box.addItem(text, value)
        i = box.findData(cur) if keep else -1
        box.setCurrentIndex(max(i, 0))
        box.blockSignals(False)
        self._filling = False

    def _filters(self, tr, rows):
        self._combo(self.mode, [(m, tr("tabs_page.spells.mode." + m)) for m in sd.MODES])
        self._combo(self.circle, [("", tr("tabs_page.spells.any_circle"))]
                    + [(str(c), tr("tabs_page.spells.circle", n=c)) for c in sorted({r[sd.CIRCLE] for r in rows})])
        self._combo(self.school, [("", tr("tabs_page.spells.any_school"))] + [(x, x) for x in sd.schools(rows)])
        self.search.setPlaceholderText(tr("tabs_page.spells.search"))

    def _filtered(self, rows):
        c = self.circle.currentData()
        return sd.filtered(rows, None if c in (None, "") else int(c), self.school.currentData() or "",
                           self.search.text())

    # ------------------------------------------------------------ rows
    def removable(self):
        row = self.selected()
        return None if row is None or not row[0] or not self.known() else ("spells", row[0])

    def show_data(self, tr, s):
        if self._filling:
            return
        known = self.known()
        source = sd.known_rows(s) if known else sd.catalog_rows(s)
        self._filters(tr, source)
        if known != self.known():          # the mode box was just filled
            known = self.known()
        rows = self._filtered(source)
        offers = {}

        def offer(c):
            if c not in offers:
                offers[c] = sd.circle_offer(s, c)
            return offers[c]

        out, texts = [], []
        if known:
            self.summary.setText(tr("tabs_page.spells.summary", n=len(rows)))
            for c in sorted({r[sd.CIRCLE] for r in rows}):
                out.append(("", c, "", None))
                texts.append((tr("tabs_page.spells.circle", n=c), "", "", "", "", ""))
                for spid, name, circle, school, sp in (r for r in rows if r[sd.CIRCLE] == c):
                    o = ui_data.cast_offer(s, spid=spid)
                    out.append((spid, circle, name, sp))
                    texts.append(("    " + name, "", circle, school, self.cost_text(tr, o),
                                  ", ".join("%s (%d)" % (u.name, u.slots) for u in sp.upgrades)))
        else:
            self.summary.setText(tr("tabs_page.spells.summary_all", n=len(rows), total=len(source)))
            prices = {}
            for eid, name, circle, school, e, taken in rows:
                if circle not in prices:
                    prices[circle] = sd.new_price(s, circle)
                out.append((eid, circle, name, e))
                texts.append((name + (TAKEN_MARK if taken else ""), tr("tabs_page.spells.price", n=prices[circle]),
                              circle, school, self.cost_text(tr, offer(circle)), ""))
        self.table.clearContents()         # the old row buttons go with the old rows
        self.fill(out, texts)
        self.offers = offers
        self._tips(tr, s, out)
        if known:
            self._row_buttons(tr, out)
        self._buttons(tr, s, known)
        self.show_details()

    def cost_text(self, tr, o):
        if o.get("refusal") is not None:
            return tr("tabs_page.spells.cost_refused")
        if o.get("slot") is not None:
            return tr("tabs_page.spells.cost_slot", n=o["slot"], overload=o["overload"])
        return tr("tabs_page.spells.cost_mana", mana=o["mana"], balance=o["balance"], overload=o["overload"])

    def _tips(self, tr, s, out):
        for r, (rid, circle, _name, rec) in enumerate(out):
            if not rid:
                continue
            tip = self.spell_tip(tr, s, rid, rec, circle)
            for c in range(len(self.COLS)):
                item = self.table.item(r, c)
                if item is not None:
                    item.setToolTip(tip)

    def _row_buttons(self, tr, out):
        for r, (rid, _c, _n, _rec) in enumerate(out):
            if not rid:
                continue
            box = QWidget()
            lay = QHBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            for key in ROW_BUTTONS:
                b = QPushButton(tr("tabs_page.spells." + key))
                b.setObjectName("small")
                b.clicked.connect(lambda _=False, k=key, i=r: self.row_press(i, k))
                lay.addWidget(b)
            self.table.setCellWidget(r, ACTIONS_COL, box)
        self.table.resizeColumnsToContents()

    def row_press(self, index, key):
        self.select(index)
        return self.act(key)

    def _buttons(self, tr, s, known):
        for k in ("cast", "cantrip", "edit_spell", "upgrades"):
            self.buttons[k].setVisible(known)
        self.buttons["buy"].setVisible(not known)
        self.buttons["add"].setVisible(not known and bool(getattr(s, "editor_mode", False)))
        cant = ui_data.cast_offer(s, circle=0)
        self.buttons["cantrip"].setToolTip(NEWLINE.join(tl.cast_lines(tr, cant)) + self._refusal_line(cant))
        if cant.get("cantrips") is not None:
            self.buttons["cantrip"].setText(tr("tabs_page.spells.cantrip_left", cur=cant["cantrips"][0],
                                               max=cant["cantrips"][1]))

    def _refusal_line(self, o):
        if o.get("refusal") is None:
            return ""
        lang = self.block.win.lang() if self.block.win is not None else i18n.BASE
        return NEWLINE + self._tr("cast.refused", why=i18n.text_for(o["refusal"], lang))

    def spell_tip(self, tr, s, rid, rec=None, circle=0):
        """The hover: the description, the spell card, the live cast numbers, the upgrades, the source."""
        if rec is None:
            rec = next((x for x in s.character.spells if x.spid == rid), None)
        known = not isinstance(rec, dict)
        o = ui_data.cast_offer(s, spid=rid) if known else self.offers.get(circle) or sd.circle_offer(s, circle)
        text = sd.description(rec) if rec is not None else ""
        lines = ([text] if text else []) + [tr("spell_card." + k, v=v) for k, v in sd.card(rec or {})]
        lines += tl.cast_lines(tr, o)
        if o.get("short"):
            lines.append(tr("warning.cast_short"))
        if known and rec.upgrades:
            lines.append(tr("tabs_page.spells.upgrades_taken",
                            list=", ".join("%s (%d)" % (u.name, u.slots) for u in rec.upgrades)))
        lines.append(tr("tabs_page.spells.source", src=(rec.source if known else "catalog:" + rid)))
        return NEWLINE.join(lines) + self._refusal_line(o)

    def show_details(self):
        row = self.selected()
        rec = row[REC] if row is not None and row[0] else None
        self.details.setText(sd.description(rec) if rec is not None else "")

    # ------------------------------------------------------------ actions
    def act(self, key):
        row = self.selected()
        rid = row[0] if row is not None else ""
        if key == "cast":
            return self.cast(rid) if rid else None
        if key == "cantrip":
            return self.cast(rid if rid and int(row[ROW_CIRCLE]) == 0 else "", circle=0)
        if key == "edit_spell":
            return self.edit_spell(rid) if rid else None
        if key == "upgrades":
            return self.upgrades(rid) if rid else None
        if key in ("buy", "add"):
            return self.take(rid, key) if rid else None
        return None

    def take(self, eid, key):
        p = ui_data.take_params(self.session, "spells", eid)
        return None if p is None else self.run(ui_data.take_command("spells", key), **p)

    def edit_spell(self, spid):
        """The spell form: the short form in play (the player's own changes), the full form in the editor mode."""
        win = self.block.win
        if win is None:
            return None
        from wp.ui.form_dialog import open_form
        form = "spells" if getattr(self.session, "editor_mode", False) else "spells_own"
        return open_form(win, form, spid, title=self._tr("tabs_page.spells.edit_spell"))

    def upgrades(self, spid):
        """The spell upgrade purchase for this spell, with the price and the slots before buying."""
        win = self.block.win
        if win is None:
            return None
        from wp.ui.purchase_dialog import open_purchase
        dlg = open_purchase(win, "buy_spell_upgrade")
        if dlg is None:
            return None
        dlg.set_text("spid", spid)
        dlg.preview = lambda raws: self.upgrade_text(raws)
        dlg.update_offer()
        return dlg

    def upgrade_text(self, raws):
        tr = self._tr
        try:
            meta = int(raws.get("metamagic") or 0)
        except ValueError:
            meta = 0
        p = sd.upgrade_preview(self.session, raws.get("spid", ""), raws.get("name", ""), meta)
        if p is None:
            return ""
        taken = ", ".join("%s (%d)" % t for t in p["taken"]) or "-"
        return tr("tabs_page.spells.upgrade_preview", price=p["price"], used=p["used"], need=p["need"],
                  after=p["after"], max=p["max"], taken=taken)

    def cast(self, spid="", circle=0):
        """Cast through the core (one command: journal, undo); the result shows the core numbers and the warnings."""
        win, tr, s = self.block.win, self._tr, self.session
        o = self.last = ui_data.cast_offer(s, spid=spid, circle=circle)
        params = {"spid": spid} if spid else {"circle": int(circle)}
        r = self.run("cast_spell", **params)
        if r is None or not r.ok or win is None:
            return r
        name = o["name"] or tr("tabs_page.spells.cantrip_name")
        lines = tl.cast_lines(tr, o) + [tr("warning." + w) for w in dict(r.info).get("warnings", ())
                                        if isinstance(w, str)]
        win.info(tr("cast.title", name=name), NEWLINE.join(lines))
        if o.get("failure_applies") and o.get("failure_pct"):
            failed = win.ask(tr("cast.failure_ask", pct=o["failure_pct"]))
            r2 = self.run("resolve_spell_failure", failed=bool(failed))
            if r2 is not None and r2.ok and failed:
                win.info(tr("cast.title", name=name), tr("cast.failed." + o["failure_mode"]))
        return r
