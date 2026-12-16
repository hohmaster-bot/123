"""The fresh sweep of the interface (package 65, UI/DESIGN_SYSTEM.md section 15 stage 0): every control the player can
reach, read from the RUNNING window (PySide6 offscreen, Russian, dark), never from memory. Used by make_ui_inventory.py
(writes UI/INVENTORY.md and UI/inventory.json) and by check_ui_inventory.py (a control missing there = a failure).

How: the heavy demo character (pools, statuses, magic) in the editor mode and in combat; every main window block, every
tab, every top menu; every button is pressed ONCE (safe answers: no / empty / no file) and every dialog, popup menu and
page window that opens is read too (one level deeper again). Controls counted: buttons, check boxes, lists (combo),
text and number fields, sliders, tables, clickable numbers (labels / cells / tubes), tabs, menu entries. The system
questions (ask / ask_text / ask_int / ask_path / ask_choice) are read from the code (ast), as no window stays open.

A control = {id, area, kind, label, owner, file, count}: area = "block:<id>", "tab:<id>", "menu:<id>",
"window:<class or page>", "popup:<where>", "question"; id = area / owner class . attribute path (stable: no texts of
the character). Rows of data (one button per status, per spell ...) are ONE control with a count.
This module: the window without a screen, the stable names and what is read from the code; the walk itself is
ui_sweep.py (Run: python Wp_claude/tools/ui_sweep.py prints the list)."""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)

from PySide6.QtWidgets import (QAbstractButton, QAbstractSlider, QAbstractSpinBox, QApplication,  # noqa: E402
                               QCheckBox,
                               QFileDialog, QMenuBar,
                               QComboBox, QDialog, QLineEdit, QMenu, QRadioButton, QScrollBar, QTabBar, QTableView,
                               QTextEdit, QPlainTextEdit, QWidget, QListView, QAbstractItemView)
from PySide6.QtCore import Qt  # noqa: E402
import shiboken6  # noqa: E402


UI = "wp.ui."
QAPP = QApplication.instance() or QApplication([])
QUESTIONS = ("ask", "ask_text", "ask_int", "ask_path", "ask_choice", "info")
FIELDS = "\u043f\u043e\u043b\u044f \u0444\u043e\u0440\u043c\u044b"   # the fields of a data form: one entry
CALLING_DATA = ("wp/app/data/forms.json", "wp/app/data/purchases.json", "wp/ui/data/demo.json")   # name commands to run
LIST_ITEMS = 3                         # a list without a label is named by its first items
NUMBERS = ("Cell", "StripCell", "StateText", "StatCell")   # a number with its name: the click shows its sources
CLICK_CLASSES = ("ClickLabel", "Tube", "Note") + NUMBERS    # clickable numbers / marks that are not Qt buttons
DIGITS = re.compile(r"[+\-\u2212]?\d+")
STEP = re.compile(r"^[+\-\u2212]\d+$")    # "-1" / "+1" is the whole label of a step button: kept
DATA_ROWS = ("rows", "trigger_rows", "custom", "conditions", "combos", "widgets")     # dicts keyed by character data


def key_of(w):
    """The address of the Qt object (a Python wrapper is not stable)."""
    return shiboken6.getCppPointer(w)[0]


def tops():
    """Every window and popup menu that is alive now (the menus of the menu bar are the menu: areas)."""
    out = {}
    for x in QAPP.allWidgets():
        if isinstance(x, QDialog) or (isinstance(x, QMenu) and not isinstance(x.parentWidget(), QMenuBar)
                                      and not isinstance(x.parentWidget(), QMenu)):
            out[key_of(x)] = x
    return out


def pump(n=2):
    for _ in range(n):
        QAPP.processEvents()


# ------------------------------------------------------------------ the stable name of a widget
def _find(value, w, path, depth):
    """The attribute path of widget w inside a value (dict keys of data rows become *)."""
    if value is w:
        return path
    if depth <= 0:
        return None
    if isinstance(value, dict):
        rows = path.split(".")[-1] in DATA_ROWS
        for k, v in value.items():
            got = _find(v, w, "%s.%s" % (path, k if isinstance(k, str) and not rows else "*"), depth - 1)
            if got:
                return got
    elif isinstance(value, (list, tuple)):
        for v in value:
            got = _find(v, w, path + ".*", depth - 1)
            if got:
                return got
    return None


