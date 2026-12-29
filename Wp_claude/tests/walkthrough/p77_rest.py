"""Package 77 B: every control of UI/inventory.json is used once on the heavy character and what it changed is read back.
A robot, not a player: it opens an area the way ui_sweep.py found it, chooses a row, uses ONE control with a sensible
answer, writes the effect down, then puts the character and the settings back. The story (p77_story.py) checks the MEANING
of the main ones; this file proves that nothing is dead and nothing crashes.
Run: python Wp_claude/tests/walkthrough/p77_rest.py [part/parts]  -> prints one line per control; --json FILE saves."""
import atexit
import faulthandler
import os
import sys
import time

STUCK = 40                             # seconds: a control that waits longer is shown with its stack, the run ends
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from p77_kit import KNOWN, Player, export, QAPP, pump, ui_scan, ui_sweep  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QAbstractSlider, QAbstractSpinBox, QCheckBox,  # noqa: E402
                               QColorDialog, QComboBox, QDialog, QFileDialog, QLineEdit, QListWidget, QMenu, QMessageBox,
                               QPlainTextEdit, QTableWidget, QTextEdit)
import shiboken6  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.ui import rule_links_ui as rlu  # noqa: E402

SAMPLE = "\u041f\u0440\u043e\u0431\u0430 77"
ROWS_TRIED = 16
RICH = (("edit_sheet", {"training": 5000, "trauma": 9}), ("add_injury", {"severity": "light"}),
        ("set_value", {"resource": "comfort", "value": 8}), ("adjust_value", {"resource": "bp", "delta": -1}),
        ("add_note", {"kind": "quest", "name": SAMPLE}),
        ("add_own_ability", {"title": SAMPLE, "mode": "toggle", "charges_max": 3}),
        ("add_own_ability", {"title": SAMPLE + " 2", "mode": "active", "charges_max": 3}))
ENDS = ("do.save", "do.apply", "do.add", "do.create", "do.choose", "do.paste", "do.close", "dialog.cancel")
ENTRY = "window:"


class Robot(ui_sweep.Sweep, Player):
    """The window of the sweep (its sample character) in the hands of the player of p77_kit."""

    def __init__(self):
        self.step, self.size, self.language, self.own = "rest", (1920, 1080), "ru", False
        ui_sweep.Sweep.__init__(self)
        self.timer.stop()
        self.tmp_dir, self.tmp = self.tmp, self.tmp.name
        self._wrap()
        self.openers = {}
        rlu.open_url = lambda url: self.win.messages.append("browser: " + url)
        self.exported = os.path.join(self.tmp, "export.json")
        QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (self.pick_file(), ""))
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (self.exported, ""))

    def character(self):
        """More rows than the sweep has: an injury, a drain, a note, own abilities, training, comfort, a seed of experience."""
        ch = ui_sweep.Sweep.character(self)
        for command, params in RICH:
            ch = dispatch(ch, command, **params).state
        return ch

    def pick_file(self):
        return os.path.join(self.session.characters_dir, "scan.json")

    def end(self):
        for x in list(QAPP.topLevelWidgets()):
            if shiboken6.isValid(x) and isinstance(x, (QDialog, QMenu)):
                x.close()
        self.win.hide()
        self.win.deleteLater()
        pump()
        self.tmp_dir.cleanup()

    def shut(self):
        from wp.ui import lite_mode
        lite_mode.of(self.win).leave()
        for k, (x, _v, _h) in list(self.tops().items()):
            if shiboken6.isValid(x) and isinstance(x, (QDialog, QMenu)):
                x.close()
                if isinstance(x, QDialog):
                    x.deleteLater()
        self.win.form_dialog = self.win.sources = None        # the robot took them away, not the program
        self.win.page_windows.clear() if hasattr(self.win, "page_windows") else None
        pump()

    def fresh(self):
        self.shut()
        self.reload()


