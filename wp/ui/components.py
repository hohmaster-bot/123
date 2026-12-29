"""The component kinds and states of the style sheet (package 67; UI/DESIGN_SYSTEM.md 10.9, UI/DESIGN_ADDENDUM_1.md 9).

Buttons: no kind = secondary (an outline), kind(b, PRIMARY) = the 1-2 main actions of a block (the accent fill),
kind(b, DANGER) = remove / delete / reset (the danger text), kind(b, SEGMENT) = one part of a filter (checkable; the
chosen one has a line under it). by_key(b, key) takes the kind from data/button_kinds.json (the button's own key), so
"remove" looks the same everywhere. `small` = the caption font and narrow sides; the height stays that of any button.
say(label, text, state): a message line with its state: colour + sign + text (colour is never the only sign).
state(widget, name): the error / warning / success border of a field ("" = normal).
tabular(font), tabular_app(): digits of one width (the OpenType feature tnum). readable_families(names): no Light / Thin faces.
"""
import io
import json
import os

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from wp.i18n import numbers as num
from wp.theme import qss, themes

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "button_kinds.json")
KIND, STATE = "kind", "state"
PRIMARY, DANGER, SEGMENT = "primary", "danger", "segment"
ERROR, WARNING, SUCCESS = "error", "warning", "success"
THIN = ("light", "thin", "hairline")   # the font faces never offered (addendum 5)
TNUM = "tnum"


def load(path=DATA):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


KINDS = load()


def mark(token):
    """The sign that stands beside a colour (theme_schema.json "marks"): the same colour for an eye that mixes colours up
    still has its own sign and its name."""
    return themes.SCHEMA["marks"][token][1]


def repolish(w):
    w.style().unpolish(w)
    w.style().polish(w)
    return w


def _set(w, name, value):
    if (w.property(name) or "") != value:
        w.setProperty(name, value)
        repolish(w)
    return w


def kind(button, name):
    return _set(button, KIND, name)


def kind_of(key):
    """The kind of a button by its key ("remove" -> danger); "" = secondary."""
    return next((k for k in (PRIMARY, DANGER, SEGMENT) if key in KINDS[k]), "")


def deletes(key):
    """Does the button of this key delete something: it is red and stands apart (package 96, point 5)."""
    return str(key).rpartition(":")[2] in ("delete", "remove", "trigger_delete") and not str(key).startswith("drop:")


def by_key(button, key, small=True):
    if small:
        button.setObjectName("small")
    return kind(button, kind_of(key))


WORDS = {"tr": None}                   # the translation of the window (ns_look.words)


def grey(button, on, key, **params):
    """The one way to switch a button off (package 96, point 5): while it is grey its hover begins with the reason, the text "why.<key>"."""
    said, own = button.property("said_tip"), button.toolTip()
    own = button.property("own_tip") if said is not None and own == said else own
    button.setEnabled(bool(on))
    why = "" if on or WORDS["tr"] is None else WORDS["tr"]("why." + key, **params)
    button.setProperty("own_tip", own or "")
    button.setToolTip("\n".join(x for x in (why, own) if x))
    button.setProperty("said_tip", button.toolTip())


def state(widget, name=""):
    return _set(widget, STATE, name)


def say(label, text, name=""):
    """A message line: the sign of the state before the text; an empty text has no state."""
    name = name if text else ""
    sign = KINDS["signs"].get(name, "")
    text = num.pretty(text)
    label.setText("%s %s" % (sign, text) if sign else text)
    return state(label, name)


def outdated(label, character):
    """Package 89B: a message line speaks of the hero as he was when it was said: after his next change it goes away
    ("choose the damage of Alpha" stood under the tab after the choice was made). Called by the refresh of its block."""
    text = label.text()
    if text and getattr(label, "said_text", None) == text and label.said_of is not character:
        say(label, "")
        label.hide()
    label.said_text, label.said_of = label.text(), character


def drop_focus(root):
    """Before the buttons of `root` are built anew (package 85): a focused one that goes away hands the focus on, and
    a scroll area scrolls to whoever takes it - the list of attacks jumped to its end after a press."""
    f = QApplication.focusWidget()
    if f is not None and root.isAncestorOf(f):
        f.clearFocus()


def danger_color(session, win):
    """The danger TEXT colour of the active theme (a rich-text tooltip has no style sheet)."""
    theme = win.theme() if win is not None else session.theme()
    return qss.all_colors(theme, qss.fallback_of(theme))["button_danger_text"]


def warning_color(session, win):
    """The colour of a warning in a table cell (a price that cannot be paid)."""
    theme = win.theme() if win is not None else session.theme()
    return qss.all_colors(theme, qss.fallback_of(theme))["warning"]


def good_color(session, win):
    """The colour of a good number of the active theme (a table cell)."""
    theme = win.theme() if win is not None else session.theme()
    return qss.all_colors(theme, qss.fallback_of(theme))["stat_good"]


def tabular(font):
    out = QFont(font)
    out.setFeature(QFont.Tag(TNUM), 1)
    return out


def tabular_app():
    """Every widget of the program (a widget takes the features of the APPLICATION font, not of its window's font)."""
    app, tag = QApplication.instance(), QFont.Tag(TNUM)
    if not app.font().isFeatureSet(tag):
        app.setFont(tabular(app.font()))


def readable_families(names):
    return tuple(n for n in names if not any(t in n.lower().split() for t in THIN))
