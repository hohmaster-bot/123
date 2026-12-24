"""Package 85 parts B0 and B: the goods of the six shops of Ranniag - take and remove, the brand with the thing, money,
the armor table by hand, Maleficus. Run: python Wp_claude/tests/model/test_p85c.py"""
import os
import sys
import tempfile
from dataclasses import fields

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import organisations as og  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model.character import Character  # noqa: E402
from dataclasses import replace  # noqa: E402

S = Suite("test_p85c")
TMP = tempfile.mkdtemp(prefix="wp_p85c_")
SHOPS = ("gacha", "iron_fist", "mordo", "nikola", "kashit", "maleficus")
KINDS = ("weapons", "armor_shields", "items")
JOURNAL = ("log", "log_seq")

# by hand from the documents: AC, touch, max dex, skill penalty, speed penalty, mana penalty, failure %, hardness, HP, L
ARMOR = {"gacha_moss": (1, 0, 5, 0, 0, 0, 0, 3, 2, 10), "gacha_quilt": (2, 0, 3, 2, 0, 3, 20, 4, 2, 10),
         "gacha_kazhanka": (2, 0, 4, 1, 0, 3, 15, 2, 6, 10), "gacha_leather": (2, 0, 6, 1, 0, 1, 0, 4, 2, 10),
         "gacha_studded": (3, 0, 5, 2, 0, 2, 0, 5, 2, 10), "gacha_buckler": (1, 0, 6, 1, 0, 1, 0, 5, 2, 1),
         "fist_chain_shirt": (4, 0, 4, 3, 0, 3, 25, 10, 2, 10), "fist_breastplate": (6, 1, 3, 4, 5, 2, 25, 10, 2, 30),
         "fist_rough_mail": (6, 0, 3, 4, 5, 5, 40, 10, 3, 30), "fist_chainmail": (6, 1, 4, 3, 5, 4, 20, 10, 2, 20),
         "fist_light_shield": (1, 0, 6, 1, 0, 1, 10, 5, 2, 1), "fist_heavy_shield": (2, 0, 4, 2, 0, 2, 20, 5, 2, 10),
         "mordo_priest": (1, 0, 8, 0, 0, 0, 0, 5, 2, 1)}


def hero(tag, rules="ranniag", coins=1000):
    s = Session(os.path.join(TMP, tag, "c"), os.path.join(TMP, tag, "s"))
    s.character = Character(name="B", coins=coins)
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", rules))
    return s


def goods(s):
    return [(k, r) for k in KINDS for r in ui_data.catalog_index(s, ui_data.ALL, k)["rows"]
            if r.entry.get("organisation") in SHOPS]


def added(before, after):
    old = {i.iid for i in before.items}
    return [i for i in after.items if i.iid not in old]


def take(s, kind, eid, how="catalog_add"):
    return s.dispatch(how, **ui_data.take_params(s, kind, eid))


def count_by_kind():
    got = [k for k, _r in goods(hero("count"))]
    return [got.count(k) for k in KINDS]


def round_trip():
    bad = []
    for kind, row in goods(hero("list")):
        s = hero("rt_" + row.id)
        before = s.character
        take(s, kind, row.id)
        new = added(before, s.character)
        if len(new) != 1 or not new[0].org or len(s.character.organisations) != 1:
            bad.append((row.id, "no brand"))
            continue
        s.dispatch("remove_item", iid=new[0].iid)
        s.dispatch("remove_org", oid=s.character.organisations[0].oid)
        for st in [x for x in s.character.statuses if x.sid not in {y.sid for y in before.statuses}]:
            if st.active:
                bad.append((row.id, "status on by itself"))
            s.dispatch("delete_status", sid=st.sid)
        left = [f.name for f in fields(before) if f.name not in JOURNAL
                and getattr(before, f.name) != getattr(s.character, f.name)]
        if left:
            bad.append((row.id, left))
    return bad


def brand_once_and_one_undo():
    s = hero("once")
    before = s.character
    take(s, "items", "gacha_visaria", "catalog_buy")
    first = ([o.source for o in s.character.organisations], s.character.coins)
    take(s, "items", "gacha_rations")
    count = len(s.character.organisations)
    s.undo()
    s.undo()
    back = (s.character.items == before.items, s.character.organisations, s.character.coins)
    return first, count, back


def money_short():
    s = hero("poor", coins=1)
    res = take(s, "items", "nikola_rations", "catalog_buy")
    one = (s.character.coins, "money_negative" in res.info.get("warnings", ()))
    res = take(s, "items", "kashit_tear", "catalog_buy")
    return one, "money_negative" in res.info.get("warnings", ())


