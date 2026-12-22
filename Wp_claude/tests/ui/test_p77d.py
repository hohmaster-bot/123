"""Package 77: a form opened and saved with nothing typed changes nothing (found by the check of all forms: a spell got the duration
"infinite", a class of the catalog the BAB growth "good", a ready pack another ability of the same name, a pool another rest). Every form
of the sheet over every record of the hero, and the catalog entries that used to change; the whole catalog: tests/walkthrough/p77_forms.py.
Run: python Wp_claude/tests/ui/test_p77d.py"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402
from wp.app import forms  # noqa: E402
from wp.commands import edit_cmds  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402

S = Suite("test_p77d")
s, w, _p = kit.hero("forms")
s.set_editor_mode(True)


def todo(form, oid):
    return forms.plan(s, form, open_form(w, form, oid).raws(), oid)


@S.case("sheet", "every form of the sheet over every record of the hero: nothing to do", [])
def _():
    bad = []
    for form, d in forms.DEF["forms"].items():
        rows = getattr(s.character, d.get("collection", form), None)
        if not isinstance(rows, tuple):
            continue
        key = edit_cmds._collection(d.get("collection", form))
        bad += [(form, edit_cmds._oid(r, key)) for r in rows if todo(form, edit_cmds._oid(r, key))]
    return bad


# koldun: no BAB growth of its own; mordon: two abilities of one name; dynamo: a pool without "restore"; volsh_tower: level 0
CASES = (("classes", "koldun"), ("packs", "mordon"), ("race_abilities", "dynamo"), ("class_abilities", "volsh_tower"),
         ("class_abilities", "koldun_eldri_hate"), ("statuses", "blinded"), ("weapons", "dagger"), ("items", "rope"), ("spells", "haste"))


@S.case("catalog", "the entries of the catalog that used to change by themselves: nothing to do", [])
def _():
    return [(k, e) for k, e in CASES if todo("catalog:" + k, e)]


@S.case("duration", "the duration of a spell is a text of the player: typed and kept (it was a list of the ends of a status)", ("10 min", "10 min"))
def _():
    sp = s.character.spells[1].spid
    d = open_form(w, "spells_own", sp)
    d.set_text("duration", "10 min")
    d.save()
    return next(x.duration for x in s.character.spells if x.spid == sp), open_form(w, "spells_own", sp).widgets["duration"].text()


@S.case("holder", "the list of holders of an ability: every one of them is taken by the command (a status that is off was offered and refused)",
        (True, [], False))
def _():
    w.blocks["tabs"].select("feats")
    pg = w.blocks["tabs"].pages["feats"]
    refs = [pg.holder.itemData(i) for i in range(1, pg.holder.count())]
    off = next(x.sid for x in s.character.statuses if not x.active)
    fid = s.character.feats[0].fid
    refused = [r for r in refs if r != "feat:" + fid and not s.dispatch("set_held_by", collection="feats", oid=fid, holder=r).ok]
    return len(refs) > 10, refused, "status:" + off in refs


@S.case("silent", "the tab of the trainings: Remove and Buy without a fitting row say what to do", (True, True))
def _():
    w.blocks["tabs"].select("training")
    pg = w.blocks["tabs"].pages["training"]
    pg.catalog.setCurrentCell(-1, -1)
    out = []
    for press, key in ((lambda: pg.buttons["remove_taken"].click(), "tabs_page.training.not_taken"),
                       (lambda: pg.buy_button.click(), "tabs_page.pick_row")):
        pg.block.message.setText("")
        press()
        out.append(pg.block.message.text() == pg._tr(key))
    return tuple(out)


@S.case("answer", "the line of a counted number (level 1 + 6 typed = 7) is a result, not an error", (True, "success"))
def _():
    from wp.app import ui_data
    s.dispatch("catalog_add", kind="class_abilities", entry=ui_data.catalog_entry(s, "class_abilities", "koldun_cerano_cloud"))
    w.answer_int = 6
    b = next(x for x in w.blocks.values() if hasattr(x, "press_active"))
    b.press_active("koldun_cerano_cloud", "cloud_bolt", {"ask": "vuln_bonus"}, "bolt")
    return "= 7" in b.message.text(), b.message.property("state")


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)
