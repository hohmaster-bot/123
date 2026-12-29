"""Package 79b part A: "Create..." through the window in PLAY mode - every type made with only its main fields, taken,
the numbers right; a weapon from a pattern with another stat; the pattern keeps its rare fields.
Run: python Wp_claude/tests/ui/test_p79ba.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402
from wp.ui.create_dialog import open_chooser, open_view  # noqa: E402

from test_p70a import page  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p79ba")


def hero(tag, **changes):
    s = Session(os.path.join(kit.TMP, tag, "characters"), os.path.join(kit.TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    ch = replace(factory.new_character(), **dict({"training": 500}, **changes))
    dex = replace(ch.abilities["dex"], base=14)         # Str 10 (+0), Dex 14 (+2)
    s.new("Hero", replace(ch, abilities=dict(ch.abilities, dex=dex)))
    w.character_changed()
    w.resize(1366, 768)
    w.show()
    kit.settle()
    return s, w


def make(w, view, texts=(), take=True, boxes=None, pattern="", preset=None, rows=()):
    """The player's way: the form of the type, its fields, "save to my catalog" with the tick."""
    d = open_view(w, view, take=take, pattern=pattern, preset=preset)
    for key, value in dict(texts).items():
        d.set_text(key, value)
    for key, row in rows:
        d.widgets[key].add_row(row)
    if boxes is not None:
        boxes(d)
    assert d.save(), d.message.text()
    return d


def effect(d, box, target, value):
    """An effect through the effect editor of the form."""
    dlg = d.boxes[box].open()
    dlg.set_form(target=target, value=value)
    r = dlg.act("add")
    assert r.ok, dlg.message.text()
    dlg.accept()


def item(s, name):
    return next(i for i in s.character.items if i.name == name)


def attack(s, iid):
    from wp.app import attack_rows as ar
    return next(r for r in ar.rows(s) if r.get("weapon") == iid)


@S.case("chooser", "five groups, every type a button; the group of the catalog tab is marked", True)
def _():
    s, w = hero("chooser")
    d = open_chooser(w, "armor_shields")
    types = [t for _g, ts in cr.CHOOSER for t in ts]
    return (len(cr.CHOOSER) == 5 and set(d.buttons) == set(types) == set(cr.VIEWS) and d.group == "item"
            and d.buttons["armor"].isDefault())


@S.case("main-only", "the form of a weapon: the main section open, the others folded, nothing of the catalog lost", True)
def _():
    s, w = hero("sections")
    d = open_view(w, "weapon")
    main = dict(cr.layout("weapon", d.fields))["main"]
    every = [k for _n, keys in cr.layout("weapon", d.fields) for k in keys if not k.startswith("@")]
    have = [f.key for f in d.fields if f.key not in ("effects_off", "effects_on", "usage", "maneuvers")]       # each stands as its box
    return (d.sections["main"].opened() and not d.sections["extra"].opened() and not d.sections["all"].opened()
            and "name_en" not in main and set(have) <= set(every) and len(every) == len(set(every)))


@S.case("weapon", "a weapon with main fields only: taken, held, its attack and damage at once (play mode)", True)
def _():
    s, w = hero("weapon")
    make(w, "weapon", {"name": "Own saw", "damage_medium": "1d8", "hands": "1", "price_sp": "30"})
    it = item(s, "Own saw")
    assert s.dispatch("equip_hands", iid=it.iid).ok
    r = attack(s, it.iid)
    return (not s.editor_mode and r["dice"] == "1d8" and r["available"] and it.price_sp == 30
            and it.groups == ("basic_simple",))


