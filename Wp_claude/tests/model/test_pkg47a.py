"""Package 47 P2: the catalog tab "Mekhaniki" and the rule sets Klassik / Godbaund / Ranniag (RULES/modules.md; owner
2026-12-07). Owner lines quoted in transliteration:
- "Klassik eto otkat raboty programmy k zavodskim (klassicheskim, bazovym, startovym) nastrojkam soglasno pravilam".
- Godbaund: "daet vozmozhnost' uchit' vsem klassam vse zaklinanija (opisanie) i zapreshchaet brat' sloty v klassy".
- Ranniag: "dobavlenie Brenda v predmet"; "V sluchae perekhoda v drugie mekhaniki brend pishetsja posle imeni
  [nazvanie brenda]"; "Bazovaja baza rastet na 3"; the end of mission (gear wear); the exhaustion (energija).
- Switching later: editor mode only, the warning "pravila izmenjatsja"; NOTHING is converted or deleted.
Numbers by hand from RULES (classes_magic.md, rest.md, gear.md) and the package text.
Run: python Wp_claude/tests/model/test_pkg47a.py"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from dataclasses import replace  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.model import switches  # noqa: E402
from wp.model.character import Character, Item, Usage  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg47a")
MECH = {e["id"]: e for e in cs.load_shipped("mechanics").entries}
SWORD = "\u041c\u0435\u0447"
BRAND = "\u0411\u0440\u0435\u043d\u0434"
TMP = tempfile.mkdtemp(prefix="wp_p47a_")


def ruled(ch, mid):
    return dispatch(ch, "catalog_add", kind="mechanics", entry=MECH[mid]).state


def refused(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return None


def caster():
    """A slot caster, level 1: mana 10/10, circle 1 slots 2/2; BP 1, balance bonus 3 -> balance max 0 + 1 + 3 = 4."""
    return Character(caster="slots", mana=Pool(10, 10), slots={1: Pool(2, 2)}, bp_current=1, balance_bonus=3,
                     balance_current=4)


def session(tag, ch):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", ch)
    return s


# ------------------------------------------------------------------ the tab and its data
def _drop(d, key):
    if isinstance(d, dict):
        d.pop(key, None)
        for v in d.values():
            _drop(v, key)
    elif isinstance(d, list):
        for v in d:
            _drop(v, key)
    return d


def _data():
    old = cio.loads(json.dumps(_drop(json.loads(cio.dumps(ruled(Character(), "ranniag"))), "mechanics")))
    texts = all(len(e.get("text", "")) > 20 for e in MECH.values())
    return sorted(MECH), texts, Character().mechanics.mid, old.mechanics.mid, old.mechanics.chosen


# owner: "Exactly one is active; Klassik is the default for new and old characters"; every entry carries a text
S.case("data", "3 entries with a text; new character Classic; an old file without the field -> Classic, not chosen",
       (["classic", "godbound", "ranniag"], True, "classic", "classic", False))(_data)


def _switch_data():
    bad = []
    for e in MECH.values():
        for x in e.get("effects", ()):
            t = x["target"]
            if t.startswith(switches.PREFIX):
                spec = switches.SWITCHES.get(t[len(switches.PREFIX):])
                if spec is None or x["note"] not in spec["allowed"]:
                    bad.append((e["id"], t))
    return bad, list(MECH["classic"].get("effects")), len(MECH["godbound"]["effects"]), len(MECH["ranniag"]["effects"])


# owner: "The rule sets are data (constants / switches per entry)": every switch named is declared with its value;
# Classic has no effect ("every current rule, unchanged")
S.case("switch-data", "rule sets are data: declared switches only; Classic no effects; Godbound 3, Ranniag 4",
       ([], [], 3, 4))(_switch_data)


def _classic():
    ch = replace(caster(), items=(Item("sword", SWORD, brand=BRAND),))
    c = ruled(ch, "classic")

    def nums(x):
        return (sn.base_slots(x), dv.balance_pool(x).max, {k: (p.current, p.max) for k, p in sn.slot_pools(x).items()},
                dv.item_view(x, "sword").title)
    return nums(ch), nums(c) == nums(ch), c.mechanics.mid


# owner: Klassik = the factory rules: the same numbers as before (base 5, balance max 4, slots 2/2, the brand after
# the name as before any rule set existed)
S.case("classic-same", "Classic = factory: base 5, balance 4, slots {1: 2/2}, 'Mech [Brend]'; taken -> the same",
       ((5, 4, {1: (2, 2)}, SWORD + " [" + BRAND + "]"), True, "classic"))(_classic)


# ------------------------------------------------------------------ Godbound
def _gb_slots():
    c = dispatch(Character(), "set_slots", circle=1, value=2).state
    return {k: (p.current, p.max) for k, p in c.slots.items()}, refused(ruled(Character(), "godbound"), "set_slots",
                                                                       circle=1, value=2)


# owner Godbaund "zapreshchaet brat' sloty v klassy": a slot purchase is refused (Classic takes 2 slots of circle 1)
S.case("gb-slots", "Classic set_slots circle 1 = 2 -> 2/2; Godbound -> refused slots_forbidden",
       ({1: (2, 2)}, "slots_forbidden"))(_gb_slots)


def _gb_spells():
    spell = {"id": "test_volsh_only", "name": "Volsh only", "circle": 1, "classes": ["volshebnik"]}
    out = []
    for mid in ("godbound", "classic"):
        ch = ruled(ck.pack(ck.hero(), "koldun_1").state, mid)
        new = dispatch(ch, "catalog_add", kind="spells", entry=spell).state
        out.append([s.name for s in new.spells])
    return out, ruled(Character(), "godbound").mechanics.effects[0].note


# owner Godbaund "daet vozmozhnost' uchit' vsem klassam vse zaklinanija": a Koldun learns a spell of the Volshebnik
# list; Classic: the class list of a spell is a label (package 42 P4, nothing checked; Q350)
S.case("gb-spells", "Godbound: Koldun learns a Volshebnik spell; Classic too (labels only); switch any",
       ([["Volsh only"], ["Volsh only"]], "any"))(_gb_spells)


def _gb_mana():
    out = []
    for mid in ("classic", "godbound"):
        c = dispatch(replace(ruled(caster(), mid), in_combat=True), "cast_spell", circle=1).state
        out.append((c.slots[1].current, c.mana.current, c.balance_current, c.overload, len(sn.slot_pools(c))))
    return out


# classes_magic.md: a non-mana caster spends a slot, no balance, overload 2X (X = 2): slot 2 -> 1, overload 4;
# owner Godbound "slot casters use mana and cast by the mage rules": circle 1 = 1 mana (circle table), balance = the
# mana cost 1, overload X = 2: mana 10 -> 9, balance 4 -> 3; the stored slots 2/2 untouched and not shown
S.case("gb-mana", "Classic: slot 1/2, mana 10, balance 4, overload 4; Godbound: slots 2/2 kept (hidden), mana 9, "
       "balance 3, overload 2", [(1, 10, 4, 4, 1), (2, 9, 3, 2, 0)])(_gb_mana)


# ------------------------------------------------------------------ Ranniag
def _rn_brand():
    s = session("brand", Character(items=(Item("sword", SWORD),)))
    before = "brand" in [f.key for f in forms.fields(s, "items", "sword")]
    s.dispatch("catalog_add", kind="mechanics", entry=MECH["ranniag"])
    line = "brand" in [f.key for f in forms.fields(s, "items", "sword")]
    ok = all(r.ok for r in forms.apply(s, "items", {"brand": BRAND}, oid="sword"))
    v = s.view("items")["items"][0]
    rn = (v.title, v.brand)
    s.editor_mode = True
    s.dispatch("catalog_add", kind="mechanics", entry=MECH["classic"])
    v = s.view("items")["items"][0]
    return before, line, ok, rn, (v.title, v.brand), s.character.items[0].brand


# owner Ranniag "dobavlenie Brenda v predmet": an EDITABLE line in the form and the view; Classic: "brend pishetsja
# posle imeni [nazvanie brenda]" -> "Mech [Brend]"; the brand is kept
S.case("rn-brand", "Classic form has no brand line; Ranniag has it, edited 'Brend' -> line; Classic 'Mech [Brend]'",
       (False, True, True, (SWORD, BRAND), (SWORD + " [" + BRAND + "]", ""), BRAND))(_rn_brand)


def _rn_base():
    ch = Character()
    rn = ruled(ch, "ranniag")
    return sn.base_slots(ch), sn.base_slots(rn), sn.base_slots(ruled(rn, "classic"))


# owner "Bazovaja baza rastet na 3": base start 5 (constant training.base_start) -> 8; back to Classic 5
S.case("rn-base", "base slots Classic 5, Ranniag 5 + 3 = 8, back to Classic 5", (5, 8, 5))(_rn_base)


def _gear():
    return (Item("armor", "Armor", slot="armor", equipped=True, hp=10), Item("sword", "Sword", kind="weapon", hands=1, in_hands=True, hp=6, hp_current=0),
            Item("rope", "Rope"), Item("chest", "Chest", carried=False, hp=10),
            Item("wand", "Wand", hp=5, usage=Usage(charges_max=3, charges_current=3)),
            Item("potion", "Potion", consumable=True, quantity=3))


def _rn_mission():
    ch = ruled(Character(items=_gear()), "ranniag")
    new = dispatch(ch, "end_mission").state
    by = {it.iid: it for it in new.items}
    return (by["armor"].hp_current, by["sword"].hp_current, by["rope"] == ch.items[2], by["chest"] == ch.items[3],
            itm.hp_current(by["wand"]), by["wand"].usage.charges_current, by["potion"].quantity,
            refused(Character(items=_gear()), "end_mission"))


# owner (package 81 A1): a thing with charges / a quantity loses 1 of them INSTEAD of HP, every other thing 1 HP:
# armor 10 -> 9, sword 0 stays 0, rope (no HP) unchanged, the chest at the base unchanged, wand HP stays 5 and charges
# 3 -> 2, potions 3 -> 2; Classic refuses (no_gear_wear)
S.case("rn-mission", "end of mission: armor 9, sword 0, rope same, chest same, wand 5 HP 2 charges, potions 2; "
       "Classic refused", (9, 0, True, True, 5, 2, 2, "no_gear_wear"))(_rn_mission)


def tired():
    """HP 4 (d4) -> BP max ceil(4 / 4) = 1, BP 1; balance bonus 3 -> natural balance max 0 + 1 + 3 = 4."""
    return Character(hp_rolls=(4,), hit_die=4, hp_current=4, bp_current=1, balance_bonus=3, balance_current=4)


def _fight(ch):
    c = dispatch(ch, "start_combat").state
    return dispatch(replace(c, balance_cap_hits=2), "end_combat").state    # two hits lowered the cap 4 -> 2


def _rn_energy():
    c = _fight(tired())
    classic = (dv.balance_pool(c).max, c.energy_lost)
    r = _fight(ruled(tired(), "ranniag"))
    after = (dv.balance_pool(r).max, r.energy_lost)
    ticked = dv.balance_pool(dispatch(r, "tick").state).max
    rest = dispatch(r, "short_rest").state
    rested = (dv.balance_pool(rest).max, rest.energy_lost, rest.bp_current)
    bp = dispatch(rest, "restore_energy").state
    full = (dv.balance_pool(bp).max, bp.energy_lost, bp.bp_current)
    lr = dispatch(r, "long_rest").state
    long_rest = (lr.energy_lost, dv.balance_pool(lr).max, lr.balance_current)
    return (classic, after, ticked, rested, full, refused(bp, "restore_energy"), refused(tired(), "restore_energy"),
            long_rest)


# rest.md: balance max = armor 0 + current BP 1 + bonus 3 = 4; two hits in combat -> cap 2. Classic: the cap is
# computed again after combat (4). Owner Ranniag: "does NOT regenerate after combat" -> 2 (2 lost); a tick out of
# combat keeps 2; "a short rest gives +1" -> 3 (lost 1; BP 1 + 1 above max is lost at Apply -> 1); "1 BP restores it
# to max" -> lost 0, BP 0, max = 0 + 0 + 3 = 3 (the spent BP is part of the max, rest.md); full -> energy_full;
# Classic -> no_energy; package 48 (owner Q351 "Dlinnyj polnost'yu regenit vse"): the long rest restores the energy
# fully: lost 0, max 0 + BP 1 + 3 = 4, current balance 4
S.case("rn-energy", "Classic (4, 0); Ranniag (2, 2), tick 2, short rest (3, 1, 1), 1 BP (3, 0, 0); refusals; long "
       "(0, 4, 4)", ((4, 0), (2, 2), 2, (3, 1, 1), (3, 0, 0), "energy_full", "no_energy", (0, 4, 4)))(_rn_energy)


# ------------------------------------------------------------------ switching
def _switching():
    ch = Character(slots={1: Pool(1, 3)}, mana=Pool(5, 8), items=(Item("sword", SWORD, brand=BRAND),), energy_lost=2,
                   bp_current=1, balance_bonus=3)
    out = []
    for mid in ("godbound", "classic", "ranniag", "classic"):
        ch = ruled(ch, mid)
        out.append(({k: (p.current, p.max) for k, p in ch.slots.items()}, len(sn.slot_pools(ch)),
                    (ch.mana.current, ch.mana.max), ch.items[0].brand, ch.energy_lost, dv.balance_pool(ch).max))
    return out


# owner: "NOTHING is converted or deleted. Slots and mana are stored separately; the rule set only decides what is
# shown and what pays. Back to Klassik: the slots return exactly as they were." Balance max 0 + 1 + 3 = 4, Ranniag
# minus the stored lost energy 2 = 2
S.case("switching", "Godbound / Classic / Ranniag / Classic keep slots 1/3, mana 5/8, the brand, the lost energy 2",
       [({1: (1, 3)}, 0, (5, 8), BRAND, 2, 4), ({1: (1, 3)}, 1, (5, 8), BRAND, 2, 4),
        ({1: (1, 3)}, 1, (5, 8), BRAND, 2, 2), ({1: (1, 3)}, 1, (5, 8), BRAND, 2, 4)])(_switching)


def _editor():
    s = session("editor", Character())
    first = s.dispatch("catalog_add", kind="mechanics", entry=MECH["ranniag"]).ok
    later = s.dispatch("catalog_add", kind="mechanics", entry=MECH["classic"]).reason
    s.editor_mode = True
    r = s.dispatch("catalog_add", kind="mechanics", entry=MECH["classic"])
    again = s.dispatch("catalog_add", kind="mechanics", entry=MECH["classic"]).reason
    return first, later, r.ok, tuple(r.info.get("warnings", ())), again, s.character.mechanics.mid


# owner: "Switching later: editor mode only, with a warning 'pravila izmenjatsja'"; the first choice is free
S.case("editor", "first pick ok; later outside the editor refused; in the editor ok + rules_change; same -> active",
       (True, "editor_mode_needed", True, ("rules_change",), "mechanics_active", "classic"))(_editor)


def _save_load():
    ch = replace(ruled(Character(slots={1: Pool(1, 3)}, items=(Item("sword", SWORD, brand=BRAND),)), "ranniag"),
                 energy_lost=1)
    back = cio.loads(cio.dumps(ch))
    return back == ch, back.mechanics.mid, back.items[0].brand, back.energy_lost


S.case("save-load", "the rule set, the brand and the lost energy survive save / load",
       (True, "ranniag", BRAND, 1))(_save_load)

if __name__ == "__main__":
    sys.exit(S.run())
