"""The sample files of a release (package 80, ARCH/compat.md), used by make_compat.py and by core/test_p80_compat.py:
a rich character (every record type at least once, running statuses, own attacks), the owner's Klementin, own catalogs,
the program settings with two designs and a radial menu, three item codes and the key numbers they give."""
import io
import json
import os
import shutil
from dataclasses import replace

from wp.app.session import Session
from wp.app import sharing
from wp.core.damage import Pool
from wp.core.effects import Effect, OneShot, Status
from wp.core.injuries import Injury
from wp.core.natural import NaturalAttack
from wp.core.pain import PainEntry, PainProfile
from wp.core.rerolls import Reroll
from wp.core.resource_types import OwnCounter, PoolAction, PoolGrant
from wp.core.rest import Charge
from wp.core.skills import Skill
from wp.core.statuses import NegativeTraits
from wp.core.triggers import Trigger, TriggerNote
from wp.core.weapons import Pick, Weapon
from wp.model import factory
from wp.model.character import (Ability, AttackRecord, Feat, Item, Language, Maneuver, ResourcePool, Seed, Spell,
                                SpellUpgrade, Usage, WeaponEntry)
from wp.model.class_types import ClassActive, ClassInfo, ClassNumber, Metamagic, QualificationAbility, SpellDamage, SpellStatus
from wp.model.experience import LevelRecord, XpEntry
from wp.model.maneuver_records import GroupStance
from wp.model.notebook import Court, Drive, Lens, Quest, Quirk, Story
from wp.model.rule_set import Mechanics
from wp.model.source_row import SourceRow
from wp.model.summon_types import Creature, CreatureAttack, CreatureLine, CreatureSkill
from wp.model.template import Template
from wp.model.training_taken import TrainingTaken

HERE = os.path.dirname(os.path.abspath(__file__))
KLEMENTIN = os.path.join(HERE, "..", "tests", "characters", "clementine.json")