def _owner(w):
    """(owner object, attribute path) of the nearest wp.ui ancestor that keeps the widget, or (ancestor, "")."""
    first, p = None, w.parentWidget()
    while p is not None:
        if type(p).__module__.startswith(UI):
            first = first or p
            for attr, value in vars(p).items():
                if attr in ("win", "block", "session", "rows") and not isinstance(value, dict):
                    continue
                got = _find(value, w, attr, 4)
                if got:
                    return p, got
        p = p.parentWidget()
    return first, ""


def _kind(w):
    for cls, name in ((QCheckBox, "check"), (QRadioButton, "check"), (QAbstractButton, "button"), (QComboBox, "list"),
                      (QAbstractSpinBox, "number"), (QLineEdit, "text"), (QTextEdit, "text"),
                      (QPlainTextEdit, "text"), (QTableView, "table"), (QListView, "table")):
        if isinstance(w, cls):
            return name
    if isinstance(w, QAbstractSlider) and not isinstance(w, QScrollBar):
        return "slider"
    if type(w).__name__ in CLICK_CLASSES:
        return "click"
    return ""


def _inner(w):
    """A part of a bigger control (the field of a number box, the list of a combo, a header corner button)."""
    p = w.parentWidget()
    while p is not None:
        if isinstance(p, (QComboBox, QAbstractSpinBox)):
            return True
        if isinstance(p, (QAbstractItemView,)) and isinstance(w, QAbstractButton) and not w.text():
            return True
        if isinstance(p, QTabBar):
            return True
        p = p.parentWidget()
    return False


def clean(text):
    """A label without the numbers of the character and without html."""
    text = re.sub(r"<[^>]+>", "", text or "").replace("&", "").strip()
    return text if STEP.match(text) else DIGITS.sub("N", text.split("\n")[0])[:60]


def _label(w, owner, path=""):
    kind = _kind(w)
    if kind in ("button", "check"):
        return clean(w.text() or w.toolTip() or w.objectName())
    if type(w).__name__ in NUMBERS:
        return clean(w.caption.text() if hasattr(w, "caption") else w.text()) or w.nid
    if type(w).__name__ == "ClickLabel":
        return clean(w.text())
    if type(w).__name__ == "Tube":
        return "\u043a\u043e\u043b\u0431\u0430"
    from PySide6.QtWidgets import QFormLayout
    lay = w.parentWidget().layout() if w.parentWidget() is not None else None
    for form in ([lay] if isinstance(lay, QFormLayout) else []) + list(
            w.parentWidget().findChildren(QFormLayout) if w.parentWidget() is not None else ()):
        lab = form.labelForField(w)
        if lab is not None:
            return clean(lab.text())
    if path.startswith("widgets.") and "Dialog" in type(owner).__name__:
        return FIELDS
    if kind == "table" and isinstance(w, QTableView):
        return _header(w)
    text = w.placeholderText() if hasattr(w, "placeholderText") else ""
    if not text and isinstance(w, QComboBox):
        text = " / ".join(w.itemText(i) for i in range(min(LIST_ITEMS, w.count())))
    return clean(text or w.toolTip())


def _header(w):
    """A table is named by its column titles."""
    m = w.model()
    cols = [str(m.headerData(i, Qt.Horizontal) or "") for i in range(m.columnCount())] if m is not None else []
    return clean(", ".join(c for c in cols if c))


def _context(w):
    """The resource of a row of the resources block (hp / mana / ... / pool), else ""."""
    p = w
    while p is not None:
        rid = getattr(p, "rid", None)
        if isinstance(rid, str) and type(p).__module__.startswith(UI):
            return getattr(p, "kind", rid) if rid.startswith("pool") else rid
        p = p.parentWidget()
    return ""


_KNOWN = set()


def known_texts():
    """The interface texts (ru.json): a label that is not one of them is a name of the character's data."""
    if not _KNOWN:
        with open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as f:
            _KNOWN.update(clean(v) for v in json.load(f).values() if isinstance(v, str))
    return _KNOWN


