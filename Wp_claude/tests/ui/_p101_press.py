"""Package 101, A4: every button of a card is pressed once. pressed(session, window, open_it) -> the keys of the buttons that changed nothing
and said nothing: no record, no text, no other card, no window, no page. ASCII only."""
import _ns_kit as nsk
import shiboken6
from PySide6.QtWidgets import QApplication

from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import roll_copy as rc


def words_of(w):
    """What a card shows: its buttons, fields, rows."""
    if w is None or not shiboken6.isValid(w) or getattr(w, "closed", False):
        return None
    return (tuple((k, b.text(), b.isChecked()) for k, b in w.buttons.items() if shiboken6.isValid(b)), tuple(w.fields), tuple(w.rows), tuple(w.notes))


class Copied:
    """The clipboard of the test."""
    text, n = "", 0

    def setText(self, text):
        self.n += 1
        self.text = "%d:%s" % (self.n, text)


def seen(s, w):
    if not isinstance(getattr(w, "clipboard", None), Copied):
        w.clipboard = Copied()
    tabs = w.blocks["tabs"]
    tops = tuple(sorted(id(x) for x in QApplication.topLevelWidgets() if not isinstance(x, nc.Card) and shiboken6.isValid(x)))
    return (s.character, s.editor_mode, len(w.messages), rc.clipboard(w).text, tops, words_of(getattr(w, "card", None)), tabs.tab,
            id(getattr(w, "form_dialog", None)), id(getattr(w, "dialog", None)), getattr(tabs, "dialog", None) and id(tabs.dialog),
            len(s.journal_rows()) if hasattr(s, "journal_rows") else 0)


def buttons(card):
    return [k for k, b in card.buttons.items() if shiboken6.isValid(b) and b.isEnabled() and isinstance(b, nk.Button)]


def silent(s, w, open_it, skip=()):
    """The keys whose press did nothing at all; open_it() -> the card, opened anew for each key."""
    start, bad = s.character, []
    card = open_it()
    keys = buttons(card) if card is not None else ["no card"]
    for key in keys:
        if key in skip:
            continue
        s.character = start
        card = open_it()
        nsk.settle(1)
        if card is None or key not in card.buttons:
            bad.append(key)
            continue
        was = seen(s, w)
        card.buttons[key].click()
        nsk.settle(1)
        if seen(s, w)[:5] == was[:5] and seen(s, w)[6:] == was[6:] and words_of(getattr(w, "card", None)) in (was[5], None):
            bad.append(key)
        if getattr(w, "card", None) is not None and shiboken6.isValid(w.card):
            w.card.close()
    s.character = start
    return bad
