"""The walk of the interface sweep (package 65): see ui_scan.py. Every block, tab, menu and window of one offscreen
window with the heavy demo character; sweep() -> {"controls", "windows", "errors", "missed", "commands"}.
Run: python Wp_claude/tools/ui_sweep.py  (prints every control)."""
import hashlib
import os
import sys
import tempfile
from dataclasses import replace

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from ui_scan import (CLICK_CLASSES, QAPP, clean, commands, controls, dialog_classes, forms,  # noqa: E402
                     key_of, known_texts, pump,
                     questions, record, tops)
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QDialog, QMenu, QTableView  # noqa: E402
import shiboken6  # noqa: E402

import demo_characters as demo  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.core.rerolls import Reroll  # noqa: E402
from wp.core.resource_types import PoolAction, ResourcePool  # noqa: E402
from wp.model.character import Item, Usage  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

SKIP_ACTIONS = ("exit", "lite")       # would end / hide the sweep window
CLOSE_MS = 50                          # a modal window left open is read and closed by this timer
DEPTH = 2                              # a window opened from a window is read too, its buttons are not pressed


# package 78: a text that does not pack well, so the code of its item is longer than one chat message
LONG_TEXT = " ".join(hashlib.sha256(str(i).encode("ascii")).hexdigest() for i in range(60))