def rich():
    """A character that holds every record type at least once."""
    trig = Trigger("t1", "round_start", "a note", "remind")
    reroll = Reroll("rr1", "Luck", 1, 1, "long_rest")
    act = PoolAction("a1", "Turn", "Back", "convert", 1, "", "mana", 1, False, 0)
    grant = PoolGrant("g1", "Grace", 3, 3, "long_rest", "", 0, "", False, (act,))
    claw = NaturalAttack("n1", "Claw", "1d4", "slashing")
    eff = Effect("ac", 1, "deflection")
    hurt = SpellDamage("1", 6, "0", "fire")
    usage = Usage(3, 3, "long_rest", 0, 0)
    feat = Feat("f1", "Toughness", cost=10, effects=(eff,), triggers=(trig,), rerolls=(reroll,), pools=(grant,),
                natural_attacks=(claw,), usage=usage, numbers=(ClassNumber("cn1", "Number", "level", ""),),
                actives=(ClassActive("act1", "Rage", "text", ""),), metamagic=Metamagic("Empower", 2, 0, "damage", 150, False))
    sword = Item("sword", "Sword", kind="weapon", equipped=True, in_hands=True, hands=1, hand="right", carried=True,
                 groups=("basic_simple",), damage_small="1d6", damage_medium="1d8", crit_range=19, crit_mult=2,
                 dmg_type="S", weight_l=1.0, on_use=(OneShot("hp", 1),), effects_on=(eff,), usage=usage,
                 qualification_abilities=(QualificationAbility("qa1", "text", (eff,), 1),), damage_parts=(hurt,),
                 triggers=(trig,), rerolls=(reroll,), pools=(grant,), natural_attacks=(claw,))
    armor = Item("armor", "Chain shirt", kind="armor", equipped=True, carried=True, armor=4, max_dex=4, weight_l=5.0)
    haste = Status("Haste", sid="haste", effects=(eff,), one_shot=(OneShot("hp", 1),), charges=Pool(1, 2),
                   duration="rounds", remaining=3, triggers=(trig,), rerolls=(reroll,), pools=(grant,),
                   natural_attacks=(claw,), active=True)
    creature = Creature("cr1", "Wolf", hp_max="13", hp_current=13, ac="14",
                        attacks=(CreatureAttack("Bite", "", "melee", "2", "1d6+1", False),),
                        skills=(CreatureSkill("Perception", "5"),), defences=(CreatureLine("DR", "0"),),
                        offences=(CreatureLine("Trip", "3"),), inventory=(Item("collar", "Collar"),), feats=(feat,),
                        statuses=(haste,), active=True)
    ch = factory.new_character()
    return replace(
        ch, name="rich", level=5, bab=3, hp_rolls=(8, 6, 5, 4, 3), hit_die=8, hp_current=20, caster="mage",
        abilities={"str": Ability(14), "dex": Ability(14), "con": Ability(12), "int": Ability(16), "wis": Ability(10),
                   "cha": Ability(10)},
        mana=Pool(12, 14), mana_enabled=True, slots={1: Pool(2, 3)}, resources={"ki": Pool(1, 2)},
        charges=(Charge("Wand", "item", Pool(2, 3), True),),
        drives=(Drive("d1", "Drive", 1, "text", {}, "honour", "", "", "", False),),
        quests=(Quest("q1", "Quest", "text", "somebody", False),), stories=(Story("st1", "Story", "text"),),
        courts=(Court("c1", "Court", 1, 1, ""),),
        quirks=(Quirk("k1", "Quirk", "seed", "", "", "", "text", (eff,), False, (trig,), (reroll,)),),
        lenses=(Lens("l1", "Lens", 1, 3, "text"),),
        templates=(Template("tp1", "Big", (eff,), (8,), (), (), (), "text"),),
        pain=(PainEntry(1, "fall", False),), pain_profile=PainProfile(6, False, False, 5, 1),
        statuses=(haste,),
        injuries=(Injury("Arm", "light", 1, False, Pool(1, 1), "j1", (eff,), (trig,), (reroll,)),), injury_counter=1,
        traits=NegativeTraits(True, 1, False),
        items=ch.items + (sword, armor),
        weapons=(WeaponEntry(Weapon("own_style", 1, 1, 0, False), "Own style", picks=(Pick(1, "hit", 0),), style=True,
                             maneuvers=(Maneuver("wm1", "Sweep", required_tags=("basic_simple",)),),
                             stances=(GroupStance("gs1", "Guard", "text", (eff,)),), pools=(grant,)),),
        skills=ch.skills + (Skill("Lore", "int", "advanced", 2, False),),
        feats=(feat,),
        attacks=(AttackRecord("a1", "sword", "basic_simple", "one", "str", True, False, "", "", usage, None, 0, 0,
                              "melee"),),
        maneuvers=(Maneuver("m1", "Trip", to_hit=1, effects=(eff,), usage=usage, counts_attack=True),),
        pools=(ResourcePool("own", "Own", 3, 2, "long_rest", actions=(act,)),),
        counters=(OwnCounter("o1", "Arrows", 5, 20),),
        languages=(Language("lang1", "Common", True),), seeds=(Seed("s1", "Seed", False),),
        spells=(Spell("sp1", "Ray", 1, upgrades=(SpellUpgrade("up", 1, 0),), damage=(hurt,),
                      status_block=(SpellStatus("Glow", "text", "buff", "1", "", "", False),), use_cost="charges",
                      usage=usage, pools=(grant,)),),
        professionalism=1, training=2, base_slots=3, base_speed=20, food_count=2, coins=12.5,
        class_info=ClassInfo("wizard", "Wizard", 6, "half", {"fort": "poor", "ref": "poor", "will": "good"}),
        xp_log=(XpEntry("x1", 100, "quest", "", None, "award"),), xp_counter=1,
        level_history=(LevelRecord("lv1", 1, 0, 8, "", ""),),
        source_rows=(SourceRow("sr1", "ac", "Blessing", 1, True),),
        trigger_notes=(TriggerNote("tn1", "status:haste", "t1", "round_start", "a note", "remind", "", 0, {}, False),),
        trigger_counter=1,
        trainings=(TrainingTaken("tr1", "Run", 1, (eff,), "core"),),
        mechanics=Mechanics("", "", (eff,), False),
        creatures=(creature,), creature_counter=1)


