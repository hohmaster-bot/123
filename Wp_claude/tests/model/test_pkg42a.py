"""Package 42 P1: list / table fields of the generic form engine (wp/app/form_tables.py, D40): triggers and rerolls
of a taken record, item damage dice (text only), hidden properties and weapon groups of an item, the list / table
fields of catalog entries (triggers, usage, rerolls, pack entries). Every row is checked like a field; a bad row ->
nothing saved. Numbers by hand: a reroll 2 / 2 long_rest added -> the Rerolls view shows left 2, max 2; spend one ->
1; the trigger vocabulary is data (rules_data/triggers.json): "nonsense" is not an event.
Run: python Wp_claude/tests/model/test_pkg42a.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.core.triggers import Trigger  # noqa: E402
from wp.model.character import Character, Feat, Item  # noqa: E402

S = Suite("test_pkg42a")
TMP = tempfile.mkdtemp(prefix="wp_p42a_")


def session(tag, **kw):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(**dict(dict(training=2000), **kw)))
    return s


RAGE = dict(feats=(Feat(fid="rage", title="Rage"),))


def trig(event="manual", text="Roar", action="", target="", amount="0", rid=""):
    return {"_id": rid, "event": event, "text": text, "action": action, "target": target, "amount": amount}


def _triggers():
    s = session("trig", **RAGE)
    forms.apply(s, "feats", {"triggers": [trig()]}, "rage")
    added = [(t.tid, t.event, t.text) for t in s.character.feats[0].triggers]
    forms.apply(s, "feats", {"triggers": [trig(text="Roar louder", rid="roar"),
                                          trig("long_rest", "Rest", "change_resource", "comfort", "2")]}, "rage")
    edited = [(t.tid, t.event, t.text, t.amount) for t in s.character.feats[0].triggers]
    forms.apply(s, "feats", {"triggers": [trig("long_rest", "Rest", "change_resource", "comfort", "2", "rest")]},
                "rage")
    removed = [t.tid for t in s.character.feats[0].triggers]
    s.undo()
    return added, edited, removed, [t.tid for t in s.character.feats[0].triggers]


S.case("triggers", "a trigger row added (id made from its text), edited (id kept) + a second row, the first removed; "
       "undo -> both back",
       ([("roar", "manual", "Roar")], [("roar", "manual", "Roar louder", 0), ("rest", "long_rest", "Rest", 2)],
        ["rest"], ["roar", "rest"]))(_triggers)


def _bad_trigger():
    s = session("bad", **RAGE)
    log = len(s.character.log)
    out = []
    for row in (trig(event="nonsense"), trig(action="explode"), trig(action="run_command", target="long_rest"),
                trig(amount="x")):
        try:
            forms.apply(s, "feats", {"triggers": [row]}, "rage")
            out.append("saved")
        except forms.FormError as e:
            out.append((e.key, e.values[2]))
    core = s.dispatch("edit_entry", collection="feats", oid="rage", triggers=(Trigger("t", "nonsense"),))
    return out, (core.ok, core.reason), len(s.character.log) == log, s.character.feats[0].triggers


S.case("bad-trigger", "a bad event / action / command / amount -> refused, nothing saved; the core command refuses "
       "an unknown event too",
       ([("form.bad_row", "event"), ("form.bad_row", "action"), ("form.bad_row", "target"),
         ("form.bad_row", "amount")], (False, "unknown_event"), True, ()))(_bad_trigger)


def _reroll():
    s = session("reroll", **RAGE)
    before = len(s.view("rerolls"))
    forms.apply(s, "feats", {"rerolls": [{"_id": "", "name": "Luck", "charges_max": "2", "charges_current": "2",
                                          "recharge": "long_rest"}]}, "rage")
    row = s.view("rerolls")[0]
    s.dispatch("spend_reroll", ref=row[0])
    left = s.view("rerolls")[0][4]
    bad = None
    try:
        forms.apply(s, "feats", {"rerolls": [{"_id": "luck", "name": "Luck", "charges_max": "2",
                                              "charges_current": "1", "recharge": "sometimes"}]}, "rage")
    except forms.FormError as e:
        bad = e.values[2]
    s.undo()
    s.undo()
    return before, row[3:], left, bad, len(s.view("rerolls"))


S.case("reroll", "a reroll Luck 2 / 2 long_rest added in the form -> the Rerolls view row (Luck, 2, 2, long_rest); "
       "spend -> 1; a bad recharge refused; undo twice -> no reroll",
       (0, ("Luck", 2, 2, "long_rest"), 1, "recharge", 0))(_reroll)


SWORD = dict(items=(Item(iid="sword", name="Sword", kind="WEAPON", groups=("contact",)),))


def _groups():
    s = session("groups", **SWORD)
    forms.apply(s, "items", {"groups": [{"_id": "", "group": "contact"}, {"_id": "", "group": "basic_simple"}],
                             "damage_medium": "1d8", "damage_text": "1d8 / 1d6"}, "sword")
    it = s.character.items[0]
    saved = (it.groups, it.damage_medium, it.damage_text)
    bad = None
    try:
        forms.apply(s, "items", {"groups": [{"_id": "", "group": "no_such_group"}]}, "sword")
    except forms.FormError as e:
        bad = (e.key, e.values[1], e.values[2])
    s.undo()
    return saved, bad, s.character.items[0].groups, s.character.items[0].damage_medium


S.case("groups", "item weapon groups contact + basic_simple and damage 1d8 (text) saved; an unknown group refused; "
       "undo -> contact only, no damage text",
       ((("contact", "basic_simple"), "1d8", "1d8 / 1d6"), ("form.bad_row", 1, "group"), ("contact",), ""))(_groups)


def _hidden():
    s = session("hidden", **SWORD)
    forms.apply(s, "items", {"hidden_properties": [{"_id": "", "text": "Sings at night", "min_qualification": "2",
                                                    "tab": "activated"}]}, "sword")
    h = s.character.items[0].hidden_properties
    return [(x.hid, x.text, x.min_qualification, x.tab) for x in h]


S.case("hidden", "a hidden property row: text, qualification 2, tab activated (id from the text)",
       [("sings_at_night", "Sings at night", 2, "activated")])(_hidden)


def _catalog():
    s = session("cat")
    fs = {f.key: f for f in forms.fields(s, "catalog:race_abilities", "hunt_for_incarnations")}
    rows = forms.text(fs["triggers"])
    rows[0]["amount"] = "-5"
    rows.append(trig("combat_end", "Hunt ends"))
    r = forms.apply(s, "catalog:race_abilities", {"triggers": rows, "usage": [{"_id": "", "charges": "3",
                                                                               "recharge": "long_rest"}]},
                    "hunt_for_incarnations")
    e = next(x for x, _l in cs.merged(s.catalog("race_abilities")) if x["id"] == "hunt_for_incarnations")
    return r[0].ok, [(t["tid"], t.get("amount", 0)) for t in e["triggers"]], dict(e["usage"]), \
        e["triggers"][1]["action"]


S.case("catalog", "a race ability: trigger 1 amount -4 -> -5, a new row (id from its text), usage 3 long_rest; the "
       "untouched row keeps its action",
       (True, [("hunt_pay", -5), ("hunt", 0), ("hunt_ends", 0)], {"charges": 3, "recharge": "long_rest"},
        "add_status"))(_catalog)


def _unchanged():
    s = session("same")
    n = 0
    for kind in ("race_abilities", "packs", "weapons", "feats", "items", "statuses", "spells", "weapon_groups",
                 "trainings", "skills", "armor_shields", "classes"):
        for e, _l in cs.merged(s.catalog(kind)):
            fs = forms.fields(s, "catalog:" + kind, e["id"])
            n += len(forms.plan(s, "catalog:" + kind, {f.key: forms.text(f) for f in fs}, e["id"]))
    return n


S.case("unchanged", "every shipped catalog entry saved untouched in its form -> no command (lists, tables, whole "
       "numbers from a list of allowed values, absent fields)", 0)(_unchanged)

if __name__ == "__main__":
    sys.exit(S.run())