def other_rules_only_words():
    s = hero("classic", rules="classic")
    before = s.character
    take(s, "items", "nikola_visaria")
    new = added(before, s.character)
    return s.character.organisations, new[0].org, new[0].brand != ""


def armor_table():
    got = {}
    for kind, row in goods(hero("armor")):
        if kind == "armor_shields":
            e = row.entry
            got[row.id] = (e["ac_bonus"], e["touch_bonus"], e["max_dex"], e["skill_penalty"], e["speed_penalty_ft"],
                           e["spell_penalty_mana"], e["spell_failure_pct"], e["hardness"], e["hp"], e["weight"])
    return got


def worn_armor():
    s = hero("worn")
    take(s, "armor_shields", "fist_breastplate")
    iid = s.character.items[-1].iid
    s.dispatch("equip_item", iid=iid)
    got = s.character.item(iid)
    return got.armor, got.skill_penalty, got.speed_penalty_ft, got.weight_l


def maleficus_base_replaces():
    s = hero("sr")
    take(s, "items", "maleficus_sign")
    off = (dfv.spell_resistance(s.character), og.active(s.character).source)     # package 86: in the bag it counts
    s.dispatch("equip_item", iid=s.character.items[-1].iid)
    return off, og.active(s.character).source, dfv.spell_resistance(s.character)


def maleficus_never_adds():
    got = []
    for own in (5, 12):
        s = hero("sr%d" % own)
        take(s, "items", "maleficus_sign")
        s.dispatch("equip_item", iid=s.character.items[-1].iid)
        worn = Status("Own", sid="own", effects=(Effect("spell_resistance", own),), active=True)
        s.character = replace(s.character, statuses=s.character.statuses + (worn,))
        got.append(dfv.spell_resistance(s.character))
    return got


def seal_initiative():
    from wp.model import items as itm
    s = hero("seal")
    take(s, "items", "maleficus_seal")
    return [(e.target, e.value) for e in itm.tab(s.character.items[-1])]


def filter_by_brand():
    s = hero("filter")
    rows = ui_data.catalog_index(s, ui_data.ALL, "items", fields={"organisation": "iron_fist"})["rows"]
    return sorted(r.id for r in rows)


def use_consumables():
    s = hero("use")
    take(s, "items", "gacha_visaria")
    iid = s.character.items[-1].iid
    s.dispatch("use_consumable", iid=iid)
    powder = (s.character.trauma, len(s.character.trigger_notes))        # OT +1, the 1d8+2 waits for the number
    take(s, "items", "nikola_perfume")
    iid = s.character.items[-1].iid
    s.dispatch("use_consumable", iid=iid)
    st = next(x for x in s.character.statuses if x.sid == "perfume")
    return powder, s.character.item(iid).usage.charges_current, st.active


S.case("b1", "B: eleven weapons, thirteen armors and shields, fifty-seven things", [11, 13, 57])(count_by_kind)
S.case("b2", "B check: every thing of a shop taken and removed = the sheet as before", [])(round_trip)
S.case("b3", "B: the brand comes with the thing once; one undo per take; 1000 - 5",
       ((["catalog:gacha"], 995), 1, (True, (), 1000)))(brand_once_and_one_undo)
S.case("b4", "B: a price is paid (1 - 0.4); short money warns", ((0.6, False), True))(money_short)
S.case("b5", "B: another rule set keeps only the words", ((), "", True))(other_rules_only_words)
S.case("b6", "appendix 4-6: the armor table by hand", ARMOR)(armor_table)
S.case("b7", "appendix 4: a worn breastplate carries its numbers", (6, -4, 5, 30))(worn_armor)
S.case("b8", "B0 (package 86: every owned thing counts): SR 8 from the bag and worn", ((8, "catalog:maleficus"), "catalog:maleficus", 8))(maleficus_base_replaces)
S.case("b12", "B0: SR 8 beside an own 5 is 8, beside an own 12 is 12", [8, 12])(maleficus_never_adds)
S.case("b9", "B: the Seal of Truth gives initiative +3", [("initiative", 3)])(seal_initiative)
S.case("b10", "B: the filter by brand",
       ["fist_corpses", "fist_first_aid", "fist_holy_water", "fist_plates"])(filter_by_brand)
S.case("b11", "B: a consumable: OT, the asked HP, charges and status", ((1, 1), 2, True))(use_consumables)

sys.exit(S.run())
