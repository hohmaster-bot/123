"""Package 62 PART 2: EVERY BUTTON. On a copy of Klementin (Russian, dark), the sweep opens every tab of the main
window, every page window and every main menu item, and presses every enabled button / menu item once (safe answers:
"no" to every question, empty text, no file). For each press it records: an exception (sys.excepthook: PySide prints
a slot exception through it), a raw i18n key or an English word in the texts it shows (spell names / spell schools
allowed: they stay English, Q445), and a SILENT press (no message, no dialog, no menu, no journal line, no change of
the character, the window texts or the status bar).
Writes Wp_claude/tests/BUTTON_SWEEP_62.md. Not in run_all (a discovery run, a few minutes).
Run: python Wp_claude/tests/walkthrough/button_sweep.py
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import wt_kit as k  # noqa: E402
from wt_kit import pump  # noqa: E402
from wt_62 import klementin  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QMenu, QTabBar,  # noqa: E402
                               QWidget)
import shiboken6  # noqa: E402

OUT = os.path.join(k.ROOT, "Wp_claude", "tests", "BUTTON_SWEEP_62.md")
SKIP_ACTIONS = ("quit", "exit", "close_character")      # would end the run (the sweep window must stay)
CLOSE_TICK_MS = 50                                      # a modal / popup left open is closed by this timer
ERRORS = []


def _hook(etype, value, tb):
    import traceback
    ERRORS.append("".join(traceback.format_exception_only(etype, value)).strip()[:200])
    sys.stderr.write("".join(traceback.format_exception(etype, value, tb)))


def _closer():
    app = QApplication.instance()
    w = app.activePopupWidget()
    if w is not None:
        w.close()
    m = app.activeModalWidget()
    if m is not None and isinstance(m, QDialog):
        m.reject()


def _objects():
    return {id(w): w for w in QApplication.allWidgets() if isinstance(w, (QDialog, QMenu))}


def _texts_hash(win):
    return hashlib.md5("\n".join(k.widget_texts(win, True)).encode("utf-8")).hexdigest()


def _state(kit):
    from wp.storage import character_io as cio
    ch = kit.session.character
    return hashlib.md5(cio.dumps(ch).encode("utf-8")).hexdigest() if ch is not None else ""


def _snapshot(kit, root):
    win = kit.win
    return {"msgs": len(win.messages), "objs": set(_objects()), "state": _state(kit),
            "texts": _texts_hash(root), "status": win.statusBar().currentMessage(),
            "pages": set(win.page_windows), "clip": QApplication.clipboard().text(),
            "look": _look(win), "checks": _checks(root)}


def _look(win):
    """The visual state: the style sheets and the font (a theme / a zoom changes only these)."""
    app = QApplication.instance()
    return hashlib.md5((app.styleSheet() + win.styleSheet() + app.font().toString() + win.font().toString())
                       .encode("utf-8")).hexdigest()


def _checks(root):
    """The checked toggles (a filter button that shows the same rows still switches its state)."""
    return tuple(b.isChecked() for b in root.findChildren(QAbstractButton) if b.isCheckable())


def _allowed(kit):
    """The English the sweep accepts: the spell names and schools (spell data stays English)."""
    words = set()
    v = kit.session.view("spells") if kit.session.character is not None else {}
    for sp in v.get("spells", ()):
        words.update(str(getattr(sp, a, "")) for a in ("name", "school"))
    return words


def _new_texts(kit, before):
    out = list(kit.win.messages[before["msgs"]:])
    for oid, w in _objects().items():
        if oid not in before["objs"] and shiboken6.isValid(w):
            if isinstance(w, QMenu):
                out += [a.text() for a in w.actions() if a.text()]
            else:
                out += k.widget_texts(w)
    return out


def press(kit, label, fire, root, allowed, results):
    """Press one control; record (label, problems)."""
    kit.win.answer, kit.win.answer_text, kit.win.answer_path = False, "", ""
    n_err = len(ERRORS)
    before = _snapshot(kit, root)
    try:
        fire()
    except Exception as e:  # noqa: BLE001 - a crash of a press is a finding
        _hook(type(e), e, e.__traceback__)
    pump()
    after = _snapshot(kit, root)
    problems = ["exception: " + x for x in ERRORS[n_err:]]
    texts = _new_texts(kit, before)
    bad = [b for b in k.ru_problems(texts) if b.split(": ", 1)[-1] not in allowed]
    problems += bad
    reacted = any(before[x] != after[x] for x in before)
    if not reacted:
        problems.append("silent")
    for oid, w in _objects().items():
        if oid not in before["objs"] and shiboken6.isValid(w):
            w.close()
    for pid in after["pages"] - before["pages"]:
        if pid in kit.win.page_windows and pid != "statuses":
            kit.win.page_windows[pid].close()
    results.append((label, problems))


def _buttons(root):
    out = []
    for b in root.findChildren(QAbstractButton):
        if isinstance(b.parentWidget(), QTabBar):
            continue
        if b.isVisibleTo(root) and b.isEnabled() and (b.text() or b.toolTip()):
            out.append(b)
    return out


def _name(b):
    return (b.text() or b.toolTip() or b.objectName()).replace("\n", " ")[:40]


def sweep_root(kit, area, root, allowed, results, seen, once=None):
    """once = the set of the buttons that stand beside the tabs (package 70: the header, the resources, the actions ... are
    always on the screen): they are pressed on the first tab only, a window they open is already there on the next one."""
    work = kit.win.blocks["tabs"]
    for b in _buttons(root):
        key = (area, _name(b), type(b.parentWidget()).__name__)
        if once is not None and shiboken6.isValid(b) and not work.isAncestorOf(b):
            if key[1:] in once:
                continue
            once.add(key[1:])
        if key in seen or not shiboken6.isValid(b) or not b.isVisibleTo(root) or not b.isEnabled():
            continue
        seen.add(key)
        if b.menu() is not None:
            for a in b.menu().actions():
                if a.isEnabled() and a.text():
                    press(kit, "%s: %s > %s" % (area, _name(b), a.text()), a.trigger, root, allowed, results)
            continue
        press(kit, "%s: %s" % (area, _name(b)), b.click, root, allowed, results)


def sweep_tabs(kit, results):
    once = set()
    for tab in list(kit.win.blocks["tabs"].tabs) + ["rest"]:
        klementin(kit)
        allowed = _allowed(kit)
        page = kit.tab(tab)
        if page is not None and getattr(page, "table", None) is not None and page.table.rowCount():
            page.table.selectRow(0)
            pump()
        sweep_root(kit, "tab %s" % tab, kit.win, allowed, results, set(), once)


def sweep_menu(kit, results):
    klementin(kit)
    allowed = _allowed(kit)
    for key, act in sorted(kit.win.actions.items()):
        if key in SKIP_ACTIONS or not act.isEnabled() or not act.text():
            continue
        press(kit, "menu: %s" % act.text().replace("&", ""), act.trigger, kit.win, allowed, results)
        if kit.session.character is None or kit.session.character.name != klementin_name(kit):
            klementin(kit)
        for pid, pw in list(kit.win.page_windows.items()):
            if pw.isVisible() and ("page", pid) not in DONE_PAGES:
                DONE_PAGES.add(("page", pid))
                sweep_root(kit, "window %s" % pid, pw, allowed, results, set())
                pw.close()


DONE_PAGES = set()
_NAME = []


def klementin_name(kit):
    return _NAME[0] if _NAME else ""


def write(results):
    total = len(results)
    crash = [r for r in results if any(p.startswith("exception") for p in r[1])]
    raw = [r for r in results if any(p.startswith("key:") for p in r[1])]
    eng = [r for r in results if any(p.startswith("latin:") for p in r[1])]
    silent = [r for r in results if "silent" in r[1]]
    ok = [r for r in results if not r[1]]
    lines = ["# Package 62: every button (BUTTON_SWEEP_62)", "",
             "Generated by Wp_claude/tests/walkthrough/button_sweep.py on a copy of Klementin (Russian, dark): every "
             "tab of the main window, every page window opened from the menu and every main menu item; every enabled "
             "button / menu item pressed once with safe answers (no to every question, empty text, no file).", "",
             "Summary: presses %d; clean %d; exception %d; raw key %d; English %d; silent %d." % (
                 total, len(ok), len(crash), len(raw), len(eng), len(silent)), "",
             "A SILENT press changed nothing visible with the safe answers (no message, dialog, menu, journal line, "
             "character change, window text, style / font, toggle state): often a question answered no or an empty "
             "text (a correct cancel), so each one is checked by hand in PACKAGE62_REPORT.md. English: proper names "
             "(module names, font names, the language's own name) are listed but are not wrong texts.", "",
             k.table([(lbl, "; ".join(p)) for lbl, p in results if p], ("control", "problems")), ""]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return total, len(ok), len(crash), len(raw), len(eng), len(silent)


def run():
    sys.excepthook = _hook
    timer = QTimer()
    timer.timeout.connect(_closer)
    timer.start(CLOSE_TICK_MS)
    kit = k.Kit("sweep")
    results = []
    try:
        klementin(kit)
        _NAME.append(kit.session.character.name)
        sweep_tabs(kit, results)
        sweep_menu(kit, results)
    finally:
        timer.stop()
        kit.close()
    return results


if __name__ == "__main__":
    res = run()
    print("button sweep: presses %d, clean %d, exception %d, raw key %d, English %d, silent %d" % write(res))
