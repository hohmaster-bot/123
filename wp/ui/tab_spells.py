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
from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QLineEdit, QMenu,
                               QPushButton, QVBoxLayout, QWidget)

from wp.app import spell_data as sd
from wp.app import spell_throws as spt
from wp.app import strikes as st
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import ns_card
from wp.ui import popups
from wp.ui import quick_drag
from wp.ui import icons as ui_icons
from wp.ui import run_action as act
from wp.ui import spell_damage_ui as spd
from wp.ui import spell_picture
from wp.ui import tab_logic as tl
from wp.ui.cast_ticks import CastTicks
from wp.ui.dialog_size import SizedDialog
from wp.ui.tab_pages import Page
from wp.ui.flow_layout import fill_width, fit_columns
from wp.ui import ok_box

NEWLINE = "\n"
TAKEN_MARK = " " + chr(0x2713)       # a catalog spell the character already has
ROW_CIRCLE = 1                         # the page rows: (id, circle, name, record)
REC = 3
ROW_BUTTONS = ("cast", "metamagic", "status")   # package 54 (owner decision 3): right next to the name; "metamagic" only
                                       # package 56: "status" only for a spell with a status block
                                       # with a metamagic feat; Edit / Upgrades stay the bottom buttons
ACTIONS_COL = 1                        # the row buttons right after the name (a narrow block)