def fire_value(p, w):
    """A new sensible value for a control that is not a button."""
    if isinstance(w, QComboBox):
        if w.count() > 1:
            return p.choose(w, index=(w.currentIndex() + 1) % w.count())
        return p.type(w, SAMPLE) if w.isEditable() else p.click(w)
    if isinstance(w, QAbstractSpinBox):
        top = getattr(w, "maximum", lambda: 1)()
        return p.type(w, str(int(w.value() + 1 if w.value() < top else w.value() - 1)), enter=True)
    if isinstance(w, (QLineEdit, QPlainTextEdit, QTextEdit)):
        return p.type(w, SAMPLE, enter=isinstance(w, QLineEdit))
    if isinstance(w, QAbstractSlider):
        return p.slide(w, w.value() + 1 if w.value() < w.maximum() else w.value() - 1)
    if isinstance(w, QAbstractItemView):
        if isinstance(w, QTableWidget) and w.rowCount():
            return p.row(w, 1 if w.currentRow() != 1 and w.rowCount() > 1 else 0)
        if isinstance(w, QListWidget) and w.count():
            return p.row(w, (w.currentRow() + 1) % w.count())
        return []
    return p.click(w)


def use(p, w):
    if isinstance(w, QAbstractButton):
        return p.click(w)
    return fire_value(p, w)


