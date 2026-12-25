"""Package 62 (release candidate check, unreachable function): the short rest options of RULES/rest.md in the window.

Until package 62 the Rest tab listed the options (heal, charges, spirit, ability damage, pain, mana, divine slots) with
their BP price, but "Short rest" ran only the free gains: no option could be bought. The dialog shows the free gains
(+1 BP, the free heal) and one counter per option the rest view offers; ability damage has one counter per damaged
ability ("1 stat - 1 BP": DAMAGE only, never the drain); mana asks the amount the master gives; a divine slot asks the
circle. OK runs ONE command short_rest(spends=...) (journal, undo); the core prices and refuses (not enough BP ...),
the window shows the refusal. Nothing to restore and nothing changed: the status bar says so (not silent).
Non-blocking like wp/ui/dialogs.py: in tests (window.quiet) it is built, not shown.
"""
from PySide6.QtWidgets import QLabel, QSpinBox

from wp.app.ability_hits import ABILITIES
from wp.ui.dialogs import _Base

COUNT_MAX = 20                         # the spin box upper end of one option (UI, not a rule)
AMOUNT_MAX = 1000                      # the mana amount / the circle spin box upper end (UI, not a rule)
REPEATABLE = ("heal",)                 # package 63 (rest.md, Q446 changed): only the heal more than once per rest
STAT, MANA, DIVINE = "stat", "mana", "divine"


class ShortRestDialog(_Base):
    def __init__(self, win, tr, view, abilities):
        super().__init__(win, tr("tabs_page.rest.short"), tr)
        self.win = win
        note = QLabel(tr("rest_dialog.free", heal=view["free_heal"]))
        note.setWordWrap(True)
        self.form.addRow(note)
        for line in notes(tr, view):
            own = QLabel(line)
            own.setObjectName("rest_note")
            own.setWordWrap(True)
            self.form.addRow(own)
        self.counts, self.stats, self.mana, self.circle = {}, {}, None, None
        for opt, cost in view["options"]:
            label = tr("rest_dialog.option", name=tr("tabs_page.rest.option." + opt), cost=cost)
            if opt == STAT:
                for a in ABILITIES:
                    dmg = int(abilities.get(a, {}).get("damage", 0))
                    if dmg:
                        box = QSpinBox()
                        box.setRange(0, 1)     # package 63: one point of ONE ability, once per rest
                        box.valueChanged.connect(self._lock_stats)
                        self.stats[a] = box
                        self.form.addRow(tr("rest_dialog.stat", stat=tr("stat." + a), cost=cost), box)
                continue
            if opt == MANA:
                self.mana = QSpinBox()
                self.mana.setRange(0, AMOUNT_MAX)
                self.form.addRow(tr("rest_dialog.mana", cost=cost), self.mana)
                continue
            if opt == DIVINE:
                self.circle = QSpinBox()
                self.circle.setRange(0, AMOUNT_MAX)
                self.form.addRow(tr("rest_dialog.divine", cost=cost), self.circle)
                continue
            box = QSpinBox()
            box.setRange(0, COUNT_MAX if opt in REPEATABLE else 1)
            self.counts[opt] = box
            self.form.addRow(label, box)
        hint = QLabel(tr("rest_dialog.hint"))
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        self.form.addRow(hint)
        self.setup_size(win, "amount")

    def _lock_stats(self, *_):
        """Package 63 (rest.md, Q446 changed): the ability damage option is once per rest: when one ability is
        picked, the others are greyed with the hover "uzhe vzyato v etom otdykhe"."""
        picked = [a for a, box in self.stats.items() if box.value()]
        for a, box in self.stats.items():
            taken = bool(picked) and a not in picked
            box.setEnabled(not taken)
            box.setToolTip(self.tr_("rest_dialog.taken") if taken else "")

    def taken(self):
        """The ability rows greyed as taken (tests, the button sweep)."""
        return tuple(a for a, box in self.stats.items() if not box.isEnabled())

    def spends(self):
        """The spends of short_rest in the order of the rest view."""
        out = []
        for opt, box in self.counts.items():
            out += [(opt, {})] * int(box.value())
        for a, box in self.stats.items():
            out += [(STAT, {"stat": a})] * int(box.value())
        if self.mana is not None and self.mana.value():
            out.append((MANA, {"mana_amount": int(self.mana.value())}))
        if self.circle is not None and self.circle.value():
            out.append((DIVINE, {"circle": int(self.circle.value())}))
        return tuple(out)


def notes(tr, view):
    """The rules of the player's own abilities at a rest (package 87B): a sentence each, nothing is counted."""
    return tuple(tr("rest_dialog.note", name=name, text=text) for name, text in view.get("notes", ()))


def long_rest_text(tr, info):
    """Package 63 (owner 2026-12-14, Q444 changed): the long rest message names the round statuses it ended."""
    ended = tuple((info or {}).get("ended", ()))
    return tr("rest_dialog.long_ended", names=", ".join(ended)) if ended else tr("rest_dialog.long_done")


def run_long_rest(page):
    """The Rest tab button "Dolgij otdykh": one long_rest command; the message lists the statuses it ended."""
    r = page.run("long_rest")
    win = page.block.win
    if win is not None and r is not None and r.ok:
        text = " ".join((long_rest_text(page._tr, getattr(r, "info", None)),) + notes(page._tr, page.session.view("rest")))
        win.status(text)
        win.messages.append(text)
    return r


def open_short_rest(page):
    """The Rest tab button: the dialog when there is an option to buy, else the free gains at once."""
    s, win = page.session, page.block.win
    view = s.view("rest")
    if not view["options"] or win is None:
        n = len(s.character.log)
        r = page.run("short_rest")
        if win is not None and r is not None and r.ok and len(s.character.log) == n:
            win.status(page._tr("rest_dialog.nothing"))      # package 62 (the sweep): never a silent button
            win.messages.append(page._tr("rest_dialog.nothing"))
        return r
    table = dict(s.view("sheet")["ability_table"])
    dlg = ShortRestDialog(win, page._tr, view, table)
    dlg.accepted.connect(lambda: page.run("short_rest", spends=dlg.spends()))
    page.dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
