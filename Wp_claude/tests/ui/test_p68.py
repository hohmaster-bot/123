"""Package 68 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the exchange buttons of the staff
reservoir (Clementine), the group "Uchyot" (comfort, training, attention, own counters), the rerolls as resource rows
(no block of their own), the resources of the Class tab, the button "Resource..." of the Feats tab, an old layout
profile that still names the rerolls block. Numbers: RULES/resources.md "Resources from sources".
Run: python Wp_claude/tests/ui/test_p68.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p68: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.rerolls import Reroll  # noqa: E402
from wp.core.resource_types import PoolAction, PoolGrant, ResourcePool  # noqa: E402
from wp.model.character import Character, Feat, Item  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p68")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p68_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
CLEM = os.path.join(HERE, "..", "characters", "clementine.json")
RES = "pool:volsh_reservoir"


def window(tag, ch=None, lang="en"):
    root = os.path.join(TMP, tag, "characters")
    os.makedirs(root)
    s = Session(root, os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    if ch is None:
        shutil.copy(CLEM, root)
        s.open("clementine")
    else:
        s.new("Hero", ch)
    w.character_changed()
    QAPP.processEvents()
    return s, w, w.blocks["resources"]


def _reservoir():
    s, w, b = window("reservoir", lang="ru")
    row = b.rows[RES]
    names = [x.text() for x in row.action_widgets]
    nums = lambda: (b.rows["mana"].value.text(), row.value.text())   # noqa: E731
    out = [nums()]
    for i in (0, 0, 1):
        row.action_widgets[i].click()
        QAPP.processEvents()
        out.append(nums())
    tip = row.toolTip().split("\n")
    return names, out, [m for m in w.messages if m], sum("\u043e\u0442\u043a\u0443\u0434\u0430: \u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438" in x for x in tip)


# level 1: max 1; the second click is refused with its text, the numbers stay
S.case("reservoir", "part D: the resource row of the staff has both buttons; mana 8 -> 7 -> (refused) 7 -> 8; the hover "
       "says where it is from",
       (["\u0412\u043b\u0438\u0442\u044c \u043c\u0430\u043d\u0443", "\u0412\u0435\u0440\u043d\u0443\u0442\u044c \u043c\u0430\u043d\u0443"], [("8 / 8", "0 / 1"), ("7 / 8", "1 / 1"), ("7 / 8", "1 / 1"), ("8 / 8", "0 / 1")],
        ["\u0432\u044b\u0448\u0435 \u043c\u0430\u043a\u0441\u0438\u043c\u0443\u043c\u0430: 1 + 1 > 1"], 1))(_reservoir)


def _undo():
    s, w, b = window("undo")
    b.rows[RES].action_widgets[0].click()
    s.undo()
    w.character_changed()
    return b.rows["mana"].value.text(), b.rows[RES].value.text()


S.case("undo", "part D: one undo takes the exchange back", ("8 / 8", "0 / 1"))(_undo)


def _ask():
    act = PoolAction("pour", kind="transfer", source="mana", target="self", both_ways=True)
    s, w, b = window("ask", Character(mana=Pool(5, 10), pools=(ResourcePool("gem", "Gem", 4, 0, actions=(act,)),)))
    row = b.rows["pool:gem"]
    row.action_widgets[0].click()
    dlg = b.dialog
    span = dlg.amount.minimum(), dlg.amount.maximum(), dlg.amount.value()
    dlg.amount.setValue(3)
    dlg.accept()
    QAPP.processEvents()
    return [x.text() for x in row.action_widgets], span, (s.character.mana.current, s.character.pools[0].current)


# mana 5, room 4 -> from 1 to 4, offered 1; 3 poured: 2 and 3
S.case("ask", "part A2: a transfer of more than one point asks how many (1 .. what fits)",
       (["Mana \u2192 Gem", "Gem \u2192 Mana"], (1, 4, 1), (2, 3)))(_ask)


def _account():
    s, w, b = window("account", Character(training=70, attention=3, comfort_current=2,
                                          pools=(ResourcePool("fame", "Fame", 9, 4, where="account"),
                                                 ResourcePool("ki", "Ki", 3, 3))))
    a = b.account
    in_column = sorted(r for r in b.rows if b.main.indexOf(b.rows[r]) >= 0 or b.large.indexOf(b.rows[r]) >= 0)
    in_account = sorted(r for r in b.rows if a.rows.indexOf(b.rows[r]) >= 0)
    return in_column, in_account, [x.text() for x in a.numbers.values()], len(a.counters), a.title.text()


S.case("account", "part B (Q464): comfort, training, attention and a resource with the place account stand in the group "
       "under the combat resources; no own counter -> nothing more",
       (["balance", "hp", "mana", "pool:ki", "spirit"], ["comfort", "pool:fame"], ["Training: 70", "Attention (AP): 3"], 0,
        "Account"))(_account)


def _counters():
    s, w, b = window("counters", Character())
    a = b.account
    a.add.click()
    b.dialog.name.setText("Days")
    b.dialog.value.setValue(3)
    b.dialog.accept()
    a.add.click()
    b.dialog.name.setText("Clues")
    b.dialog.most.setText("5")
    b.dialog.accept()
    QAPP.processEvents()
    texts = lambda: [x["text"].text() for x in a.counters.values()]   # noqa: E731
    out = [texts()]
    a.counters["days"]["plus"].click()
    a.counters["clues"]["minus"].click()                # below 0: refused
    a.counters["clues"]["text"].clicked.emit()          # a typed number
    b.dialog.value.setText("7")
    b.dialog.accept()
    QAPP.processEvents()
    out.append(texts())
    over = a.counters["clues"]["text"].objectName()
    a.open_menu("clues")["edit"].trigger()
    b.dialog.name.setText("Signs")
    b.dialog.most.setText("")
    b.dialog.accept()
    a.open_menu("clues")["up"].trigger()
    out.append(texts())
    ends = a.open_menu("clues")["up"].isEnabled(), a.open_menu("days")["down"].isEnabled()
    a.open_menu("days")["delete"].trigger()
    out.append(texts())
    s.undo()
    w.character_changed()
    out.append(texts())
    return out, over, ends, [e.command for e in s.character.log if "counter" in e.command][:3]


S.case("counters", "part B (Q464): add, +1, below 0 refused, type a number (above the max: the warning colour), rename "
       "and drop the maximum, move up, delete, undo",
       ([["Days (3)", "Clues (0 / 5)"], ["Days (4)", "Clues (7 / 5)"], ["Signs (7)", "Days (4)"], ["Signs (7)"],
         ["Signs (7)", "Days (4)"]], "over_max", (False, False), ["add_counter", "add_counter", "change_counter"]))(_counters)


def _rerolls():
    none = window("no_rerolls", Character())
    f = Feat(fid="luck", title="Luck", rerolls=(Reroll("r1", "Second try", 2, 2, "long_rest"),
                                                Reroll("r2", "By hand", 1, 1, "manual")))
    s, w, b = window("rerolls", Character(feats=(f,)))
    one, two = (b.rerolls.widgets["feat:luck:" + r] for r in ("r1", "r2"))
    before = one["text"].text(), one["value"].text(), sorted(one), sorted(two)
    tip = one["text"].toolTip()
    two["use"].click()
    QAPP.processEvents()
    two = b.rerolls.widgets["feat:luck:r2"]
    spent = two["value"].text(), two["use"].isEnabled()
    two["restore"].click()
    QAPP.processEvents()
    return (none[2].rerolls.isHidden(), b.rerolls.isHidden(), before, ("Luck" in tip, "long rest" in tip), spent,
            b.rerolls.widgets["feat:luck:r2"]["value"].text(), "rerolls" in w.blocks)


S.case("rerolls", "part C (Q461): no rerolls -> no row; with them a row in the resource column with its source, Use and "
       "(by hand only) Give back; no block of its own",
       (True, False, ("Reroll: Second try", "2 / 2", ["text", "use", "value"], ["restore", "text", "use", "value"]),
        (True, True), ("0 / 1", False), "1 / 1", False))(_rerolls)


def _old_profile():
    """A layout saved before package 68 still holds the rerolls block: the window opens without it."""
    s, w, b = window("old", Character())
    prof = dict(s.profile("classic"))
    prof["panels"] = list(prof["panels"]) + [{"id": "rerolls", "panel": "rerolls", "dock": "right", "position": [0, 620],
                                              "size": [300, 110]}]
    s.profile = lambda mode, _real=s.profile: prof if mode == "classic" else _real(mode)
    w.rebuild()
    return "rerolls" in w.blocks, "resources" in w.blocks


S.case("old-profile", "part C: a saved layout with the old rerolls block opens without it", (False, True))(_old_profile)


def _tabs():
    pools = (ResourcePool("study", "Study", 1, 0, where="class_tab"), ResourcePool("ki", "Ki", 3, 3))
    f = Feat(fid="gem", title="Gem feat", pools=(PoolGrant("gem", "Gem", max=2, start=0, actions=(
        PoolAction("pour", kind="transfer", source="mana", target="self", both_ways=True, cost_actions=1),)),))
    s, w, b = window("tabs", Character(mana=Pool(1, 1), pools=pools))
    s.dispatch("add_entry", collection="feats", record=f)
    s.dispatch("add_entry", collection="feats", record=Feat(fid="plain", title="Plain"))
    w.character_changed()
    page = w.blocks["combat"].tab_page("class")
    shown = [x["text"].text() for x in page.pools.rows.values()]
    page.pools.rows["study"]["plus"].click()
    QAPP.processEvents()
    after = [x["text"].text() for x in page.pools.rows.values()]
    feats = w.blocks["combat"].tab_page("feats")
    feats.select([r[0] for r in feats.rows].index("gem"))
    feats.press("resource")
    acts = feats.menu.actions()
    acts[0].trigger()
    feats.select([r[0] for r in feats.rows].index("plain"))
    feats.press("resource")
    return (shown, after, "pool:study" in b.rows, len(acts), "actions: 1" in acts[0].text(),
            (s.character.mana.current, s.character.pools[-1].current), feats.menu is None)


S.case("tabs", "part A: a resource of the Class tab stands only there (0 / 1, +1); part D: the exchange is reachable from "
       "the ability itself (the Feats tab, Resource...); an ability without one says so",
       (["Study: 0 / 1"], ["Study: 1 / 1"], False, 2, True, (0, 1), True))(_tabs)


def _form():
    """By hand in the window: an item gets a resource (start empty = full), then the resource gets an exchange."""
    s, w, b = window("form", Character(mana=Pool(3, 5), items=(Item(iid="rod", name="Rod"),)))
    s.set_editor_mode(True)
    d = open_form(w, "items", "rod")
    t = d.widgets["pools"]
    r = t.add_row()
    for k, v in (("name", "Spark"), ("max", "4"), ("where", "account")):
        t.set_cell(r, k, v)
    ok = d.save()
    QAPP.processEvents()
    p = s.character.pools[0]
    d = open_form(w, "pools", p.pid)
    t = d.widgets["actions"]
    r = t.add_row()
    for k, v in (("name", "Pour"), ("kind", "transfer"), ("source", "self"), ("target", "mana"), ("amount", "1"),
                 ("both_ways", "1"), ("back_name", "Take")):
        t.set_cell(r, k, v)
    ok2 = d.save()
    QAPP.processEvents()
    d = open_form(w, "pools", p.pid)                    # opened again: the yes / no cell keeps its answer
    again = d.widgets["actions"].rows()[0]["both_ways"]
    d.reject()
    row = b.rows["pool:" + p.pid]
    names = [x.text() for x in row.action_widgets]
    row.action_widgets[0].click()                       # room for 2 mana: asks how many, offers 1
    b.dialog.accept()
    return (ok, (p.where, p.current, p.max), ok2, names, (s.character.mana.current, s.character.pools[0].current),
            "Rod" in row.toolTip(), again)


S.case("form", "part A: the player gives an item a resource and the resource an action in the window: 4 of 4; one point "
       "poured: mana 3 -> 4, the resource 3", (True, ("account", 4, 4), True, ["Pour", "Take"], (4, 3), True, "1"))(_form)


def _shot():
    s, w, b = window("shot", lang="ru")
    s.dispatch("add_counter", name="\u0414\u043d\u0438 \u0434\u043e \u0431\u0430\u043b\u0430", value=12)
    s.dispatch("add_counter", name="\u0423\u043b\u0438\u043a\u0438", value=2, max=5)
    s.dispatch("add_entry", collection="feats", record=Feat(fid="luck", title="\u0423\u0434\u0430\u0447\u0430", rerolls=(
        Reroll("r1", "\u0432\u0442\u043e\u0440\u0430\u044f \u043f\u043e\u043f\u044b\u0442\u043a\u0430", 1, 1, "manual"),)))
    w.character_changed()
    w.resize(1500, 1260)
    QAPP.processEvents()
    path = os.path.join(SHOTS, "account_dark.png")
    w.grab().save(path)
    return os.path.getsize(path) > 0


S.case("shot", "the window with the group Uchyot, a reroll row and the exchange buttons (the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
