"""Package 77 B: the player who uses everything. Player = the real window (PySide6 offscreen) driven only by its controls: a click,
a typed text, a choice, a menu entry. No Session call. Every use of a control is written down under its name in
Wp_claude/UI/inventory.json (tools/ui_scan.py makes the names) with what it changed: the character, the settings, the windows,
the shown texts. check() = a number or a fact expected from RULES against the one the window shows.
The scripts: p77_story.py (the game of a player from an empty program), p77_rest.py (every control the story did not need),
run_p77.py (runs them, writes tests/CHECK77_PLAY.md)."""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import traceback

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (ROOT, os.path.join(ROOT, "Wp_claude", "tools"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
SHOTS = os.path.join(ROOT, "Wp_claude", "tests", "ui_shots")

import ui_scan  # noqa: E402
import ui_sweep  # noqa: E402
from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import (QFileDialog, QAbstractButton, QAbstractSlider, QAbstractSpinBox, QApplication, QCheckBox,  # noqa: E402
                               QComboBox, QDialog, QLabel, QLineEdit, QMenu, QPlainTextEdit, QTableWidget, QTextEdit, QWidget)
import shiboken6  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
ASKS = ("ask", "ask_text", "ask_int", "ask_path", "ask_choice", "info")
SKIP_STATE = ("log", "log_seq")
WINDOWS = ("LiteWindow", "PageWindow", "CharacterSheet")     # windows that are not dialogs
SHORT = 5                       # so many changes of one use are written down

with open(os.path.join(ROOT, "Wp_claude", "UI", "inventory.json"), encoding="utf-8") as _f:
    INVENTORY = json.load(_f)
KNOWN = {c["id"]: c for c in INVENTORY["controls"]}


def pump(n=3):
    """The events, and the removed widgets really go (processEvents alone keeps them: thousands after a long session)."""
    for _ in range(n):
        QAPP.processEvents()
    QAPP.sendPostedEvents(None, QEvent.DeferredDelete)


def flat(value, path=""):
    """{path: value} of a stored record; the rows of a list by their id."""
    out = {}
    if isinstance(value, dict):
        for k, v in value.items():
            out.update(flat(v, "%s.%s" % (path, k) if path else str(k)))
    elif isinstance(value, list) and value and all(isinstance(x, dict) for x in value):
        for i, x in enumerate(value):
            rid = next((str(x[k]) for k in ("iid", "fid", "sid", "spid", "rid", "pid", "mid", "cid", "id", "nid", "jid", "name")
                        if x.get(k)), str(i))
            out[path + "[%s]" % rid] = "+"
            out.update(flat(x, path + "[%s]" % rid))
    else:
        out[path] = value if not isinstance(value, (list, dict)) else json.dumps(value, ensure_ascii=False)
    return out


def changes(a, b):
    out = []
    for k in b:
        if a.get(k, None) != b[k]:
            out.append("%s: %s -> %s" % (k, a.get(k, "-"), b[k]))
    out += ["%s: gone" % k for k in a if k not in b]
    heads = [c for c in out if "]: - -> +" in c or c.endswith("]: gone")]        # a new / gone row says it all
    names = [h.split("]")[0] + "]" for h in heads]
    return heads + [c for c in out if c not in heads and not any(c.startswith(n) for n in names)]


class Player(object):
    cover = {}                       # {control id: {"uses": n, "effects": [...], "steps": [...]}}: of all players
    commands = {}                    # {command: how many times it was done}
    rows = []                        # (step, what, expected, real, ok)
    errors = []
    unknown = {}                     # controls used that the inventory does not have

    def __init__(self, tag="p77", folder=None, size=(1920, 1080), language="ru"):
        self.tmp = folder or tempfile.mkdtemp(prefix="wp_p77_%s_" % tag)
        self.own = folder is None
        self.step, self.size, self.language = tag, size, language
        self.start()

    def start(self):
        """The program is started."""
        self.session = Session(os.path.join(self.tmp, "characters"), os.path.join(self.tmp, "settings"))
        self.win = MainWindow(self.session, quiet=True, system_dark=True)
        self.win.resize(*self.size)
        self.win.show()
        if self.language:
            self.win.set_setting("language", self.language)
        for name in ("getOpenFileName", "getSaveFileName"):        # the file windows of Windows: the player picks answer(path=...)
            setattr(QFileDialog, name, staticmethod(lambda *_a, **_k: (getattr(self.win, "answer_path", "") or "", "")))
        if self.session.list_characters():         # the start of the program (wp/ui/app.py): the last character
            from wp.ui.app import start_character
            start_character(self.win)
        pump()
        self._wrap()
        return self.win

    def restart(self):
        """The program is closed and started again on the same folders."""
        self.win.close()
        pump()
        self.win.deleteLater()
        pump()
        return self.start()

    def close(self):
        self.win.hide()
        self.win.deleteLater()
        pump()
        if self.own:
            shutil.rmtree(self.tmp, ignore_errors=True)

    # ------------------------------------------------------------ what happened
    def _wrap(self):
        """The questions of the program and the commands it ran are written down too."""
        for name in ASKS:
            old = getattr(self.win, name)

            def asked(*a, _old=old, _name=name, **kw):
                f = sys._getframe(1)
                path = os.path.relpath(f.f_code.co_filename, ROOT).replace("\\", "/")
                got = _old(*a, **kw)
                fn = f.f_code.co_name
                cid = "question/%s:%s:%s" % (path, fn, _name)
                while cid not in KNOWN and f.f_back is not None and f.f_code.co_name.startswith("<"):
                    f = f.f_back
                    cid = "question/%s:%s:%s" % (path, f.f_code.co_name, _name)
                self.note(cid, "asked; the answer %r" % (got,))
                return got
            setattr(self.win, name, asked)
        old_choice = self.win.ask_choice

        def choice(text, choices, *a, **kw):           # a question with named answers: the one the player pressed
            got = old_choice(text, choices, *a, **kw)
            keys = {k for k, _label in choices}
            for box in ("negative_ask", "unsaved"):
                cid = "window:choice_box:%s/%s" % (box, got)
                if cid in KNOWN and got in keys:
                    self.note(cid, "chosen")
            return got
        self.win.ask_choice = choice
        old_dispatch = self.session.dispatch

        def dispatch(command, **params):
            r = old_dispatch(command, **params)
            if r.ok:
                Player.commands[command] = Player.commands.get(command, 0) + 1
            return r
        self.session.dispatch = dispatch

    def state(self):
        ch = self.session.character
        if ch is None:
            return {}
        d = json.loads(cio.dumps(ch))
        d = d.get("character", d)
        return flat({k: v for k, v in d.items() if k not in SKIP_STATE})

    def settings_state(self):
        out = {}
        base = os.path.join(self.tmp, "settings")
        for folder, _dirs, files in os.walk(base):
            for f in files:
                if f.endswith(".json"):
                    try:
                        with open(os.path.join(folder, f), encoding="utf-8") as fh:
                            out.update(flat(json.load(fh), os.path.relpath(os.path.join(folder, f), base)))
                    except ValueError:
                        pass
        return out

    def tops(self):
        out = {}
        for x in QAPP.topLevelWidgets():
            if shiboken6.isValid(x) and x is not self.win and (isinstance(x, (QDialog, QMenu)) or type(x).__name__ in WINDOWS):
                if isinstance(x, QMenu) and not x.actions():
                    continue
                out[ui_scan.key_of(x)] = (x, x.isVisible(), x.isHidden())
        return out

    def snap(self, root):
        app = QAPP
        texts = [self.texts(self.win), self.win.statusBar().currentMessage()]
        if root is not None and shiboken6.isValid(root):
            texts.append(self.texts(root))
        return {"state": self.state(), "settings": self.settings_state(), "tops": self.tops(), "messages": len(self.win.messages),
                "texts": hashlib.md5("\n".join("|".join(t) if isinstance(t, list) else t for t in texts).encode("utf-8")).hexdigest(),
                "clip": app.clipboard().text(), "style": app.styleSheet() + self.win.styleSheet(), "size": self.win.size(),
                "undo": (self.session.can_undo, self.session.can_redo),
                "shown": self.win.isVisible()}

    @staticmethod
    def texts(root, cells=True):
        out = []
        for w in [root] + root.findChildren(QWidget):
            if w is not root and not w.isVisibleTo(root):
                continue
            if isinstance(w, QLabel):
                out.append(w.text())
            elif isinstance(w, QAbstractButton):
                out.append(w.text() + ("*" if w.isCheckable() and w.isChecked() else ""))
            elif isinstance(w, QLineEdit):
                out.append(w.text())
            elif isinstance(w, QComboBox):
                out.append(w.currentText())
            elif cells and isinstance(w, QTableWidget):
                for r in range(w.rowCount()):
                    for c in range(w.columnCount()):
                        it = w.item(r, c)
                        if it is not None:
                            out.append(it.text())
        return out

    def effect(self, a, b):
        out = ["character: " + x for x in changes(a["state"], b["state"])]
        out += ["settings: " + x for x in changes(a["settings"], b["settings"])]
        for k, (x, vis, hid) in b["tops"].items():
            if shiboken6.isValid(x) and (k not in a["tops"] or (vis and not a["tops"][k][1])):
                out.append("opened " + (ui_sweep.window_name(x) if not isinstance(x, QMenu) else "a menu of %d" % len(x.actions())))
        for k, (x, vis, _h) in a["tops"].items():
            if vis and (k not in b["tops"] or not b["tops"][k][1]):
                out.append("closed " + (ui_sweep.window_name(x) if shiboken6.isValid(x) else "a window"))
        out += ["message: " + m.replace("\n", " ")[:90] for m in self.win.messages[a["messages"]:]]
        if a["clip"] != b["clip"]:
            out.append("clipboard: " + b["clip"][:40])
        if a["style"] != b["style"]:
            out.append("the look changed")
        if a["shown"] != b["shown"]:
            out.append("the main window %s" % ("is shown" if b["shown"] else "is hidden"))
        if a["undo"] != b["undo"] and not out:
            out.append("undo / redo %s" % (b["undo"],))
        if a["texts"] != b["texts"] and not out:
            out.append("the shown texts changed")
        if a["size"] != b["size"]:
            out.append("the size changed")
        return out

    def note(self, cid, *effects):
        if cid not in KNOWN:
            Player.unknown.setdefault(cid, self.step)
        rec = Player.cover.setdefault(cid, {"uses": 0, "effects": [], "steps": []})
        rec["uses"] += 1
        for e in effects:
            if e not in rec["effects"] and len(rec["effects"]) < 12:
                rec["effects"].append(e)
        if self.step not in rec["steps"]:
            rec["steps"].append(self.step)

    def area(self, w):
        top = w.window()
        if top is self.win:
            for bid, b in self.win.blocks.items():
                if b is w or b.isAncestorOf(w):
                    if bid == "tabs":
                        for tid, page in b.pages.items():
                            if page is not None and (page is w or page.isAncestorOf(w)):
                                return "tab:" + tid
                    return "block:" + bid
            return "block:hint"
        if type(top).__name__ == "LiteWindow":
            return "lite:window"
        return "window:" + ui_sweep.window_name(top)

    def use(self, cid, fire, root=None):
        """One use of a control; what it changed. An exception of a slot = an error of the program."""
        a = self.snap(root)
        got = []

        def hook(t, v, tb):
            got.append("%s: %s" % (t.__name__, v))
            Player.errors.append((self.step, cid, "".join(traceback.format_exception(t, v, tb))[-900:]))
        old, sys.excepthook = sys.excepthook, hook
        try:
            fire()
            pump()
        except Exception as e:  # noqa: BLE001 - a crash is a finding, the player goes on
            hook(type(e), e, e.__traceback__)
        finally:
            sys.excepthook = old
        out = ["ERROR " + g for g in got] + self.effect(a, self.snap(root))
        self.note(cid, "; ".join(x[:150] for x in out[:SHORT]) or "nothing")
        self.last = out
        return out

    # ------------------------------------------------------------ the hands of the player
    def cid(self, w):
        return ui_scan.record(w, self.area(w))["id"]

    def click(self, w, button=Qt.LeftButton, modifiers=Qt.NoModifier, at=None, force=False):
        """A click with the mouse; a grey or hidden button cannot be pressed."""
        if not force and (not w.isEnabled() or not w.isVisibleTo(w.window())):
            raise RuntimeError("cannot press %s: %s" % (self.cid(w), "grey" if not w.isEnabled() else "hidden"))
        cid, top = self.cid(w), w.window()
        if isinstance(w, QAbstractButton) and button == Qt.LeftButton and modifiers == Qt.NoModifier and at is None:
            at = QPoint(min(8, w.width() // 2), w.height() // 2) if isinstance(w, QCheckBox) else w.rect().center()
        return self.use(cid, lambda: QTest.mouseClick(w, button, modifiers, at or w.rect().center()), top)

    def type(self, w, text, enter=False):
        """A text typed into a field."""
        cid, top = self.cid(w), w.window()

        def fire():
            if isinstance(w, (QPlainTextEdit, QTextEdit)):
                w.setFocus()
                w.selectAll()
                w.insertPlainText(text)
                return
            field = w.lineEdit() if isinstance(w, (QComboBox, QAbstractSpinBox)) else w
            field.setFocus()
            field.selectAll()
            QTest.keyClick(field, Qt.Key_Delete)
            QTest.keyClicks(field, text) if text.isascii() else field.insert(text)
            if enter:
                QTest.keyClick(field, Qt.Key_Return)
            elif isinstance(w, QAbstractSpinBox):
                w.interpretText()
        return self.use(cid, fire, top)

    def choose(self, w, value=None, index=None, text=None):
        """An entry of a list."""
        i = index if index is not None else (w.findData(value) if text is None else w.findText(text))
        if i < 0:
            raise RuntimeError("no choice %r in %s" % (value if text is None else text, self.cid(w)))

        def fire():
            w.setCurrentIndex(i)
            w.activated.emit(i)
        return self.use(self.cid(w), fire, w.window())

    def slide(self, w, value):
        return self.use(self.cid(w), lambda: w.setValue(value), w.window())

    def row(self, table, r):
        """A click on a row of a table or a list."""
        was = table.currentRow()

        def fire():
            if isinstance(table, QTableWidget):
                table.setCurrentCell(r, 0)
                table.cellClicked.emit(r, 0)
            else:
                table.setCurrentRow(r)
        out = self.use(self.cid(table), fire, table.window())
        if not out and shiboken6.isValid(table) and table.currentRow() != was:
            out = ["row %d picked" % r]
            self.note(self.cid(table), *out)
        return out

    def key(self, w, key, modifiers=Qt.NoModifier):
        QTest.keyClick(w, key, modifiers)
        pump()

    def menu(self, key):
        """An entry of the main menu."""
        a = self.win.actions[key]
        if not a.isEnabled():
            raise RuntimeError("the menu entry %s is grey" % key)
        owners = {ui_scan.key_of(m): k for k, m in self.win.menus.items()}
        name = next((owners[ui_scan.key_of(m)] for m in self.win.menus.values() if a in m.actions()), "bar")
        group = key.split(".")[0] if key.split(".")[0] in ("theme", "lang", "scale", "rule") else key
        cid = "menu:%s/%s" % (name, group)
        done = self.use(cid if cid in KNOWN else "menu:bar/" + group, a.trigger)
        if key == "new_character" and self.win.creation is not None:
            self.win.creation.pages[0].empty_character()     # package 82: the short way of the creation window
        return done

    def popup(self, menu, text=None, act=None, area=None):
        """An entry of a menu that opened (by its text or the entry itself)."""
        a = act or next((x for x in menu.actions() if ui_scan.clean(x.text()) == text or x.text() == text), None)
        if a is None or not a.isEnabled():
            raise RuntimeError("no menu entry %r among %s" % (text, [x.text() for x in menu.actions()]))
        label = ui_scan.clean(a.text())
        return self.use("popup:%s/%s" % (area, label if label in ui_scan.known_texts() else "*"), a.trigger)

    def editor(self, on=True):
        if self.win.actions["editor"].isChecked() != on:
            self.menu("editor")

    def answer(self, **kw):
        """What the player answers to the next questions: yes / text / number / path / choice / typed / self."""
        names = {"yes": "answer", "text": "answer_text", "number": "answer_int", "path": "answer_path", "choice": "answer_choice",
                 "typed": "answer_typed", "on_self": "answer_self"}
        for k, v in kw.items():
            setattr(self.win, names[k], v)

    def tab(self, tid):
        """A click on a tab (or its entry in "More")."""
        tabs = self.win.blocks["tabs"]
        if tabs.tab != tid:
            i = tabs.tabs.index(tid)
            b = tabs.bar.buttons[i]
            if b.isVisibleTo(self.win):
                self.click(b)
            elif i in tabs.bar.over:
                self.click(tabs.bar.more)
                self.popup(tabs.menu, text=self.win.tr("tab." + tid), area="tabs")
            else:
                raise RuntimeError("the tab %s is not there" % tid)
        pump()
        return tabs.pages[tid]

    # ------------------------------------------------------------ what the player sees
    @property
    def ch(self):
        return self.session.character

    def check(self, what, expected, real):
        ok = expected == real
        Player.rows.append((self.step, what, expected, real, ok))
        return ok

    def shot(self, name, w=None):
        pump()
        (w or self.win).grab().save(os.path.join(SHOTS, name + ".png"))

    def message(self):
        return self.win.messages[-1] if self.win.messages else ""


def _forms():
    """A saved form counts as a used control "form/<form>"."""
    from wp.app import forms
    old = forms.apply

    def apply(session, form, raws, *a, **kw):
        got = old(session, form, raws, *a, **kw)
        if got and all(r.ok for r in got):
            rec = Player.cover.setdefault("form/" + form, {"uses": 0, "effects": ["saved: %d command(s)" % len(got)], "steps": ["form"]})
            rec["uses"] += 1
        return got
    forms.apply = apply


_forms()


def export(path):
    """What this run covered: the parts of the walkthrough run one by one, run_p77.py puts them together."""
    data = {"cover": Player.cover, "commands": Player.commands, "rows": Player.rows, "errors": Player.errors, "unknown": Player.unknown}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def number(text):
    """The first number of a shown text ("+3", "-2", "12 / 14")."""
    m = re.search(r"[-\u2212+]?\d+", text or "")
    return int(m.group(0).replace(u"\u2212", "-")) if m else None