class Walk(object):
    """All the areas: a control is used on a fresh character; a window it opened becomes a new area."""

    def __init__(self, only=None):
        self.p, self.only = Robot(), only
        self.open_by = {}                  # window area -> [function(p) that opens it]
        self.done, self.grey, self.dead, self.todo = {}, {}, {}, []
        for bid in self.p.win.blocks:
            if bid != "tabs":
                self.todo.append(("block:" + bid, lambda p, b=bid: p.win.blocks[b]))
        self.todo.append(("block:tabs", lambda p: p.win.blocks["tabs"].bar.parentWidget()))
        self.todo.append(("block:hint", lambda p: p.win.hint))
        for tid in self.p.win.blocks["tabs"].tabs:
            self.todo.append(("tab:" + tid, lambda p, t=tid: self.show_tab(p, t)))
        self.todo += [(a, f) for a, f in special()]

    @staticmethod
    def show_tab(p, tid):
        p.win.blocks["tabs"].select(tid)
        pump()
        page = p.win.blocks["tabs"].pages[tid]
        table = getattr(page, "table", None)
        if table is not None and table.rowCount():
            table.selectRow(0)
            pump(1)
        return page

    def fresh(self, hard=False):
        if hard:
            self.p.end()
            self.p = Robot()
        else:
            self.p.fresh()
        w = self.p.win
        w.answer, w.answer_text, w.answer_int, w.answer_path = True, SAMPLE, 1, self.p.pick_file()
        w.answer_choice, w.answer_self, w.answer_typed = None, True, None

    def widgets(self, root, area):
        """{control id: [widgets]} of an area now."""
        out = {}
        skip = (self.p.win.blocks["tabs"].stack,) if area == "block:tabs" else ()
        for w in ui_scan.controls(root, skip):
            out.setdefault(ui_scan.record(w, area)["id"], []).append(w)
        return out

    @staticmethod
    def seen(root):
        """A window is shown (the quiet mode only builds it): so its end can be seen too."""
        if isinstance(root, QDialog) and not root.isVisible():
            root.show()
        pump()
        return root

    def find(self, open_, area, cid):
        """The control on a fresh area; a grey one is looked for on the other rows of its table."""
        root = self.seen(open_(self.p))
        if root is None:
            return None
        got = self.widgets(root, area).get(cid, [])
        ready = [w for w in got if w.isEnabled() and w.isVisibleTo(w.window())]
        if ready:
            return ready[0]
        page = getattr(root, "page", root)
        if area.startswith("block:"):
            return got[0] if got else None
        tables = [getattr(page, "table", None)] + [t for t in root.findChildren(QTableWidget) if t.isVisibleTo(t.window())]
        for i, table in enumerate(tables):
            if table is None or table in tables[:i]:
                continue
            for r in range(min(ROWS_TRIED, table.rowCount())):
                table.setCurrentCell(r, 0)
                pump(1)
                for w in self.widgets(root, area).get(cid, []):
                    if w.isEnabled() and w.isVisibleTo(w.window()):
                        return w
        lists = [t for t in root.findChildren(QListWidget) if t.isVisibleTo(t.window())]
        for box in lists:
            for r in range(min(ROWS_TRIED, box.count()) - 1, -1, -1):
                box.setCurrentRow(r)
                pump(1)
                for w in self.widgets(root, area).get(cid, []):
                    if w.isEnabled() and w.isVisibleTo(w.window()):
                        return w
        return got[0] if got else None

    def other_rows(self, open_, area, cid):
        """The button gave nothing or a refusal on this row: the first row where it does something."""
        self.fresh()
        root = open_(self.p)
        table = getattr(getattr(root, "page", root), "table", None)
        if not isinstance(table, QTableWidget):
            return None
        for r in range(min(ROWS_TRIED, table.rowCount())):
            self.fresh()
            root = open_(self.p)
            table = getattr(getattr(root, "page", root), "table", None)
            table.setCurrentCell(r, 0)
            pump(1)
            w = next((w for w in self.widgets(root, area).get(cid, []) if w.isEnabled() and w.isVisibleTo(w.window())), None)
            if w is not None:
                out = use(self.p, w)
                if out and not all(x.startswith("message:") for x in out):
                    return out
        return None

    def area(self, area, open_):
        self.fresh()
        root = self.seen(open_(self.p))
        if root is None:
            print("NO AREA", area)
            return
        if area.startswith(ENTRY) and isinstance(root, QDialog):       # the name of the window as the inventory has it
            area = ENTRY + ui_sweep.window_name(root)
        ids = [i for i in self.widgets(root, area) if i not in self.done]
        for cid in ids:
            if self.only and not self.only(cid):
                continue
            self.fresh()
            w = self.find(open_, area, cid)
            if w is None or not shiboken6.isValid(w) or not w.isEnabled() or not w.isVisibleTo(w.window()):
                self.grey[cid] = "hidden" if w is None or w.isEnabled() else "grey: " + w.toolTip()[:80]
                continue
            before = set(self.p.tops())
            faulthandler.dump_traceback_later(STUCK, exit=True)
            print("> " + cid, flush=True) if "--loud" in sys.argv else None
            try:
                out = use(self.p, w)
            except Exception as e:  # noqa: BLE001
                out = ["ERROR " + repr(e)]
            faulthandler.cancel_dump_traceback_later()
            if isinstance(w, QAbstractButton) and (not out or all(x.startswith("message:") for x in out)):
                again = self.other_rows(open_, area, cid)      # another row of the table may be the right one
                if again:
                    out = again
            self.done[cid] = out
            if not out:
                self.dead[cid] = ""
            self.new_areas(before, area, open_, cid)
            if any(x.startswith(("settings:", "the look", "the main window")) for x in out):
                self.fresh(hard=True)

    def new_areas(self, before, area, open_, cid):
        for k, (x, _v, _h) in self.p.tops().items():
            if k in before or not shiboken6.isValid(x):
                continue

            def again(p, o=open_, a=area, c=cid, menu=isinstance(x, QMenu)):
                w = self.find(o, a, c)
                if w is None or not w.isEnabled():       # grey on the fresh character: this way to the window is shut
                    return None
                was = set(p.tops())
                use(p, w)
                new = [t[0] for k2, t in p.tops().items() if k2 not in was and isinstance(t[0], QMenu) == menu]
                return new[0] if new else None
            if isinstance(x, QMenu):
                self.menu("popup:" + area.split(":", 1)[-1], x, again)
            else:
                name = ENTRY + ui_sweep.window_name(x)
                if name not in self.open_by:
                    self.open_by[name] = again
                    self.todo.append((name, again))

    def menu(self, area, menu, again):
        known = ui_scan.known_texts()
        names = []
        for i, a in enumerate(menu.actions()):
            label = ui_scan.clean(a.text())
            if a.isSeparator() or not label or a.menu() is not None:
                continue
            names.append((i, "%s/%s" % (area, label if label in known else "*")))
        for i, cid in names:
            if cid in self.done:
                continue
            self.fresh()
            m = again(self.p)
            acts = m.actions() if m is not None else []
            if i >= len(acts) or not acts[i].isEnabled():
                self.grey[cid] = "grey"
                continue
            before = set(self.p.tops())
            out = self.p.use(cid, acts[i].trigger)
            self.done[cid] = out
            if not out:
                self.dead[cid] = ""

            def deeper(p, ag=again, i=i):
                was = set(p.tops())
                m2 = ag(p)
                was |= {k for k, v in p.tops().items() if isinstance(v[0], QMenu)}
                p.use(cid, m2.actions()[i].trigger)
                new = [t[0] for k2, t in p.tops().items() if k2 not in was and not isinstance(t[0], QMenu)]
                return new[0] if new else None
            for k, (x, _v, _h) in self.p.tops().items():
                if k not in before and shiboken6.isValid(x) and not isinstance(x, QMenu):
                    name = ENTRY + ui_sweep.window_name(x)
                    if name not in self.open_by:
                        self.open_by[name] = deeper
                        self.todo.append((name, deeper))
            if any(x.startswith(("settings:", "the look", "the main window")) for x in out):
                self.fresh(hard=True)

    def menus(self):
        for key in list(self.p.win.actions):
            if key == "exit" or key.startswith("rule."):
                continue
            self.fresh()
            a = self.p.win.actions.get(key)
            if a is None or not a.isEnabled():
                self.grey["menu entry " + key] = "grey"
                continue
            before = set(self.p.tops())
            out = self.p.menu(key)
            self.done["menu entry " + key] = out
            if not out:
                self.dead["menu entry " + key] = ""
            for k, (x, _v, _h) in self.p.tops().items():
                if k not in before and shiboken6.isValid(x) and not isinstance(x, QMenu):
                    name = ENTRY + ui_sweep.window_name(x)

                    def again(p, key=key):
                        was = set(p.tops())
                        p.menu(key)
                        new = [t[0] for k2, t in p.tops().items() if k2 not in was]
                        return new[0] if new else None
                    if name not in self.open_by:
                        self.open_by[name] = again
                        self.todo.append((name, again))
            self.fresh(hard=any(x.startswith(("settings:", "the look", "the main window")) for x in out))

    def run(self, areas=None):
        if areas is None or "menus" in areas:
            self.menus()
        while self.todo:
            name, open_ = self.todo.pop(0)
            if areas is not None and not any(name.startswith(a) for a in areas):
                continue
            t = time.time()
            try:
                self.area(name, open_)
            except Exception as e:  # noqa: BLE001
                import traceback
                print("BROKEN AREA", name, repr(e), traceback.format_exc()[-700:])
                self.fresh(hard=True)
            print("# %s %.0f s" % (name, time.time() - t), flush=True)


