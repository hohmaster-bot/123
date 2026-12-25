"""Package 89B through the window: the points of the exoskeleton in the creation and in the class tab, the presses of the owner's
mode and the things on the card of Alpha, the reference cards, the fuel in the window of the rest, the card of professionalism.
Run: python Wp_claude/tests/ui/test_p89b_ui.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import test_p89b_mekhanik as mk  # noqa: E402
from test_p79be import strong  # noqa: E402
from test_p82_ui import creation  # noqa: E402

from wp.app import creation_view as cv_  # noqa: E402
from wp.app import creature_view as cv  # noqa: E402
from wp.app import options_view as ov  # noqa: E402
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget  # noqa: E402
from wp.ui import blocks  # noqa: E402
from wp.ui import components as cp  # noqa: E402
from wp.ui import creature_play as play  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.creature_card import CreatureCard  # noqa: E402
from wp.ui.creature_ref import refs  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.rest_dialog import ShortRestDialog  # noqa: E402

S = Suite("test_p89b_ui")


def world(tag, ch):
    s, w = strong(tag)
    s.new("Mekh", ch)
    w.character_changed()
    kit.settle()
    return s, w


def tab(w, name="class"):
    page = w.blocks["tabs"].tab_page(name)
    page.show_data(page._tr, page.session)
    kit.settle()
    return page


def host(w):
    return w.creatures.host


def left(s):
    return mk.left(s.character)


@S.case("creation", "plus takes an option of the draft, armor twice, minus takes the last one back; the points left stand on top; the "
        "first talent of a branch brings its machine; the hero has what was chosen",
        (2, 1, (1, 5), True, ["mekh_exo_armor"], True))
def _():
    s, w = strong("creation")
    win = creation(w, "Mekh")
    win.session.set_race(cv_.races(win.session)[0][0])
    win.session.set_class("mekhanik", {})
    win.go(2)
    kit.settle()
    page = win.pages[2]
    page.option_more("mekhanik", "mekh_exo_armor")
    page.option_more("mekhanik", "mekh_exo_armor")
    two = ov.counts(win.session.character, "mekh_exo")["mekh_exo_armor"]
    page.option_less("mekh_exo_armor")
    one = ov.counts(win.session.character, "mekh_exo")["mekh_exo_armor"]
    g = ov.group(win.session, "mekh_exo")
    page.option_more("mekhanik", "mekh_alpha_fast")
    fids = [f.fid for f in win.session.character.feats]
    out = (two, one, (g["taken"], g["points"]), "mekh_alpha" in fids, [f for f in fids if f.startswith("mekh_exo_")],
           bool(cv_.class_open(win.session)))
    win.close()
    return out


@S.case("build", "the class tab: the button shows 1 of 5; the window: plus twice, OK = one step of the undo; the inventions are for good: "
        "minus is off, in the editor mode it is on; the window is wide enough for the plus", (True, 3, 1, False, True, True))
def _():
    s, w = world("build", mk.mech(1, "exo_armor", "alpha_fast"))
    page = tab(w)
    b = page.options.buttons["mekh_exo"]
    text = "1" in b.text() and "5" in b.text()
    b.click()
    dlg = w.options_dialog
    wide = dlg.width() >= dlg.LEAST[0] and dlg.rows.sizeHint().width() <= dlg.LEAST[0]      # the plus stands in the window
    dlg.rows.buttons["more:mekh_exo_armor"].click()
    kit.settle()
    dlg.rows.buttons["more:mekh_exo_engine"].click()
    kit.settle()
    dlg.accept()
    kit.settle()
    taken = ov.group(s, "mekh_exo")["taken"]
    s.undo()
    back = ov.group(s, "mekh_exo")["taken"]
    page.options.buttons["mekh_inv"].click()
    off = w.options_dialog.rows.buttons["less:mekh_alpha_fast"].isEnabled()
    w.options_dialog.reject()
    s.set_editor_mode(True)
    kit.settle()
    tab(w).options.buttons["mekh_inv"].click()
    on = w.options_dialog.rows.buttons["less:mekh_alpha_fast"].isEnabled()
    w.options_dialog.reject()
    return text, taken, back, off, on, wide


@S.case("alpha", "her card: the resistance of the suit in words, the button of the energy bolt takes her own "
        "actions and throws; a sword given and taken back", (True, True, True, True, False, True))
def _():
    s, w = world("alpha", mk.use(mk.mech(6, "exo_bolt", "exo_element=fire", "alpha_combat"), "alpha"))
    s.dispatch("start_combat")
    s.dispatch("use_active", fid="mekh_exo", aid="exo")
    cid = s.character.creatures[0].cid
    card = CreatureCard(host(w), cid)
    held = bool(cv.held_words(w.tr, cv.card(s, cid)))
    key = next(k for k in card.buttons if k.startswith("press:"))
    acts = cv.card(s, cid)["head"]["actions"]
    row = next(p for p in cv.card(s, cid)["head"]["presses"] if key.endswith(p["aid"]))
    card.buttons[key].click()
    kit.settle()
    did = acts - cv.card(s, cid)["head"]["actions"]
    said = w.clipboard.text
    s.dispatch("catalog_add", kind="weapons", entry=mk.WEAPONS["dagger"])
    w.answer_give = len(cv.givable(s)) - 1
    card.tab = "abilities"
    card.refresh()
    card.buttons["give_thing"].click()
    given = bool(s.character.creatures[0].inventory)
    card.refresh()
    next(b for k, b in card.buttons.items() if k.startswith("take:")).click()
    return held, did == row["actions"] > 0, "1d20" in said, given, bool(s.character.creatures[0].inventory), \
        any("inzhal" in i.iid for i in s.character.items)


@S.case("references", "three drones: a throw of all; a medic: one press and it is gone; the cards of the ability; a call by the list "
        "takes the fuel", (1, 3, 1, 2, 1))
def _():
    ch = mk.mech(6, "art_fire", "personal_medic")
    for _i in range(3):
        ch = mk.use(ch, "art")
    s, w = world("refs", ch)
    cards = refs(host(w), s)
    fuel = left(s)
    n = s.character.creatures[0].count
    entry = next(e for e, _x in cv.templates(s) if e.get("fid") == "mekh_art")
    play.call_row(w, host(w).run, entry)
    spent = fuel - left(s)
    f, a = cv.call_of(s, "mekh_personal_medic", "medic")
    s.dispatch("use_active", fid=f.fid, aid=a.aid, asked=2, label="Bob")
    both = len(s.character.creatures)
    medic = next(c for c in refs(host(w), s) if c.block["head"]["count"] == 1)
    next(b for k, b in medic.buttons.items() if k.startswith(("worked:", "damage:"))).click()
    kit.settle()
    return len(cards), n, spent, both, len(s.character.creatures)


@S.case("new rows", "the reminders are open and the window changes: rows just made are measured at once, not as 0 px; a card without "
        "numbers has no empty line; the summary of the rest names the fuel", (True, True, True, True))
def _():
    s, w = world("rows", mk.use(mk.mech(3, "art_strong"), "art"))
    w.show()
    kit.settle()
    box = QWidget()
    lay = QVBoxLayout(box)
    box.show()
    kit.settle()
    lay.addWidget(QLabel("a new row"))
    blocks.fresh(box)
    at_once = lay.sizeHint().height() >= QLabel("a new row").sizeHint().height() + 2 * lay.contentsMargins().top()
    box.close()
    b = w.blocks["reminders"]
    b.opened = True
    b.refresh(s)
    high = b.least_content(b.room(b.width())) > 0          # no event has passed since the rows were made
    line = refs(host(w), s)[0].line
    page = open_page(w, "rest").page
    said = w.tr("tabs_page.rest.pool", name=next(p.name for p in s.character.pools if p.pid == mk.FUEL), n=mk.left(s.character), max=7)
    w.hide()
    return at_once, high, line.isHidden() == (not line.text()), said in page.summary.text()


@S.case("open words", "the question of Create says which choice is open: Alpha asks her damage, the points left", (True, True))
def _():
    s, w = strong("words")
    win = creation(w, "Mekh")
    win.session.set_class("mekhanik", {})
    win.pages[2].option_more("mekhanik", "mekh_alpha_combat")
    text = cv_.open_words(w.tr, win.session)
    out = (win.session.character.feats[-2].title in text, w.tr("creation.group.mekh_exo") in text)
    win.close()
    return out


@S.case("limit", "level 3: three drones are fine, the fourth is made and the card says so", (False, True, 4))
def _():
    ch = mk.mech(3, "art_strong")
    for _i in range(3):
        ch = mk.use(ch, "art")
    s, w = world("three", ch)
    fine = refs(host(w), s)[0]
    s, w = world("four", mk.use(ch, "art"))
    more = refs(host(w), s)[0]
    return hasattr(fine, "over"), hasattr(more, "over"), more.block["head"]["count"]


@S.case("old line", "a line under a tab, in an own window and in Lite stands while the hero is as he was and goes with his next change",
        ((True, False),) * 3)
def _():
    s, w = world("line", mk.mech(3, "alpha_combat"))
    pw = open_page(w, "rest")
    mode = lite_mode.of(w)
    mode.enter()
    kit.settle()
    tabs, lite = w.blocks["tabs"], mode.lite
    for line in (tabs.say, lite.say):
        line("words")
    pw.message.setText("words")
    cp.outdated(pw.message, s.character)
    lines = (tabs.message, pw.message, lite.bar.message)

    def shown():
        for x in (tabs, pw):
            x.refresh(s)
        lite.refresh_all()
        return [bool(x.text()) for x in lines]
    first = shown()
    s.dispatch("add_experience", amount=1)
    kit.settle()
    out = tuple(zip(first, shown()))
    mode.leave()
    return out


@S.case("rest", "the window of the short rest: 1 BP = 6 fuel at level 6; the line follows", (0, 6, True))
def _():
    from dataclasses import replace
    s, w = world("rest", replace(mk.fuel(mk.mech(6), 0), bp_current=2))
    dlg = ShortRestDialog(w, w.tr, s.view("rest"), dict(s.view("sheet")["ability_table"]))
    was = left(s)
    dlg.pools["mekh_fuel/refuel"][0].click()
    dlg.dialog.amount.setValue(1)
    dlg.dialog.accept()
    kit.settle()
    return was, left(s), "6 / 16" in dlg.pools["mekh_fuel/refuel"][1].text()


@S.case("professionalism", "the card: the factory makes a thing, then a bonus of one's own with its effects in the editor", (True, 1, "Luck", 0))
def _():
    s, w = world("prof", mk.craftsman(1))
    page = tab(w)
    shown = "factory" in page.card.buttons
    dlg = page.card.pick_blueprint(1)
    dlg.setTextValue(next(t for t in dlg.comboBoxItems() if "(" in t))
    dlg.accept()
    kit.settle()
    one = sum(1 for i in s.character.items if "factory" in i.tags)
    w.ask_text = lambda *_a, **_k: "Luck"
    page.card.own_bonus()
    kit.settle()
    from wp.app import prof_view as pv
    return shown, one, pv.factory_made(s.character), sum(1 for i in s.character.items if "factory" in i.tags)


if __name__ == "__main__":
    sys.exit(S.run())