class SpellsPage(Page):
    TAB = "spells"
    COLS = ("name", "actions", "circle", "school", "cost", "damage", "upgrades")
    ACTIONS = ("cast", "cast_as", "cantrip", "edit_spell", "upgrades", "buy", "add", "to_self", "copy")
    NEEDS_ROW = False
    REMOVABLE = True
    EDITABLE = True

    def __init__(self, block):
        super().__init__(block)
        self.mode = popups.Combo()
        self.circle = popups.Combo()
        self.school = popups.Combo()
        self.search = QLineEdit()
        for w in (self.mode, self.circle, self.school):
            w.currentIndexChanged.connect(lambda _i: self._show())
            self.extra.addWidget(w)
        self.search.textChanged.connect(lambda _t: self._show())
        self.extra.addWidget(self.search, 1)
        self.ticks = CastTicks(self)       # package 87A2: "for the next spell"
        self.layout().insertWidget(2, self.ticks)
        self.details = QLabel()
        self.details.setWordWrap(True)
        self.details.setObjectName("muted")
        self.layout().addWidget(self.details)
        self.table.itemSelectionChanged.connect(self.show_details)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)          # package 84: the picture of a spell
        self.table.customContextMenuRequested.connect(self.row_menu)
        self.picture_menu = None
        self.last = None                   # the last cast offer (tests)
        self._filling = False
        self.offers = {}
        self._drawn = None                 # package 90: what the table of the whole catalog shows now
        self.table.viewport().installEventFilter(self)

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
        self.ticks.show_data(tr, s)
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
                texts.append((tr("tabs_page.spells.circle", n=c), "", "", "", "", "", ""))
                for spid, name, circle, school, sp in (r for r in rows if r[sd.CIRCLE] == c):
                    o = ui_data.cast_offer(s, spid=spid)
                    out.append((spid, circle, name, sp))
                    texts.append(("    " + name, "", circle, school, self.cost_text(tr, o),
                                  spt.full_all(tr, s.character, sp),
                                  ", ".join("%s (%d)" % (u.name, u.slots) for u in sp.upgrades)))
        else:
            self.summary.setText(tr("tabs_page.spells.summary_all", n=len(rows), total=len(source)))
            prices = {}
            for eid, name, circle, school, e, taken in rows:
                if circle not in prices:
                    prices[circle] = sd.new_price(s, circle)
                out.append((eid, circle, name, e))
                texts.append((name + (TAKEN_MARK if taken else ""), tr("tabs_page.spells.price", n=prices[circle]),
                              circle, school, self.cost_text(tr, offer(circle)), spt.full_all(tr, s.character, e), ""))
        self.offers = offers
        look = None if known else ([x[0] for x in out], texts, self.table.width(), self.table.font().key(), tr("tabs_page.spells.search"))
        if look is not None and look == self._drawn:
            self.rows = out                # package 90: 2900 rows that say the same are not drawn again at every press and undo
        else:
            self.table.clearContents()     # the old row buttons go with the old rows
            self.fill(out, texts)
        self._drawn = look
        if known:
            self._tips(tr, s, out)
            self._pictures(s, out)
            self._row_buttons(tr, s, out)
        self._buttons(tr, s, known)
        self.show_details()

    def _pictures(self, s, out):
        """The player's own picture stands before the name."""
        side = ui_icons.tokens(self.block.win, s)[1]
        for r, row in enumerate(out):
            found = spell_picture.icon(s, row[0], side) if row[0] else None
            if found is not None:
                self.table.item(r, 0).setIcon(found)

    def row_menu(self, at=None):
        """The right button of a known spell (at = the point, None = the selected row): its picture. {key: action}."""
        win = self.block.win
        r = -1 if at is None else self.table.rowAt(at.y())
        if r >= 0:
            self.select(r)
        row = self.selected()
        if win is None or row is None or not row[0] or not self.known():
            return {}
        spid, name = row[0], row[2]
        menu = self.picture_menu = QMenu(self)
        acts = {"picture": menu.addAction(self._tr("spell_picture.choose"))}
        acts["picture"].triggered.connect(lambda _=False: spell_picture.choose(win, spid, name))
        if spell_picture.icon(self.session, spid, 1) is not None:
            acts["no_picture"] = menu.addAction(self._tr("spell_picture.drop"))
            acts["no_picture"].triggered.connect(lambda _=False: spell_picture.drop(win, spid))
        for text, do in quick_drag.entries(win, quick_drag.cells(win, "spell", spid)):
            acts["quick"] = menu.addAction(text)
            acts["quick"].triggered.connect(lambda _=False, run=do: run())
        if not win.quiet:
            ns_card.popup(win, self.table.viewport(), name, menu, at or QPoint())
        return acts

    def cost_text(self, tr, o):
        if o.get("refusal") is not None:
            return tr("tabs_page.spells.cost_refused")
        if o.get("other"):                     # package 80: its own charges or a resource instead of mana
            kind, name, n = o["other"]
            return tr("tabs_page.spells.cost_" + kind, name=name, n=n, mana=o["mana"], balance=o["balance"])
        if o.get("slot") is not None:
            return tr(tl.peace("tabs_page.spells.cost_slot", o), n=o["slot"], overload=o["overload"])
        return tr(tl.peace("tabs_page.spells.cost_mana", o), mana=o["mana"], balance=o["balance"], overload=o["overload"])

    def eventFilter(self, obj, event):
        """The hover of the whole catalog is made when it is asked for, not for 2900 rows at every change (package 90)."""
        if event.type() == QEvent.ToolTip and obj is self.table.viewport() and not self.known():
            item = self.table.itemAt(event.pos())
            row = self.rows[item.row()] if item is not None and item.row() < len(self.rows) else None
            if row is not None and row[0]:
                item.setToolTip(self.spell_tip(self._tr, self.session, row[0], row[REC], row[ROW_CIRCLE]))
        return super().eventFilter(obj, event)

    def _tips(self, tr, s, out):
        for r, (rid, circle, _name, rec) in enumerate(out):
            if not rid:
                continue
            tip = self.spell_tip(tr, s, rid, rec, circle)
            for c in range(len(self.COLS)):
                item = self.table.item(r, c)
                if item is not None:
                    item.setToolTip(tip)

    def _row_buttons(self, tr, s, out):
        moment = st.shown(tr, s)               # package 91: the row of the last cast is lit
        meta = bool(sd.metamagic_feats(s))     # owner: "Esli net metamagii (chert), etoj knopki dazhe ne budet"
        self.row_keys = {}
        for r, (rid, _c, _n, rec) in enumerate(out):
            if not rid:
                continue
            box = QWidget()
            lay = QHBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            keys = tuple(k for k in ROW_BUTTONS if (k != "metamagic" or meta)
                         and (k != "status" or bool(sd.status_rows(s, rec))))
            self.row_keys[rid] = keys
            for key in keys:
                b = cp.by_key(QPushButton(status_word(tr, s, rec) if key == "status"
                                          else tr("tabs_page.spells." + key)), key)
                b.clicked.connect(lambda _=False, k=key, i=r: self.row_press(i, k))
                lay.addWidget(b)
                if key == "cast":          # package 91: its damage or healing right beside it
                    for w in spd.row_buttons(self.block.win, self.run, rid, moment):
                        lay.addWidget(w)
            self.table.setCellWidget(r, ACTIONS_COL, box)
        fit_columns(self.table)
        fill_width(self.table)

    def row_press(self, index, key):
        self.select(index)
        return self.act(key)

    def _buttons(self, tr, s, known):
        for k in ("cast", "cantrip", "edit_spell", "upgrades"):
            self.buttons[k].setVisible(known)
        self.buttons["buy"].setVisible(not known)
        self.buttons["add"].setVisible(not known and bool(getattr(s, "editor_mode", False)))
        self.buttons["to_self"].setVisible(not known)      # package 72: an enemy's spell on the character too
        self.buttons["copy"].setVisible(True)      # package 56: copy the description (known and catalog rows)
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
        dmg = spt.full_all(tr, s.character, rec) if rec is not None else ""
        if dmg:
            lines.append(tr("tabs_page.spells.damage_line", text=dmg))
        from wp.ui import spell_status_ui as ssu        # package 56: the statuses of the spell card
        lines += ssu.tip_lines(tr, sd.status_rows(s, rec), sd.until_ended_over(s))
        if known and rec.upgrades:
            lines.append(tr("tabs_page.spells.upgrades_taken",
                            list=", ".join("%s (%d)" % (u.name, u.slots) for u in rec.upgrades)))
        lines.append(tr("tabs_page.spells.source", src=(rec.source if known else "catalog:" + rid)))
        return NEWLINE.join(lines) + self._refusal_line(o)

    def show_details(self):
        row = self.selected()
        rec = row[REC] if row is not None and row[0] else None
        text = sd.description(rec) if rec is not None else ""
        if rec is not None:                # package 75: the statuses of the spell with their effects
            from wp.ui import spell_status_ui as ssu
            text = NEWLINE.join(ssu.linked_lines(self._tr, self.session, rec) + ([text] if text else []))
        self.details.setText(text)

    # ------------------------------------------------------------ actions
    def act(self, key):
        row = self.selected()
        rid = row[0] if row is not None else ""
        if key == "cast":
            return self.cast(rid) if rid else None
        if key == "cast_as":               # package 83 B2: cast for another number of actions, this once
            win = self.block.win
            if not rid or win is None:
                return None
            n = win.ask_int(self._tr("tabs_page.spells.cast_as"), self._tr("tabs_page.spells.cast_as_ask"),
                            sd.cast_actions(self.session, rid))
            return None if n is None else self.cast(rid, actions=None if n == sd.cast_actions(self.session, rid) else n)
        if key == "cantrip":
            return self.cast(rid if rid and int(row[ROW_CIRCLE]) == 0 else "", circle=0)
        if key == "metamagic":
            return self.metamagic(rid) if rid else None
        if key == "to_self":
            from wp.ui.status_add import to_self
            return to_self(self.block.win, row[REC], self.run) if rid and not self.known() else None
        if key in ("status", "copy"):              # package 56: the spell statuses menu, the description copy
            from wp.ui import spell_status_ui as ssu
            if key == "status":
                return ssu.status_menu(self, rid) if rid else None
            return ssu.copy_text(self, row[REC]) if rid else None
        if key == "edit_spell":
            return self.edit_spell(rid) if rid else None
        if key == "upgrades":
            return self.upgrades(rid) if rid else None
        if key in ("buy", "add"):
            return self.take(rid, key) if rid else None
        return None

    def take(self, eid, key, circle=None):
        """Package 54 (owner decision 5): Buy / Add asks the circle (default = the catalog circle: the sorcerer /
        wizard level, else the lowest); the price and the cast cost follow the chosen circle; never refused by class."""
        p = ui_data.take_params(self.session, "spells", eid)
        if p is None:
            return None
        if circle is not None:
            return self.run(ui_data.take_command("spells", key), circle=int(circle), **p)
        win = self.block.win
        if win is None:
            return self.run(ui_data.take_command("spells", key), **p)
        dlg = self.circle_dialog = CircleDialog(win, self._tr, self.session, p["entry"], key)
        dlg.accepted.connect(lambda: self.run(ui_data.take_command("spells", key), circle=dlg.circle(), **p))
        if not win.quiet:
            dlg.open()
        return dlg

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

    def metamagic_tip(self, spid, fid, up):
        """The hover of one metamagic: the computed cast (new circle, mana, balance ...), the effect, the damage."""
        tr = self._tr
        o = sd.metamagic_offer(self.session, spid, fid, up)
        lines = [tr("tabs_page.spells.meta_head", name=o["metamagic"]["name"], up=up)]
        lines += tl.cast_lines(tr, o)
        if o["metamagic"]["effect"]:
            lines.append(tr("tabs_page.spells.meta_effect", text=o["metamagic"]["effect"]))
        dmg = damage_text(tr, o["damage"])
        if dmg:
            lines.append(tr("tabs_page.spells.damage_line", text=dmg))
        return NEWLINE.join(lines) + self._refusal_line(o)

    def metamagic(self, spid):
        """The list of the available metamagics (a menu); the hover of each computes the result; a choice casts."""
        win, tr = self.block.win, self._tr
        opts = sd.metamagic_options(self.session, spid)
        if win is None or not opts:
            return None
        menu = self.meta_menu = QMenu(win)
        menu.setToolTipsVisible(True)
        for fid, up, name, _m in opts:
            a = menu.addAction(tr("tabs_page.spells.meta_item", name=name, up=up))
            a.setToolTip(self.metamagic_tip(spid, fid, up))
            a.triggered.connect(lambda _=False, f=fid, u=up: self.cast(spid, metamagic=f, up=u))
        if not win.quiet:
            popups.menu(menu, popups.pressed(win), win)
        return menu

    def cast(self, spid="", circle=0, metamagic="", up=None, actions=None):
        """Cast through the core (run_action.cast: one command, the numbers, the warnings, the buffs of the spell)."""
        self.last, r = act.cast(self.block.win, self.session, self._tr, self.run, spid, circle, metamagic, up,
                              actions=actions)
        return r