def numbers(session):
    """The key numbers of the open character: HP, resources, AC by cells, attacks, load."""
    from wp.app import attack_rows
    from wp.model import load_view
    res = session.view("resources")
    out = {k: [res[k]["current"], res[k]["max"]] for k in ("hp", "mana", "spirit", "balance", "bp")}
    out["ac"] = {str(c): dict({v["id"]: v["ac"] for v in data["variants"]}, full=data["full"], parry=data["parry"])
                 for c, data in session.view("defense")["cells"].items()}
    out["attacks"] = [[r["id"], r["to_hit"], r["damage"], r["dice"], r["crit_range"], r["crit_mult"]]
                      for r in attack_rows.rows(session) if r["kind"] != "maneuver"]
    ch = session.character
    with __import__("wp.rules_data.rules", fromlist=["using"]).using(ch):
        load = load_view.weight_view(ch)
    out["load"] = [load.carried_l, load.load]
    return out


def _ok(result):
    if not result.ok:
        raise SystemExit("sample: %s %s" % (result.reason, result.params))
    return result


def settings(session):
    """Two designs of the player, a radial menu of his own, a few changed settings."""
    for name in ("Fight", "Talk"):
        _ok(session.settings("design_copy", did=session.app.designs[0]["id"] if session.app.designs else "", name=name))
    mid = _ok(session.settings("menu_add", name="Mine", source="list")).info["id"]
    _ok(session.settings("menu_items", mid=mid, items=({"kind": "status", "id": "haste", "name": "Haste"},)))
    _ok(session.settings("key_set", action="toggle_mode", key="Ctrl+Shift+F9"))
    _ok(session.settings("settings_set", key="font_size", value=14))


def catalogs(session):
    _ok(session.catalog_command("items", "catalog_add_entry", fields={"name": "Own rope", "kind": "misc",
                                                                      "weight_l": 2}))
    _ok(session.catalog_command("statuses", "catalog_add_entry", fields={"name": "Own blessing", "effects": [
        {"target": "ac", "value": 1, "btype": "luck"}]}))
    _ok(session.catalog_command("weapon_groups", "catalog_add_entry", fields={"name": "Own blades"}))


def codes(session):
    out = [sharing.item_code(session, "sword"), sharing.item_code(session, "armor"),
           sharing.entry_code(session, "statuses", session.catalog("statuses").user.entries[0]["id"])]
    return [c["code"] if isinstance(c, dict) else c for c in out]


def make(folder):
    """The whole folder, anew."""
    import wp.storage.character_io as cio
    shutil.rmtree(folder, ignore_errors=True)
    chars, user = os.path.join(folder, "characters"), os.path.join(folder, "settings")
    os.makedirs(chars)
    os.makedirs(user)
    cio.save(rich(), os.path.join(chars, "rich.json"))
    cio.save(cio.load(KLEMENTIN), os.path.join(chars, "klementin.json"))
    session = Session(chars, user, clock=lambda: 1766000000.0)
    session.open("rich")
    catalogs(session)
    for command in ("start_combat", "use_attack", "tick"):
        _ok(session.dispatch(command, **({"rid": "a1"} if command == "use_attack" else {})))
    session.save()
    settings(session)
    expected = {"codes": [], "characters": {}}
    for name in ("rich", "klementin"):
        session.open(name)
        expected["characters"][name] = numbers(session)
    session.open("rich")
    text = codes(session)
    with io.open(os.path.join(folder, "codes.txt"), "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(text) + "\n")
    from wp.catalog import store as cs
    expected["codes"] = [[kind, entry["name"]] for kind, entry in (cs.import_code(c) for c in text)]
    session.close(save=False)
    with io.open(os.path.join(folder, "expected.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(expected, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    _clean(folder)


def _clean(folder):
    """No backups, temporary or journal files in the sample: only what a player's friend would get."""
    for root, dirs, files in os.walk(folder):
        for d in list(dirs):
            if d in ("backups", "trash"):
                shutil.rmtree(os.path.join(root, d))
                dirs.remove(d)
        for name in files:
            if name.endswith((".bak", ".tmp", ".lock")):
                os.remove(os.path.join(root, name))