def record(w, area):
    """One control record of a widget (see the module text)."""
    owner, path = _owner(w)
    cls = type(owner).__name__ if owner is not None else "-"
    mod = type(owner).__module__ if owner is not None else ""
    label, ctx = _label(w, owner, path), _context(w)
    kind = "fields" if label == FIELDS else _kind(w)
    if type(w).__name__ in NUMBERS:
        path = "cells." + getattr(w, "nid", "*")
    if cls == "TabFlow":
        path = "tab[%s]" % label
    name = path or "%s[%s]" % (kind, label if label in known_texts() else "*")
    parts = [x for x in (ctx, cls + "." + name) if x]
    return {"id": "%s/%s" % (area, "/".join(parts)), "area": area, "kind": kind, "label": label, "owner": cls,
            "file": mod.replace(".", "/") + ".py" if mod else ""}


def conditional(w):
    """A hidden control of the action lists of a page: shown for another row, mode or rule set."""
    _o, path = _owner(w)
    return path.split(".")[0] in ("buttons", "button_widgets", "w", "negative", "stance")


def controls(root, skip=()):
    """The control widgets of a tree: visible (a closed dialog of the tests counts as open) or conditional."""
    out = []
    if isinstance(root, (QFileDialog,)):       # the system file window: not ours, one entry (the windows list)
        return out
    for w in root.findChildren(QWidget):
        if not shiboken6.isValid(w) or not _kind(w) or _inner(w):
            continue
        if not w.isVisibleTo(root) and not conditional(w):
            continue
        if any(s is w or s.isAncestorOf(w) for s in skip):
            continue
        out.append(w)
    return out


# ------------------------------------------------------------------ read from the code: questions, windows, commands
def _sources(*folders):
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(ROOT, *folder.split("/"), "*.py"))):
            with open(path, encoding="utf-8") as f:
                yield os.path.relpath(path, ROOT).replace("\\", "/"), f.read()


def _first_key(node):
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) and isinstance(
                n.args[0].value, str) and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("tr", "_tr", "tr_"):
            return n.args[0].value
    return ""


def questions(tr):
    """Every system question of the code: {id: record}; area "question"."""
    out = {}
    for path, text in _sources("wp/ui", "wp/app"):
        for fn in [n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef)]:
            if path.endswith("window.py") and fn.name in QUESTIONS + ("ask_negative_state", "unsaved_answer"):
                continue
            for c in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
                attr = getattr(c.func, "attr", "")
                if attr not in QUESTIONS:
                    continue
                key = _first_key(c)
                cid = "question/%s:%s:%s" % (path, fn.name, attr)
                out[cid] = {"id": cid, "area": "question", "kind": attr, "label": clean(tr(key)) if key else "",
                            "owner": fn.name, "file": path, "count": 1}
    return out


def forms():
    """The data forms (wp/app/data/forms.json): one entry per form; its fields come from the data schema."""
    with open(os.path.join(ROOT, "wp", "app", "data", "forms.json"), encoding="utf-8") as f:
        ids = list(json.load(f)["forms"])
    return {"form/" + i: {"id": "form/" + i, "area": "form", "kind": "form", "label": i, "owner": "FormDialog",
                          "file": "wp/app/data/forms.json", "count": 1} for i in ids}


def dialog_classes():
    """The window classes of the code (a class the sweep never opened is a hole of the list)."""
    out = {}
    for path, text in _sources("wp/ui"):
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, ast.ClassDef) and any("Dialog" in ast.unparse(b) or ast.unparse(b) == "_Base"
                                                   for b in n.bases):
                out[n.name] = path
    out.pop("_Base", None)
    return out


def commands():
    """{command: files of wp/ui and wp/app (code and data) that name it}."""
    from wp.commands import REGISTRY
    texts = list(_sources("wp/ui", "wp/app"))
    for rel in CALLING_DATA:
        with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
            texts.append((rel, f.read()))
    out = {}
    for cmd in sorted(REGISTRY):
        pat = re.compile(r"[\"']%s[\"']" % re.escape(cmd))
        out[cmd] = tuple(p for p, t in texts if pat.search(t) and not p.endswith("journal_text.py"))
    return out