def status_word(tr, s, rec):
    """Package 75 (owner): the row button names the buff the cast puts on the caster; "Statuses" = only debuffs."""
    names = [name for _i, name, kind, _n, _f, _dc, _t in sd.status_rows(s, rec) if kind != sd.DEBUFF]
    if not names:
        return tr("tabs_page.spells.status")
    more = {"n": len(names) - 1}
    return tr("tabs_page.spells.status_more" if more["n"] else "tabs_page.spells.status_named", name=names[0], **more)


class CircleDialog(SizedDialog, QDialog):
    """The circle a catalog spell is taken at (owner: "prosto vybiraj, kakim krugom ego zanesti"): the class levels of
    the spell, the circle picker, the price and the cast cost of the chosen circle."""

    def __init__(self, win, tr, session, entry, key):
        super().__init__(win)
        self.tr, self.session, self.key = tr, session, key
        self.setWindowTitle(tr("tabs_page.spells.circle_title", name=entry.get("name", "")))
        lay = QVBoxLayout(self)
        levels = str(entry.get("levels", "") or "")
        if levels:
            lay.addWidget(QLabel(tr("spell_card.levels", v=levels)))
        self.box = popups.Combo()
        for c in sd.CIRCLES:
            self.box.addItem(tr("tabs_page.spells.circle", n=c), c)
        self.box.setCurrentIndex(max(0, self.box.findData(int(entry.get("circle", 0) or 0))))
        lay.addWidget(self.box)
        self.info = QLabel()
        lay.addWidget(self.info)
        self.box.currentIndexChanged.connect(lambda _i: self.update_info())
        self.update_info()
        buttons = ok_box.buttons(tr, "add")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)
        self.setup_size(win, "spell_circle")

    def circle(self):
        return int(self.box.currentData())

    def update_info(self):
        c, tr = self.circle(), self.tr
        o = sd.circle_offer(self.session, c)
        cost = tr("tabs_page.spells.cost_refused") if o.get("refusal") is not None else (
            tr(tl.peace("tabs_page.spells.cost_slot", o), n=o["slot"], overload=o["overload"]) if o.get("slot") is not None else
            tr(tl.peace("tabs_page.spells.cost_mana", o), mana=o["mana"], balance=o["balance"], overload=o["overload"]))
        price = tr("tabs_page.spells.price", n=sd.new_price(self.session, c)) if self.key == "buy" else ""
        self.info.setText(tr("tabs_page.spells.circle_info", price=price, cost=cost))


def damage_part(tr, part):
    """One damage part: "5d6 ogon'" (+ the flat part), x percent (Empower) or the maximum (Maximize)."""
    n, die, flat, dtype, pct, maxed, top = part
    base = tr("spell_damage.dice", n=n, die=die) + (tr("spell_damage.flat", n=flat) if flat else "")
    base = tr("spell_damage.part", dice=base, type=tr("damage_type." + dtype) if dtype else "").strip()
    if maxed:
        return tr("spell_damage.maxed", base=base, n=top * pct // 100)
    if pct != 100:
        return tr("spell_damage.percent", base=base, pct=pct)
    return base


def damage_text(tr, parts):
    return ", ".join(damage_part(tr, p) for p in parts)
