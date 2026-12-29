"""The status window (package 56, owner 2026-12-08; RULES/buffs.md "Status window"): the menu Character > "Statuses",
an own window (page_window.PageWindow, page "statuses").

A source switcher (Active now / All / Class / Race / Spells / Quirk / Item / By hand / the player's own sources /
the status catalog / the statuses of the spell catalog) over one table: name, buff / debuff / timer, the state
(on, rounds left), the escape DC, the source. The hover of every row: the source, the effect text and lines, the
rounds left, the escape DC, the aftermath. Buttons (what the selected row allows, app/status_window.actions):
On / End (activate_status / remove_status: the same record the Class tab switches), Rounds... (set_status_duration),
Apply... (apply_status: the one field "when it ends", package 72: rounds or a picked end), Timer only... (apply_status timer / the
spell_status timer), On myself (spell_status: the rounds of the spell formula), Save as source... (package 57: a
catalog entry of the own source in the user catalog, app/status_window.save_as_source),
Edit (the short form statuses_own), Delete (delete_status). Every change is a Session command (D25).
"""
from PySide6.QtWidgets import QComboBox

from wp.app import status_window as sw
from wp.ui.end_field import ask_end, params
from wp.ui.tab_pages import Page

NEWLINE = "\n"


class StatusWindowPage(Page):
    TAB = "status_window"
    COLS = ("name", "kind", "state", "escape", "source")
    ACTIONS = ("on", "end", "rounds", "apply", "timer", "self", "star", "save", "edit", "delete")

    def __init__(self, block):
        super().__init__(block)
        self.source = QComboBox()
        self.source.currentIndexChanged.connect(lambda _i: self._show())
        self.extra.addWidget(self.source, 1)
        self.table.itemSelectionChanged.connect(self._enable)
        self._filling = False
        self.shown = ()

    # ------------------------------------------------------------ rows
    def current_source(self):
        return self.source.currentData() or sw.ACTIVE

    def set_source(self, source):
        i = self.source.findData(source)
        if i >= 0:
            self.source.setCurrentIndex(i)
        return i >= 0

    def show_status(self, sid):
        """Package 72: a click on a box of the main window: every status of the character, that one selected."""
        self.set_source(sw.ALL)
        i = next((i for i, r in enumerate(self.shown) if r.sid == sid), -1)
        if i >= 0:
            self.select(i)
        return i >= 0

    def source_label(self, tr, src):
        if src.startswith(sw.GROUP):
            return tr("status_window.source.group", name=src[len(sw.GROUP):])
        if src in sw.CATEGORIES + sw.sk.TABS:
            return tr("status_kind." + src)
        return tr("status_window.source." + src)

    def _sources(self, tr, s):
        cur = self.current_source()
        self._filling = True
        self.source.blockSignals(True)
        self.source.clear()
        for src in sw.sources(s):
            self.source.addItem(self.source_label(tr, src), src)
        i = self.source.findData(cur)
        self.source.setCurrentIndex(max(i, 0))
        self.source.blockSignals(False)
        self._filling = False

    def row_name(self, tr, r):
        """Package 63: the state below 0 HP by its words; every other row by its own name."""
        return tr("defense_row.state." + r.name) if r.place == sw.STATE else r.name

    def state_text(self, tr, r):
        if r.place == sw.STATE:            # package 63 (Q426): "poka KhP nizhe 0", the HP loss in the hover
            return tr("status_window.state.below_zero")
        if r.place in (sw.ENTRY, sw.SPELL_ENTRY) and r.sid is None:
            return tr("status_window.state.catalog")
        if r.place == sw.SPELL_ROW and r.sid is None:
            if r.nominal_rounds:           # package 58: the owner rule (more than 20 rounds = until ended)
                return tr("status_window.state.formula_long", n=r.rounds)
            return (tr("status_window.state.formula", n=r.rounds) if r.rounds is not None
                    else tr("status_window.state.until_end"))
        if not r.active:
            return tr("status_window.state.off")
        if r.duration == sw.TICKS:
            return tr("status_window.state.rounds", n=r.remaining)
        if r.nominal_rounds:
            return tr("status_window.state.nominal")
        return tr("status_window.state.on_" + (r.duration if r.duration in sw.PICKED_ENDS else "infinite"))

    def kind_text(self, tr, kind):
        return tr("status_window.kind." + (kind or "none"))

    def place_text(self, tr, r):
        if r.place == sw.SHEET:
            label = tr("status_kind." + r.category)
            return label + (" / " + r.group if r.group else "")
        return tr("status_window.place." + r.place)

    def tip(self, tr, r):
        if r.place == sw.STATE:
            return NEWLINE.join([tr("status_window.tip.source", src=self.place_text(tr, r)),
                                 tr(sw.state_tip(self.session.character, r.name)), tr("defense_row.tip_negative")])
        lines = [tr("status_window.tip.source", src=self.place_text(tr, r) + (" (%s)" % r.source if r.source else "")),
                 tr("status_window.tip.kind", kind=self.kind_text(tr, r.kind)),
                 tr("status_window.tip.state", state=self.state_text(tr, r))]
        long_n = r.nominal_rounds
        if long_n:                         # package 58: "dlitel'nost': 1 chas/ur. (uslovno beskonechno)"
            lines.append(tr("statuses.nominal_tip", text=r.duration_text or tr("statuses.nominal_rounds", n=long_n),
                            n=long_n))
        if r.escape_dc:
            lines.append(tr("status_window.tip.escape", dc=r.escape_dc))
        if r.aftermath is not None:
            lines.append(tr("status_window.tip.aftermath_ask" if r.aftermath[1] else "status_window.tip.aftermath",
                            name=r.aftermath[0]))
            if r.aftermath_rule:           # package 57: the duration of the aftermath (x lasted: the numbers)
                lines.append(tr("status_window.tip.aftermath_rule." + r.aftermath_rule, n=r.aftermath_n,
                                lasted=r.lasted, total=r.aftermath_rounds if r.aftermath_rounds is not None else 0))
        if r.place == sw.SHEET and r.lasted:
            lines.append(tr("status_window.tip.lasted", n=r.lasted))
        if r.text:
            lines.append(r.text)
        if r.effects:
            lines.append(tr("status_window.tip.effects", list="; ".join(r.effects)))
        elif r.kind == sw.TIMER:
            lines.append(tr("status_window.tip.timer"))
        return NEWLINE.join(lines)

    def show_data(self, tr, s):
        if self._filling:
            return
        self._sources(tr, s)
        src = self.current_source()
        rows = sw.rows(s, src)
        self.shown = rows
        self.summary.setText(tr("status_window.summary", source=self.source_label(tr, src), n=len(rows),
                                active=sum(1 for x in s.character.statuses if x.active)))
        self.fill(list(rows), [(self.row_name(tr, r), self.kind_text(tr, r.kind), self.state_text(tr, r), r.escape_dc,
                                self.place_text(tr, r)) for r in rows])
        for i, r in enumerate(rows):
            t = self.tip(tr, r)
            for c in range(len(self.COLS)):
                self.table.item(i, c).setToolTip(t)
        self._enable()

    def _enable(self):
        allowed = sw.actions(self.selected())
        for k, b in self.buttons.items():      # only what the selected row allows is shown (a disabled one looks alike)
            b.setEnabled(k in allowed)
            b.setVisible(k in allowed)

    # ------------------------------------------------------------ actions
    def _ask_rounds(self, label_key, default=0, **kw):
        win = self.block.win
        if win is None:
            return None
        return win.ask_int(self._tr("status_window.title"), self._tr(label_key, **kw), default)

    def act(self, key):
        r = self.selected()
        if r is None or key not in sw.actions(r):
            return None
        if key == "on":
            ticks = None
            if r.duration == sw.TICKS and not r.full_ticks:
                how = ask_end(self.block.win, r.name)      # package 72 D: the one field, by hand by default
                if how is None:
                    return None
                if not how["full_ticks"]:
                    got = self.run("edit_entry", collection="statuses", oid=r.sid, **how)
                    if not got.ok:
                        return got
                ticks = how["full_ticks"] or None
            return self.run("activate_status", sid=r.sid, ticks=ticks)
        if key == "star":
            return self.run("set_status_favorite", sid=r.sid, value=not r.favorite)
        if key == "end":
            return self.run("remove_status", sid=r.sid)
        if key == "rounds":
            n = self._ask_rounds("status_window.ask.rounds", r.remaining, name=r.name)
            return None if n is None else self.run("set_status_duration", sid=r.sid, remaining=n)
        if key == "self":
            return self.run("spell_status", spid=r.spid, index=r.index)
        if key == "timer" and r.place == sw.SPELL_ROW and r.rounds is not None:
            return self.run("spell_status", spid=r.spid, index=r.index, timer=True)
        if key in ("apply", "timer"):
            own = (r.duration, r.full_ticks) if r.duration != sw.TICKS or r.full_ticks else ()
            how = ask_end(self.block.win, r.name, *own)    # package 72 D: its own end is offered, else by hand
            if how is None:
                return None
            if r.place == sw.SPELL_ROW:
                return self.run("spell_status", spid=r.spid, index=r.index, timer=True, **params(how))
            return self.run("apply_status", entry=r.entry, timer=key == "timer",
                            source="spell:catalog:" + r.source if r.place == sw.SPELL_ENTRY else "", **params(how))
        if key == "save":
            return self.save_group(r)
        if key == "edit":
            from wp.ui.form_dialog import open_form
            win = self.block.win
            return None if win is None else open_form(win, "statuses_own", r.sid, title=self._tr("status_window.edit"))
        if key == "delete":
            return self.run("delete_status", sid=r.sid)
        return None

    def save_group(self, r):
        win = self.block.win
        if win is None:
            return None
        name = win.ask_text(self._tr("status_window.title"), self._tr("status_window.ask.group", name=r.name)).strip()
        if not name:
            return None
        res = self.block.step(sw.save_as_source(self.session or self.block.session, r, name))   # pkg 57: the catalog
        self._show()
        self.set_source(sw.GROUP + name)
        return res