@S.case("pattern-stat", "a weapon from a catalog pattern with Dex to hit and damage: +2 over the pattern with Str", True)
def _():
    s, w = hero("pattern")
    make(w, "weapon", {"name": "By Str"}, pattern="stiletto")
    d = open_view(w, "weapon", take=True, pattern="stiletto")
    named = d.widgets["name"].text()
    d.set_text("name", "By Dex")
    d.set_text("attack_stat", "dex")
    d.set_text("damage_stat", "dex")
    assert d.save(), d.message.text()
    hits, damage = [], []
    for name in ("By Str", "By Dex"):
        iid = item(s, name).iid
        assert s.dispatch("equip_hands", iid=iid).ok
        hits.append(attack(s, iid)["to_hit"])
        damage.append(attack(s, iid)["damage"])
        assert s.dispatch("unequip_hands", iid=iid).ok
    own = [i for i in (item(s, "By Str"), item(s, "By Dex"))]
    return (hits[1] - hits[0] == 2 and damage[1] - damage[0] == 2 and "(" in named and own[0].source != "catalog:stiletto"
            and own[0].damage_medium == own[1].damage_medium != "")


@S.case("armor-shield", "armor and a shield with main fields: worn, the AC grows by their bonuses", (3, 2))
def _():
    s, w = hero("armor")
    make(w, "armor", {"name": "Own armor", "ac_bonus": "3", "max_dex": "4"})
    make(w, "shield", {"name": "Own shield", "ac_bonus": "2"})
    from wp.model import derived_view as dv
    base = dv.ac(s.character)
    assert s.dispatch("equip_item", iid=item(s, "Own armor").iid).ok
    worn = dv.ac(s.character)
    assert s.dispatch("equip_hands", iid=item(s, "Own shield").iid).ok
    return worn - base, dv.ac(s.character) - worn


@S.case("worn-thing", "a thing for a doll slot with an effect set up in the form: put on, the number moves", 2)
def _():
    s, w = hero("worn")
    before = s.view("sources", number="fort")["total"]
    make(w, "worn", {"name": "Own ring"}, preset={"slot": "fingers"},
         boxes=lambda d: effect(d, "@effects_off", "save:fort", "2"))
    it = item(s, "Own ring")
    assert it.slot == "fingers" and s.dispatch("equip_item", iid=it.iid).ok
    return s.view("sources", number="fort")["total"] - before


@S.case("consumable", "a consumable with a one-time change: using it spends one and changes the counter", (2, 4))
def _():
    s, w = hero("consumable")
    make(w, "consumable", {"name": "Own draught", "quantity": "3"}, rows=[("on_use", {"resource": "money", "amount": "4"})])
    it, coins = item(s, "Own draught"), s.character.coins
    assert it.consumable and s.dispatch("use_consumable", iid=it.iid).ok
    return item(s, "Own draught").quantity, s.character.coins - coins


@S.case("thing", "a plain thing: name, text, weight, quantity, price", ("Rope", 2, 1.5, 7))
def _():
    s, w = hero("thing")
    make(w, "thing", {"name": "Rope", "quantity": "2", "weight_l": "1.5", "price_sp": "7", "text": "hemp"})
    it = item(s, "Rope")
    return it.name, it.quantity, it.weight_l, it.price_sp


@S.case("base-buff", "a base buff: uses come back at the end of the cycle by default; taken to the base", True)
def _():
    s, w = hero("buff")

    def uses(d):
        box = d.boxes["@usage"]
        first = box.recharge.currentData()
        box.uses.setValue(2)
        assert first == "cycle_end"
    make(w, "base_buff", {"name": "Own altar", "base_slot_cost": "1"}, boxes=uses)
    it = item(s, "Own altar")
    return it.base_buff and not it.carried and it.usage.charges_max == 2 and it.usage.recharge == "cycle_end"


@S.case("ability-mana", "an ability that costs 2 mana: its button spends it, refused when short", (True, 2, False))
def _():
    s, w = hero("mana", caster="mana", mana=Pool(3, 5))

    def cost(d):
        box = d.boxes["@cost"]
        assert box.select("mana")
        box.amount.setValue(2)
    make(w, "ability", {"name": "Own burn"}, boxes=cost)
    f = next(x for x in s.character.feats if x.title == "Own burn")
    before = s.character.mana.current
    ok = s.dispatch("use_active", fid=f.fid, aid="use").ok
    spent = before - s.character.mana.current
    return ok, spent, s.dispatch("use_active", fid=f.fid, aid="use").ok