def opened(p, fn, kind=QDialog):
    """The window (or menu) that fn opened."""
    was = set(p.tops())
    got = fn()
    pump()
    new = [t[0] for k, t in p.tops().items() if k not in was and isinstance(t[0], kind)]
    return new[0] if new else (got if isinstance(got, kind) else None)


def settings(sid):
    def fn(p):
        from wp.ui.page_window import open_page
        w = open_page(p.win, "settings")
        w.page.open_section(sid)
        return w
    return fn


def lite(page, editor):
    def fn(p):
        from wp.ui import lite_mode
        mode = lite_mode.of(p.win)
        p.session.set_editor_mode(editor)
        mode.enter()
        mode.page(page)
        pump()
        return mode.lite
    return fn


def purchase(pid):
    def fn(p):
        from wp.ui.purchase_dialog import open_purchase
        return opened(p, lambda: open_purchase(p.win, pid))
    return fn


def damage(p):
    from wp.core.effects import Effect
    from wp.model.character import Feat
    from dataclasses import replace
    ch = p.session.character
    p.session.character = replace(ch, feats=ch.feats + (Feat("sweep_dr", "scan", effects=(Effect("dr", 1),)),))
    d = p.win.blocks["resources"].open_damage(((2, "slashing"),))
    d.gear.setChecked(True)
    return d


