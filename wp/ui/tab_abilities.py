"""Package 62 (owner 2026-12-14): the tab "Abilities" and the ability damage / drain dialogs shared with the Injuries tab.

One row per ability: "Sila: 13 (+1)" in the colour of its mark (the theme tokens stat_good / stat_bad: a bonus only ->
green, anything lowering it -> red; the cell text colour), its hover (the Sources breakdown: base, race, every bonus by name, damage,
drain) and a click that opens its Sources; then the columns base, race, bonuses, damage, drain, modifier and a
Sources button. The buttons "Ability damage...", "Drain...", "Restore..." run edit_ability (the same command as the
sheet editor and the HP button "Take damage"); the numbers are read-only here, the base is edited in the sheet editor.
"""
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QPushButton

from wp.app import ability_hits as ah
from wp.app import number_tips as nt
from wp.app.ability_hits import ABILITIES
from wp.i18n import numbers as num
from wp.ui import dialogs
from wp.ui.flow_layout import fit_columns
from wp.ui.tab_pages import Page

MINUS = "\u2212"                       # the minus sign of the damage / drain columns
MAX_POINTS = 99                        # the spin box upper end of one hit (UI, not a rule)
MARK_NAME = {ah_mark: "stat_" + ah_mark for ah_mark in ("good", "bad")}


def mark_name(mark):
    """The objectName of a number label (QSS QLabel#stat_good / #stat_bad; "" -> the normal colour)."""
    return MARK_NAME.get(mark, "stat_value")


def tip(tr, session, ability, row):
    """The hover of one ability number: the Sources breakdown (base, bonuses by name, damage, drain)."""
    marks = ah.parts_text(tr, row)
    return nt.tip(tr, session, "ability:" + ability, name=tr("stat." + ability),
                  extra=(tr("ability_hit.marks", marks=marks),) if marks else ())


def open_sources(win, ability):
    from wp.ui.sources_dialog import open_sources as _open
    return None if win is None else _open(win, "ability:" + ability)


def open_hit(owner, kind, ability=None):
    """The dialog of one ability change (kind damage / drain / restore / undrain): ability, points (+ the text for
    damage and drain). owner: a page or block with .block / .win / .session / say(). Returns the dialog."""
    win, tr = owner_win(owner), owner_tr(owner)
    if win is None:
        return None
    types = [(a, tr("stat." + a)) for a in ABILITIES]
    dlg = dialogs.AmountDialog(win, tr, tr("ability_hit.title." + kind), MAX_POINTS, types,
                               with_note=kind in (ah.DAMAGE, ah.DRAIN))
    dlg.amount.setValue(1)
    if ability:
        dlg.choose(ability)
    dlg.accepted.connect(lambda: apply_hit(owner, dlg.values()[1], dlg.values()[0], kind, dlg.note_text()))
    owner.dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def owner_win(owner):
    block = getattr(owner, "block", owner)
    return getattr(block, "win", None)


def owner_tr(owner):
    win = owner_win(owner)
    return win.tr if win is not None else (lambda k, **kw: k)


def apply_hit(owner, ability, points, kind, note=""):
    block = getattr(owner, "block", owner)
    session = block.session
    if session is None or session.character is None or ability not in ABILITIES:
        return None
    r = session.dispatch("edit_ability", **ah.params(session.character, ability, points, kind, note))
    block._result(r)
    if r.ok:
        text = ah.hit_text(owner_tr(owner), r.info)
        if text:
            block.message.setText(text)
            block.message.setVisible(True)
            if block.win is not None:
                block.win.messages.append(text)
    return r


class AbilitiesPage(Page):
    TAB = "abilities"
    COLS = ("ability", "base", "race", "bonuses", "damage", "drain", "mod", "sources")
    ACTIONS = ("damage", "drain", "restore")
    NEEDS_ROW = False

    def __init__(self, block):
        super().__init__(block)
        self.dialog = None
        self.labels, self.marks = {}, {}
        self.table.cellClicked.connect(self.cell_clicked)

    def show_data(self, tr, s):
        table = dict(s.view("sheet")["ability_table"])
        rows = [a for a in ABILITIES if a in table]
        self.summary.setText(tr("tabs_page.abilities.summary"))
        texts = []
        for a in rows:
            r = table[a]
            texts.append((tr("tabs_page.abilities.row", stat=tr("stat." + a), value=r["current"], mod=signed(r["mod"])),
                          r["base"], signed(r["race"]), signed(r["bonuses"]), minus(r["damage"]), minus(r["drain"]),
                          signed(r["mod"]), ""))
        self.fill(rows, texts)
        colors = self._colors(s)
        self.labels, self.marks = {}, {}
        for i, a in enumerate(rows):
            r = table[a]
            it = self.table.item(i, 0)
            if r["mark"] and colors.get("stat_" + r["mark"]):
                it.setForeground(QColor(colors["stat_" + r["mark"]]))
            it.setToolTip(tip(tr, s, a, r))
            self.labels[a], self.marks[a] = it, mark_name(r["mark"])
            b = QPushButton(tr("tabs_page.abilities.sources"))
            b.setObjectName("small")
            b.setToolTip(tr("tabs_page.abilities.sources_hint", stat=tr("stat." + a)))
            b.clicked.connect(lambda _=False, ab=a: open_sources(self.block.win, ab))
            self.table.setCellWidget(i, len(self.COLS) - 1, b)
        fit_columns(self.table)
        tips = {"damage": "tabs_page.abilities.damage_hint", "drain": "tabs_page.abilities.drain_hint",
                "restore": "tabs_page.abilities.restore_hint"}
        for k, b in self.buttons.items():
            b.setToolTip(tr(tips[k]))

    def _colors(self, s):
        """The theme tokens of the marks (the same as the stats line QSS: stat_good / stat_bad)."""
        from wp.theme import qss
        win = self.block.win
        try:
            return qss.scaled(win.theme() if win is not None else s.theme(True), 1.0)
        except Exception:              # noqa: BLE001 - no theme: the normal colour
            return {}

    def cell_clicked(self, row, col):
        """A click on the ability name opens its Sources (the stats line does the same)."""
        if col == 0 and 0 <= row < len(self.rows):
            return open_sources(self.block.win, self.rows[row])
        return None

    def act(self, key):
        row = self.selected()
        kind = {"damage": ah.DAMAGE, "drain": ah.DRAIN, "restore": ah.RESTORE}[key]
        return open_hit(self, kind, row)


def signed(n):
    n = int(n)
    return num.signed(n) if n else "0"


def minus(n):
    n = int(n)
    return (MINUS + "%d" % n) if n else "0"
