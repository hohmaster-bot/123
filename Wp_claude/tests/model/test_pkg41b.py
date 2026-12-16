"""Package 41 P2 (owner decision 1): taken records are edited through the generic form (wp/app/forms.py, edit_entry:
journal, undo). Numbers by hand from the data and RULES (gear.md: the load is the sum of the carried weights in L;
buffs.md: charges refill to their max by their rest rule). Hero: every stat 10, level 1, hit die 8, training 2000.
Run: python Wp_claude/tests/model/test_pkg41b.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character, Feat, Item, Usage  # noqa: E402

S = Suite("test_pkg41b")
TMP = tempfile.mkdtemp(prefix="wp_p41b_")


def session(tag, **kw):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(**dict(dict(training=2000), **kw)))
    return s


def _rename():
    s = session("rename")
    s.dispatch("catalog_add", **ui_data.take_params(s, "feats", "toughness"))
    r = forms.apply(s, "feats", {"title": "Iron skin"}, "toughness")
    rows = [x["id"] for x in s.view("sources", number="hp_max")["rows"] if x["id"] == "Iron skin"]
    tab = [f.title for f in s.character.feats]
    s.undo()
    return r[0].ok, tab, len(rows) > 0, [f.title for f in s.character.feats] != tab


S.case("rename", "decision 1: rename a taken feat -> the new name on the sheet and in the Sources rows of HP max; "
       "undo -> the old name", (True, ["Iron skin"], True, True))(_rename)


def _charges():
    s = session("charges", feats=(Feat(fid="rage", title="Rage", usage=Usage(3, 3, "long_rest")),))
    forms.apply(s, "feats", {"usage.charges_max": "5"}, "rage")
    after_edit = s.character.feats[0].usage
    s.dispatch("spend_charge", owner_kind="feat", owner_id="rage", n=1)
    spent = s.character.feats[0].usage.charges_current
    s.dispatch("long_rest")
    return (after_edit.charges_max, after_edit.charges_current, after_edit.recharge), spent, \
        s.character.feats[0].usage.charges_current


# max 3 -> 5 (the current 3 stays); spend 1 -> 2; the long rest refills to the max 5
S.case("charges", "decision 1: charges max 3 -> 5 (current stays 3); spend -> 2; long rest -> 5",
       ((5, 3, "long_rest"), 2, 5))(_charges)


def _weight():
    s = session("weight", items=(Item(iid="rope", name="Rope", slot="belt", weight_l=10),))
    before = s.view("items")["load"]["carried_l"]
    forms.apply(s, "items", {"weight_l": "30", "quantity": "2"}, "rope")
    after = s.view("items")["load"]["carried_l"]
    s.undo()
    return before, after, s.view("items")["load"]["carried_l"], len(s.character.log)


# rope 10 L -> 30 L x 2 = 60 L; one edit_entry = one undo step back to 10
S.case("weight", "decision 1: item weight 10 -> 30 L and quantity 2: load 10 -> 60 L; undo -> 10",
       (10, 60, 10, 2))(_weight)


def _drive():
    s = session("drive")
    s.dispatch("add_drive", name="New drive")
    did = s.character.drives[-1].did
    forms.apply(s, "drives", {"name": "Revenge", "level": "3", "principle": "Never forgive"}, did)
    d = s.character.drives[-1]
    bad = None
    try:
        forms.apply(s, "drives", {"level": "9"}, did)
    except forms.FormError as e:
        bad = e.key
    out = (d.name, d.level, d.principle, bad)
    s.undo()
    s.undo()
    return out, s.character.drives


S.case("drive", "decision 1: add a drive, edit it (level 3, limits 0..5: 9 refused); undo twice -> no drive",
       (("Revenge", 3, "Never forgive", "form.out_of_range"), ()))(_drive)


def _status_quirk_injury():
    s = session("other")
    s.dispatch("catalog_add", **ui_data.take_params(s, "statuses", s.catalog("statuses").shipped.entries[0]["id"]))
    sid = s.character.statuses[0].sid
    forms.apply(s, "statuses", {"note": "from the shaman", "duration": "end_of_combat"}, sid)
    s.dispatch("add_note", kind="quirk", name="Stubborn")
    kid = s.character.quirks[0].kid
    forms.apply(s, "quirks", {"text": "never retreats"}, kid)
    st, q = s.character.statuses[0], s.character.quirks[0]
    return st.note, st.duration, q.text


S.case("status-quirk", "decision 1: a status (note, duration) and a quirk (text) edited through the same form",
       ("from the shaman", "end_of_combat", "never retreats"))(_status_quirk_injury)

def _untouched():
    s = session("untouched", feats=(Feat(fid="rage", title="Rage"),))
    raws = {f.key: forms.text(f) for f in forms.fields(s, "feats", "rage")}
    return forms.plan(s, "feats", raws, "rage"), s.character.feats[0].usage


def _item_untouched():
    s = session("item_untouched", items=(Item(iid="rope", name="Rope", slot="belt", weight_l=10),))
    raws = {f.key: forms.text(f) for f in forms.fields(s, "items", "rope")}
    kinds = {f.key: f.kind for f in forms.fields(s, "items", "rope")}
    plan = forms.plan(s, "items", raws, "rope")
    forms.apply(s, "items", {"durable": "false"}, "rope")
    return plan, kinds["durable"], s.character.items[0].durable


S.case("optional-bool", "an optional yes / no (durable: not set = the default) keeps 'not set' when saved unchanged; "
       "'false' sets it", ([], "bool3", False))(_item_untouched)


S.case("untouched", "a feat without charges saved unchanged runs nothing (the empty charge fields stay empty)",
       ([], None))(_untouched)

def _every_form():
    s = session("every")
    for kind in ("feats", "items", "statuses"):
        for e in s.catalog(kind).shipped.entries:
            s.dispatch("catalog_add", **ui_data.take_params(s, kind, e["id"]))
    s.dispatch("add_drive", name="Drive")
    s.dispatch("add_note", kind="quirk", name="Quirk")
    s.dispatch("add_injury", severity="light")
    s.dispatch("add_pool", name="Ki", max="level + 2")
    s.dispatch("add_maneuver", name="Trip")
    bad = []
    ch = s.character
    for coll, key in (("feats", "fid"), ("items", "iid"), ("statuses", "sid"), ("drives", "did"), ("quirks", "kid"),
                      ("injuries", "jid"), ("pools", "pid"), ("attacks", "rid"), ("maneuvers", "mid")):
        for rec in getattr(ch, coll):
            oid = getattr(rec, key)
            raws = {f.key: forms.text(f) for f in forms.fields(s, coll, oid)}
            try:
                if forms.plan(s, coll, raws, oid):
                    bad.append((coll, oid, "changes"))
            except forms.FormError as e:
                bad.append((coll, oid, e.key, e.values))
    return bad, len(ch.items) + len(ch.feats) + len(ch.statuses) > 6


S.case("every-form", "every record of every form saved unchanged runs nothing and is valid (shipped feats, items, "
       "statuses, a drive, a quirk, an injury, a pool with a formula, a maneuver)", ([], True))(_every_form)

if __name__ == "__main__":
    sys.exit(S.run())