def status_new(p):
    from wp.ui.status_add import open_status_add
    d = open_status_add(p.win, "new")
    d.name.setText(SAMPLE)
    d.effect.target.setEditText("ac")
    d.effect.value.setText("1")
    d.add_effect()
    return d


def spells_all(p):
    page = Walk.show_tab(p, "spells")
    page.mode.setCurrentIndex(page.mode.count() - 1)
    pump()
    page.table.selectRow(0)
    return page


def thing(tab, key, iid):
    def fn(p):
        page = Walk.show_tab(p, tab)
        return opened(p, lambda: page.item_act(key, page.item_of(iid)))
    return fn


def form(collection, oid, name=""):
    def fn(p):
        from wp.ui.form_dialog import open_form
        o = oid(p.session.character) if callable(oid) else oid
        return open_form(p.win, collection, o, title=name or collection)
    return fn


def chooser(p):
    panel = p.win.blocks["quick_access"].panel
    return opened(p, lambda: panel.open_chooser(len(panel.data["layout"]) - 1))


def level_up(p):
    return opened(p, lambda: p.win.blocks["experience_strip"].level_up())


def circle(p):
    return opened(p, lambda: spells_all(p).act("add"))


def special():
    """(area, opener) that need a step of their own (the list of ui_sweep.extra)."""
    from wp.app import purchase_forms as pf
    from wp.ui import lite_mode
    from wp.ui.end_field import ask_end
    from wp.ui.rules_dialog import open_rules
    from wp.ui.tab_settings import SECTIONS
    out = [("tab:spells", spells_all), ("window:DamageWindow", damage), ("window:StatusAddDialog", status_new),
           ("window:QuickChooser", chooser), ("window:RollDialog", level_up), ("window:CircleDialog", circle),
           ("window:EndDialog", lambda p: opened(p, lambda: ask_end(p.win, SAMPLE))),
           ("window:RulesDialog", lambda p: opened(p, lambda: open_rules(p.win))),
           ("window:PagesDialog", lambda p: lite_mode.of(p.win).editor_pages()),
           ("window:DurabilityDialog", thing("inventory", "durability", "scan_axe")),
           ("window:CounterDialog", thing("inventory", "set_charges", "scan_arrows")),
           ("window:ItemCard", thing("inventory", "card", "scan_axe")),
           ("window:FormDialog:items_unarmed", lambda p: opened(p, lambda: Walk.show_tab(p, "doll").copy_ready())),
           ("window:FormDialog:catalog:*", form("catalog:items", ""))]
    out += [("window:PurchaseDialog:purchase:" + x["id"], purchase(x["id"])) for x in pf.items()]
    out += [("window:PageWindow:settings", settings(sid)) for sid, _keys in SECTIONS]
    out += [("lite:window", lite(page, editor)) for page in ("combat", "skills", "doll") for editor in (True, False)]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--json" in sys.argv:
        target = sys.argv[sys.argv.index("--json") + 1]
        args.remove(target)
        atexit.register(export, target)
    walk = Walk()
    walk.run(args or None)
    for cid, out in sorted(walk.done.items()):
        print("%s | %s" % (cid, "; ".join(x[:110] for x in out[:3]) or "NOTHING"))
    for cid, why in sorted(walk.grey.items()):
        if cid not in walk.done:
            print("GREY %s | %s" % (cid, why))
    for e in Player.errors:
        print("ERROR", e)
    print("used %d, nothing changed %d, grey %d, errors %d, of the inventory %d of %d" % (
        len(walk.done), len(walk.dead), len(walk.grey), len(Player.errors), len(set(walk.done) & set(KNOWN)), len(KNOWN)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