@S.case("ability-ki", "an ability with its own new resource (Ki, maximum 3): made at once, the button spends it", (3, 2))
def _():
    s, w = hero("ki")

    def cost(d):
        box = d.boxes["@cost"]
        assert box.select("grant")
        box.name.setText("Ki")
        box.maximum.setText("3")
    make(w, "ability", {"name": "Own strike"}, boxes=cost)
    pool = next(p for p in s.character.pools if p.name == "Ki")
    f = next(x for x in s.character.feats if x.title == "Own strike")
    had = pool.current
    assert s.dispatch("use_active", fid=f.fid, aid="use").ok
    return had, next(p for p in s.character.pools if p.name == "Ki").current


@S.case("ability-charges", "an ability with its own charges: two presses, the third refused", (True, True, False))
def _():
    s, w = hero("charges")

    def cost(d):
        box = d.boxes["@cost"]
        assert box.select("charges")
        box.charges.setValue(2)
    make(w, "ability", {"name": "Own cry"}, boxes=cost)
    f = next(x for x in s.character.feats if x.title == "Own cry")
    return tuple(s.dispatch("use_active", fid=f.fid, aid="use").ok for _ in range(3))


@S.case("spell-feat", "a spell and a feat with an effect", (2, 3, 1))
def _():
    s, w = hero("spell")
    make(w, "spell", {"name": "Own ray", "circle": "2", "mana_cost": "3"})
    sp = next(x for x in s.character.spells if x.name == "Own ray")
    before = s.view("sources", number="ref")["total"]
    make(w, "feat", {"name": "Own feat"}, boxes=lambda d: effect(d, "@effects", "save:ref", "1"))
    return sp.circle, sp.mana_cost, s.view("sources", number="ref")["total"] - before


@S.case("statuses", "a buff, a debuff, a poison: on the sheet, inactive, with their kinds", ("buff", "debuff", "1d4"))
def _():
    s, w = hero("status")
    make(w, "buff", {"name": "Own blessing"})
    make(w, "debuff", {"name": "Own curse"})
    make(w, "poison", {"name": "Own venom", "per_tick_dice": "1d4"})
    st = {x.name: x for x in s.character.statuses}
    return st["Own blessing"].kind, st["Own curse"].kind, st["Own venom"].per_tick_dice


@S.case("others", "a race ability, a skill, a training kind, without the take tick a class", True)
def _():
    s, w = hero("others")
    make(w, "race_ability", {"name": "Own wings", "race": "own"})
    make(w, "skill", {"name": "Own craft", "stat": "int"})
    make(w, "training", {"name": "Own drill", "price": "5"}, take=False)
    d = open_view(w, "class")
    ticked = d.take.isChecked()
    d.set_text("name", "Own class")
    assert d.save(), d.message.text()
    names = [e["id"] for e in [ui_data.catalog_entry(s, "trainings", "own_drill")] if e]
    return (any(f.title == "Own wings" for f in s.character.feats) and any(k.name == "own_craft" for k in s.character.skills)
            and names == ["own_drill"] and not ticked and not s.character.class_id)


@S.case("inventory", "Inventory: \"Create...\" opens the chooser with the take tick on; editing uses the view", True)
def _():
    s, w = hero("inventory")
    d = page(w, "inventory").press("new_item")
    form = d.pick("thing")
    ticked = form.take.isChecked()
    form.set_text("name", "Box")
    assert form.save(), form.message.text()
    s.set_editor_mode(True)
    cat = open_page(w, "catalogs")
    from wp.ui.form_dialog import open_form
    edit = open_form(w, "catalog:items", "box")
    edit.set_text("text", "a box")
    assert edit.save(), edit.message.text()
    return ticked and cat is not None and hasattr(edit, "sections") and ui_data.catalog_entry(s, "items", "box")["text"] == "a box"


if __name__ == "__main__":
    sys.exit(S.run())