class Sweep(object):
    """One window with the heavy character; found = {id: record with count}."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="wp_ui_scan_")
        self.session = Session(os.path.join(self.tmp.name, "characters"), os.path.join(self.tmp.name, "settings"))
        os.makedirs(self.session.characters_dir, exist_ok=True)
        self.win = MainWindow(self.session, quiet=True, system_dark=True)
        self.win.set_setting("language", "ru")
        self.win.resize(1920, 1080)
        self.win.show()
        self.found, self.pressed, self.windows, self.errors = {}, set(), set(), []
        cio.save(self.character(), os.path.join(self.session.characters_dir, "scan.json"))
        self.own_buttons()
        self.timer = QTimer()
        self.timer.timeout.connect(self.modal)
        self.timer.start(CLOSE_MS)
        self.reload()

    def modal(self):
        """A window that waits for an answer (a file list, a text prompt): read, then closed by the timer."""
        m = QAPP.activeModalWidget()
        if isinstance(m, QDialog) and shiboken6.isValid(m):
            area = "window:" + window_name(m)
            self.scan(m, area)
            self.windows.add(area)
            m.reject()

    def character(self):
        """The heavy demo character in combat (its rows, squares and lists exist)."""
        from wp.commands import dispatch
        ch = dispatch(demo.heavy(), "start_combat").state
        ch = dispatch(ch, "add_experience", amount=1000).state            # the button "level up" of the header
        ch = dispatch(ch, "set_value", resource="hp", value=-1).state     # the "below 0" control (package 63)
        for s in ch.statuses[:1]:
            ch = dispatch(ch, "set_status_favorite", sid=s.sid, value=True).state
        for kind, eid in (("spells", "haste"), ("feats", "empower_spell")):     # the spell menus need them
            ch = dispatch(ch, "catalog_add", kind=kind, entry=demo.entry(kind, eid)).state
        ch = dispatch(ch, "set_favorite", kind="feat", oid=ch.feats[0].fid, on=True).state
        # package 68: an own counter, a resource of the Class tab with an exchange
        ch = dispatch(ch, "add_counter", name="days", value=3, max=9).state
        pour = PoolAction("pour", kind="transfer", source="mana", target="self", both_ways=True)
        ch = replace(ch, pools=ch.pools + (ResourcePool("scan_class", "class", 1, 0, where="class_tab", actions=(pour,)),))
        # package 69: a thing with durability (bag), a consumable with charges (unload), a ring on the doll
        self.sample = (
            Item("scan_axe", "Axe", kind="weapon", hands=1, hp=5, durability=10, source="own"),
            Item("scan_arrows", "Arrows", consumable=True, quantity=3, pouch=True, source="own"),
            Item("scan_lamp", "Laboratory", base_buff=True, carried=False, consumable=True, quantity=2, source="own"),
            Item("scan_wand", "Wand", usage=Usage(charges_max=5, charges_current=3, recharge="long_rest"), source="own"),
            Item("scan_ring", "Ring", slot="fingers", equipped=True, text=LONG_TEXT), Item("scan_ring2", "Ring", slot="fingers"))
        ch = replace(ch, items=ch.items + self.sample)
        # shown only with such data: a reroll charge and a manual condition box (read by the sweep, never saved)
        st = ch.statuses[0]
        cond = Effect(target="ac", value=1, condition="manual:" + st.name)
        return replace(ch, feats=(replace(ch.feats[0], rerolls=(Reroll("r1", "reroll", 1, 1, "manual"),),
                                          natural_attacks=(NaturalAttack("tail", "Tail", "1d8"),)),)
                       + ch.feats[1:], statuses=(replace(st, effects=st.effects + (cond,)),) + ch.statuses[1:])

    def own_buttons(self):
        """The player's own quick buttons (one in the grid, one under HP) and a "!" note on the resources block."""
        for group in ("", "resource:hp"):
            self.win.session_settings("quick_add", button={"label": "quick", "action": {"command": "tick", "params": {}},
                                                       "group": group})
        self.session.settings("note_add", target="resources", text="!")
        self.win.actions["second_strip"].trigger()      # the player's own second strip (package 70)

    def reload(self):
        self.win.files.open_name("scan")
        self.session.set_editor_mode(True)
        pump()

    def close(self):
        self.timer.stop()
        self.win.hide()
        self.win.deleteLater()
        pump()
        self.tmp.cleanup()

    def add(self, rec):
        old = self.found.get(rec["id"])
        if old is None:
            self.found[rec["id"]] = dict(rec, count=1)
        else:
            old["count"] += 1
        return rec["id"]

    # ------------------------------------------------------------ reading
    def scan(self, root, area, skip=()):
        out = []
        for w in controls(root, skip):
            rec = record(w, area)
            before = rec["id"] in self.found
            self.add(rec)
            if not before:
                out.append((rec["id"], w))
            if hasattr(w, "menu") and w.menu() is not None:
                self.scan_menu(w.menu(), "popup:" + area.split(":", 1)[-1])
        return out

    def scan_menu(self, menu, area):
        for a in menu.actions():
            if a.isSeparator() or not a.text():
                continue
            label = clean(a.text())
            self.add({"id": "%s/%s" % (area, label if label in known_texts() else "*"), "area": area, "kind": "menu",
                      "label": label, "owner": "QMenu", "file": ""})

    def press(self, cid, w, area, depth):
        """Press one button once and read every window / popup menu that it opened."""
        if cid in self.pressed or not shiboken6.isValid(w) or not w.isEnabled():
            return
        self.pressed.add(cid)
        if cid.endswith("/enter") and "LiteBox" in cid:    # it leaves the full window: lite() reads Lite by itself
            return
        self.win.answer, self.win.answer_text, self.win.answer_path = False, "", ""
        before = set(tops())
        try:
            w.click()
        except Exception as e:  # noqa: BLE001 - a crash is a finding of the button sweep, the list goes on
            self.errors.append("%s: %s" % (cid, e))
        pump(1)
        self.opened(before, area, depth)

    def opened(self, before, area, depth):
        for x in [x for k, x in tops().items() if k not in before]:
            if not shiboken6.isValid(x):
                continue
            if isinstance(x, QMenu):
                self.scan_menu(x, "popup:" + area.split(":", 1)[-1])
                x.close()
                continue
            self.read_window(x, depth)

    def read_window(self, dlg, depth):
        """A dialog or page window: its controls, then (one level deeper) the windows its buttons open."""
        area = "window:" + window_name(dlg)
        new = self.scan(dlg, area)
        self.windows.add(area)
        if depth < DEPTH:
            table = getattr(getattr(dlg, "page", dlg), "table", None)
            if isinstance(table, QTableView) and table.model() is not None and table.model().rowCount():
                table.selectRow(0)
                pump(1)
            for cid, w in new:
                if isinstance(w, QAbstractButton) and clean(w.text()) not in self.ends():
                    self.press(cid, w, area, depth + 1)
        if shiboken6.isValid(dlg):
            dlg.close()

    def ends(self):
        tr = self.win.tr
        return {tr("do." + x) for x in ("save", "add", "create", "choose", "apply", "paste", "close", "call", "give", "load")} | {tr("dialog.cancel")}

    # ------------------------------------------------------------ the whole interface
    def blocks(self):
        """The main window blocks (the tabs block holds the tab pages: read by tabs())."""
        for bid, b in self.win.blocks.items():
            new = self.scan(b, "block:" + bid, skip=(b.stack,) if bid == "tabs" else ())
            for cid, w in new:
                if isinstance(w, QAbstractButton) and bid != "tabs":
                    self.press(cid, w, "block:" + bid, 0)
                elif type(w).__name__ in CLICK_CLASSES:
                    self.click_number(w, "block:" + bid)
            self.reload()
        self.scan(self.win.hint, "block:hint")

    def click_number(self, w, area):
        if type(w).__name__ in self.pressed:           # every clickable number of a class opens the same window
            return
        self.pressed.add(type(w).__name__)
        before = set(tops())
        if hasattr(w, "nid"):
            w.on_click(w.nid)
        elif type(w).__name__ == "Tube":
            w.clicked.emit(getattr(w, "rid", "hp"))
        else:
            w.clicked.emit()
        pump(1)
        self.opened(before, area, 1)

    def tabs(self):
        tabs = self.win.blocks["tabs"]
        tabs.open_more()
        self.scan_menu(tabs.menu, "popup:tabs")
        for tab in tabs.tabs:
            self.reload()
            tabs.select(tab)
            pump()
            page = tabs.pages[tab]
            table = getattr(page, "table", None)
            if isinstance(table, QTableView) and table.model().rowCount():
                table.selectRow(0)
                pump(1)
            area = "tab:" + tab
            for cid, w in self.scan(page, area):
                if isinstance(w, QAbstractButton):
                    self.press(cid, w, area, 0)

    def menus(self):
        self.reload()
        owners = {key_of(m): key for key, m in self.win.menus.items()}
        for key, act in sorted(self.win.actions.items()):
            menu = next((owners[key_of(m)] for m in self.win.menus.values() if act in m.actions()), "bar")
            group = key.split(".")[0] if key.split(".")[0] in ("theme", "lang", "scale", "rule") else key
            self.add({"id": "menu:%s/%s" % (menu, group), "area": "menu:" + menu, "kind": "menu",
                      "label": clean(act.text()), "owner": "menus", "file": "wp/ui/menus.py"})
            skip = key in SKIP_ACTIONS or key.startswith("new_") or group != key
            if skip or act.isCheckable() or not act.isEnabled():
                continue
            before = set(tops()) - {key_of(p) for p in self.win.page_windows.values()}
            act.trigger()
            pump(1)
            self.opened(before, "menu:" + menu, 0)
            if self.session.character is None:
                self.reload()

    def extra(self):
        """The windows that need a special step: the level-up roll (the question answered yes), the rule numbers
        (settings, editor mode), the circle of a catalog spell (the Spells tab, all spells)."""
        from wp.app import purchase_forms as pf
        from wp.ui import spell_status_ui as ssu
        from wp.ui.purchase_dialog import open_purchase
        from wp.ui.rules_dialog import open_rules
        self.reload()
        self.win.answer = True
        page = None
        tabs = self.win.blocks["tabs"]
        tabs.select("spells")
        page = self.win.blocks["tabs"].pages["spells"]
        page.mode.setCurrentIndex(page.mode.count() - 1)
        pump()
        page.table.selectRow(0)
        known = [sp.spid for sp in self.session.character.spells]
        for fn in (lambda: page.metamagic(next(sp.spid for sp in self.session.character.spells if sp.circle)),
                   lambda: next((m for m in (ssu.status_menu(page, i) for i in known) if m), None)):
            before = set(tops())
            fn()
            pump(1)
            self.opened(before, "tab:spells", DEPTH)
        from wp.ui.ns_feats import open_tree
        openers = [lambda: open_tree(self.win), lambda: self.win.blocks["experience_strip"].level_up(), lambda: open_rules(self.win),
                   lambda: page.act("add")] + [lambda p=x["id"]: open_purchase(self.win, p) for x in pf.items()]
        for fn in openers:                 # every purchase window, also one whose button is off for this character
            before = set(tops())
            fn()
            pump(1)
            self.opened(before, "window:extra", DEPTH)
        self.win.answer = False
        self.items()
        self.mastery()
        self.statuses()
        self.damage()
        self.quick()
        self.lite()
        self.creation()
        self.creatures()
        self.options()

    def options(self):
        """Package 89B: the window of the options taken by points."""
        from wp.app import options_view as ov
        from wp.ui.options_dialog import open_options
        s = self.session
        self.reload()
        was = s.character
        s.new("scan options", was.__class__(name="Sweep"))
        s.dispatch("set_class", class_id="mekhanik")
        self.win.character_changed()
        self.read_window(open_options(self.win, s.dispatch, ov.ids(s)[0]), DEPTH)
        self.reload()

    def lite(self):
        """Package 75 / 76: the Lite mode: its plates on every page, the menu of the icon at the clock, the sections of the
        settings, the editor of the pages; the window of a new character."""
        from wp.ui import lite_mode, new_character
        mode = lite_mode.of(self.win)
        mode.enter()
        for page in [p["id"] for p in self.session.profile("lite")["pages"]]:
            mode.page(page)
            pump(1)
            self.scan(mode.lite, "lite:window")
        self.scan_menu(mode.tray.menu, "menu:tray")
        self.scan(mode.settings().page.lite, "window:PageWindow:settings")
        self.scan(mode.settings("keys").page, "window:PageWindow:settings")
        mode.leave()
        new_character.ask(self.win)
        for dlg in (mode.editor_pages(), self.win.new_dialog):
            self.read_window(dlg, DEPTH)

    def quick(self):
        """Package 74: the chooser of an empty cell of the quick panel and the menu of a filled one."""
        panel = self.win.blocks["quick_access"].panel
        before = set(tops())
        panel.open_chooser(len(panel.data["layout"]) - 1)
        pump(1)
        self.opened(before, "block:quick_access", DEPTH)
        panel.put(0, {"kind": "command", "id": "rest"})
        panel.open_menu(0)
        self.scan_menu(panel.menu, "popup:quick")
        self.win.character_changed()

    def damage(self):
        """Package 73: the complex form of the damage window, with the gear open and a reduction in it."""
        from wp.core.effects import Effect
        from wp.model.character import Feat
        ch = self.session.character
        self.session.character = replace(ch, feats=ch.feats + (Feat("sweep_dr", "scan", effects=(Effect("dr", 1),)),))

        def complex_form():
            d = self.win.blocks["resources"].open_damage(((2, "slashing"),))
            d.gear.setChecked(True)
        before = set(tops())
        complex_form()
        pump(1)
        self.opened(before, "block:combat", DEPTH)
        self.session.character = ch
        self.win.character_changed()

    def statuses(self):
        """Package 72: "+ Status" on its page "Make one" with one effect added, the question when a status ends, the menu
        of a status box and the menu of the filters of a small window."""
        from wp.ui.end_field import ask_end
        from wp.ui.status_add import open_status_add
        block = self.win.blocks["statuses"]

        def make():
            d = open_status_add(self.win, "new")
            d.effect.target.setEditText("ac")
            d.effect.value.setText("1")
            d.add_effect()
        for fn in (make, lambda: ask_end(self.win, "scan")):
            before = set(tops())
            fn()
            pump(1)
            self.opened(before, "block:statuses", DEPTH)
        for box in block.boxes:
            self.scan_menu(box.menu(), "popup:statuses")
        self.scan_menu(block.filter_menu(), "popup:statuses")

    def items(self):
        """Package 69: the durability and charges windows, the menus of a filled slot and of an own unarmed version. The
        buttons pressed before may have removed the sample items: they are put back."""
        ch = self.session.character
        have = {i.iid for i in ch.items}
        self.session.character = replace(ch, items=ch.items + tuple(i for i in self.sample if i.iid not in have))
        self.win.character_changed()
        pages = self.win.blocks["tabs"]
        for tab in ("inventory", "doll"):
            pages.select(tab)
            pump()
        bag, doll = pages.pages["inventory"], pages.pages["doll"]
        for key, iid in (("durability", "scan_axe"), ("set_charges", "scan_arrows"), ("set_charges", "scan_wand"), ("card", "scan_axe"),
                         ("copy_code", "scan_ring")):      # package 78: a code too long for one message
            before = set(tops())
            bag.item_act(key, bag.item_of(iid))
            pump(1)
            self.opened(before, "tab:inventory", DEPTH)
        self.scan_menu(doll.click("fingers"), "popup:doll")
        before = set(tops())
        doll.copy_ready()
        pump(1)
        self.opened(before, "tab:doll", DEPTH)
        self.scan_menu(doll.click_ready(next(i for i in doll.ready_tiles if i != "unarmed")), "popup:doll")

    def mastery(self):
        """Package 78: a weapon group at the top level: the bonuses window of the Training tab and the mastery line of
        the editor "pools, attacks..."."""
        from wp.app import mastery_data as md
        from wp.ui.records_dialog import open_records
        wid = next(iter(md.targets(self.session)))
        self.session.dispatch("set_mastery", **dict(md.node_params(self.session, wid), grades=12))
        pages = self.win.blocks["tabs"]
        pages.select("training")
        pump()
        before = set(tops())
        pages.pages["training"].mastery.open_bonuses(wid)
        pump(1)
        self.opened(before, "tab:training", DEPTH)
        records = open_records(self.win)
        records.kind.setCurrentIndex(records.kind.findData("weapons"))
        pump()
        records.list.setCurrentRow(0)
        before = set(tops())
        records.act("edit")
        pump(1)
        self.opened(before, "window:RecordsDialog", DEPTH)
        records.close()

    def special(self):
        """Package 83 C: the window of a special attack."""
        from wp.ui import special_dialog
        self.reload()
        self.read_window(special_dialog.open_special(self.win), DEPTH)

    def brands(self):
        """Package 84: the card of an organisation on 'Narrative', the strip of stamps, the window after a mission."""
        from wp.app import ui_data
        from wp.ui import mission_window
        self.reload()
        entry = ui_data.catalog_entry(self.session, "organizations", "nikola")
        self.session.dispatch("take_org", entry=entry)
        org = self.session.character.organisations[-1]
        worn = next((i for i in self.session.character.items if i.equipped or i.in_hands or i.pouch), None)
        if worn is not None:
            self.session.dispatch("set_item_org", iid=worn.iid, oid=org.oid)
        pages = self.win.blocks["tabs"]
        pages.select("narrative")
        pump()
        page = pages.pages["narrative"]
        page.kind.setCurrentIndex(page.kind.findData("org"))
        pump()
        self.scan(page, "tab:narrative")
        pages.select("inventory")
        pump()
        self.scan(pages.pages["inventory"], "tab:inventory")
        before = set(tops())
        mission_window.show_result(self.win, {"chance": 0}).show()
        pump(1)
        self.opened(before, "window:MissionWindow", DEPTH)

    def creatures(self):
        """Package 89A: the page of a creature, its own window, the small one of Lite, a reference card."""
        s, keeper = self.win.session, self.win.creatures
        if not s.character.creatures:
            s.dispatch("create_creature", fields={"name": "Sweep", "tier": "companion", "hp_max": "9",
                       "attacks": [{"name": "Bite", "bonus": "2", "damage": "1d6", "kind": "melee"}],
                       "skills": [{"name": "Perception", "bonus": "4"}]})
        for cr in [c for c in s.character.creatures if c.card != "reference"][:1]:
            self.read_window(keeper.apart(cr.cid), DEPTH)
            keeper.show_creature(cr.cid)
            self.scan(keeper.page, "window:CreaturePage")
            keeper.show_creature("")

    def creation(self):
        """Package 82: the creation window step by step (a race, a class, a purchase, a thing), the list of a tile, the
        button of the preview (the window inside it is the main window, read above) and the question about drafts."""
        from wp.app import creation_drafts as dr
        from wp.app import creation_view as cv
        from wp.ui import creation_gift, creation_start
        self.reload()
        win = creation_start.open_draft(self.win, None)
        win.session.change(name="scan new", level=2)
        win.session.set_race(cv.races(win.session)[0][0])
        win.session.set_class(cv.classes(win.session)[0][0], {})
        win.session.dispatch("buy_ability", name="str")
        area = "window:CreationWindow"
        self.windows.add(area)
        for step in range(len(cv.STEPS)):
            win.go(step)
            pump()
            self.scan(win, area)
        win.go(3)
        win.pages[3].open_add("feats")           # package 83 C: the button of an own special attack
        pump()
        self.scan(win, area)
        win.pages[3].open_add("weapons")
        pump()
        self.scan(win, area)
        win.open_preview()
        pump()
        self.add({"id": area + "/Preview.back", "area": area, "kind": "button",
                  "label": clean(win.preview.back.text()), "owner": "Preview", "file": "wp/ui/creation_preview.py"})
        win.close_preview()
        win.keep()
        self.read_window(creation_gift.ask_points(win, win.tr, "training", win.session.dispatch), DEPTH)
        self.read_window(creation_start.ask_dialog(self.win), DEPTH)
        from wp.ui.creation_finish import LookDialog          # package 102: the question after "Create"
        self.read_window(LookDialog(win, ["scan"]), DEPTH)
        win.close()
        for name, _draft, _when in dr.drafts(self.session):
            dr.delete(self.session, name)
        pump()

    def boxes(self):
        """The question boxes with named answers (package 51 / 64): built, never shown."""
        text, choices = self.win.negative_choices()
        for name, (txt, ch) in (("negative_ask", (text, choices)),
                                ("creation_create", (self.win.tr("creation.create_ask"), tuple(
                                    (k, self.win.tr("creation." + w)) for k, w in (("back", "return"),
                                                                                  ("create", "create"))))),
                                ("unsaved", (self.win.tr("shell.unsaved", name=""), tuple(
                                    (k, self.win.tr("shell.unsaved_" + k)) for k in ("save", "discard", "cancel"))))):
            for key, label in ch:
                self.add({"id": "window:choice_box:%s/%s" % (name, key), "area": "window:choice_box:" + name,
                          "kind": "button", "label": clean(label), "owner": "MainWindow", "file": "wp/ui/window.py"})

    def run(self):
        self.blocks()
        self.tabs()
        self.menus()
        self.extra()
        self.boxes()
        self.special()
        self.brands()
        return self.found


def window_name(dlg):
    """The class of a window and what it shows: FormDialog:sheet, PageWindow:settings."""
    name = type(dlg).__name__
    for attr in ("form", "page_id", "pid") if name != "PagesDialog" else ():     # the editor of the Lite pages is one window
        v = getattr(dlg, attr, None)
        if isinstance(v, str) and v:
            return "%s:%s" % (name, "catalog:*" if v.startswith("catalog:") else v)
    return name


def sweep():
    """{"controls": {id: record}, "windows": set, "missed": window classes never opened, "commands": {...}}."""
    s = Sweep()
    try:
        found = dict(s.run())
        found.update(questions(s.win.tr))
        found.update(forms())
        names = {w.split(":")[1] for w in s.windows}
        return {"controls": found, "windows": sorted(s.windows), "errors": s.errors,
                "missed": sorted(n for n in dialog_classes() if n not in names), "commands": commands()}
    finally:
        s.close()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    got = sweep()
    for cid, r in sorted(got["controls"].items()):
        print("%s | %s | %s | %d" % (cid, r["label"], r["kind"], r["count"]))
    print("controls %d, windows %d, missed windows %s, errors %s" % (
        len(got["controls"]), len(got["windows"]), got["missed"], got["errors"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
