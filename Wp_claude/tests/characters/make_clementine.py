"""Package 47 P3: the owner's character Klementin ("Klem" Kroncel'), built ONLY through the normal commands (catalog
takes, ready packs, purchases, spells) from the owner data in clementine_source.md, then saved to clementine.json.
build() -> (character, steps): steps = [(group, purchase, training paid)] in the order of the owner's table; the
tests (model/test_pkg47b.py) compare them with the owner's prices. Readings (OPEN_QUESTIONS Q354-Q357):
- the base stats before the race: Con 9, Cha 13 (the Ragmal race gives Con +2, Cha -2; the owner gives the stats after
  the race); the level 1 hit die roll 4 (d4 max); the class table numbers typed by hand from the sheet: BAB 0, base
  saves Fort 0 / Ref 0 / Will 2, class mana 2 (sheet mana 8 - Ragmal mana 6), a mana caster; package 51 (owner Q380):
  these are numbers of the CLASS record (set_class_numbers), the sheet keeps none;
- the advanced skills bought in the owner's order (40, 60, 80, 100: no other advanced skill yet), THEN the familiar
  skill Kulinarija (package 49, owner Q365: the familiar skill counts as specialized and advanced on read; the stored
  tier stays normal; the owner's row "Spec Kulinarija 0"); ranks I of the three advanced skills the sheet shows at +6;
- package 48 (Q354 was a bug): the familiar skill is chosen (set_ability_choice: Kompetenciya famil'yara -> Kulinarija),
  so its +3 circumstance counts in the skill (+6 -> +9, the owner's sheet);
- Gramotnost' (package 55, owner): the special catalog FEAT "Gramotnost'" (feats/core.json, price 100) bought once
  with catalog_buy kind feats (until package 54 a catalog training made of the owner's line; the same 100 paid);
- package 49 (owner: professionalism BY NUMBER): the professionalism purchase takes the pack "Professionalizm
  Volshebnik 1" (Nauchnoe koldovstvo, Kontrol' polya, the spell of the max circle; no tower before the 2nd); its
  spell Expeditious Retreat is learned free (package 51, owner Q377: source professionalism, "Ono nichego ne stoilo");
- package 65 (owner 2026-12-15, DESIGN_SYSTEM L4): the bond item is the STAFF (volsh_bond_staff), the bond creature the
  familiar; no book bond (the spellbook is the standard one every Volshebnik has: volsh_spellcasting);
- package 70 (owner): the stick is a WEAPON (a magic artifact), slot hands, held in one hand, hardness and item HP of the
  catalog club (no damage dice, weight or weapon group given: left empty, Q494); the mage's book and the magic components
  are ordinary things of the bag (no slot).
Run: python Wp_claude/tests/characters/make_clementine.py  (writes clementine.json next to this file)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))

from wp.catalog import packs  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

PATH = os.path.join(HERE, "clementine.json")
NAME = "\u041a\u043b\u0435\u043c\u0435\u043d\u0442\u0438\u043d \u00ab\u041a\u043b\u0435\u043c\u00bb \u041a\u0440\u043e\u043d\u0446\u0435\u043b\u044c"
STATS = {"str": 11, "dex": 10, "con": 9, "int": 14, "wis": 10, "cha": 13}   # before the race (Con +2, Cha -2)
CIRCLE0 = ("Daze", "Message", "Spark", "Detect magic", "Detect poison", "Arcane Mark", "Prestidigitation")
CIRCLE1 = ("Sleep", "Color Spray", "Grease", "Obscuring Mist", "Enlarge Person", "Magic Weapon", "Mage Armor",
           "Magic Shield", "Protection from Evil", "Vanish", "Liberating Command", "Burning Hands", "True Strike")
PROF_SPELL = "Expeditious Retreat"
WOOD = "\u043e\u0431\u0440\u0430\u0431\u043e\u0442\u043a\u0430 \u0434\u0435\u0440\u0435\u0432\u0430"
COOK = "\u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f"
LITERACY = "gramotnost"             # package 55: the catalog feat Gramotnost' (feats/core.json, cost 100)
LANGUAGES = (("\u041c\u043e\u0440\u0434\u043e\u043d", True), ("\u041b\u044e\u0442\u0446", False))
STICK = ("kind", "hands", "durability", "hp", "damage_small", "damage_medium", "crit_range", "crit_mult", "dmg_type",
         "weight_l")
ITEMS = ("\u041f\u0430\u043b\u043a\u0430", "\u041a\u043d\u0438\u0433\u0430 \u043c\u0430\u0433\u0430", "\u041c\u0430\u0433\u0438\u0447\u0435\u0441\u043a\u0438\u0435 \u043a\u043e\u043c\u043f\u043e\u043d\u0435\u043d\u0442\u044b")
PROF = "professionalism"            # package 51 (Q377): the free spell of a professionalism purchase
RACE = "race"


def _skills():
    return {e["id"]: e for e in cs.load_shipped("skills").entries}


def _feats():
    return {e["id"]: e for e in cs.load_shipped("feats").entries}


def _mechanics():
    return {e["id"]: e for e in cs.load_shipped("mechanics").entries}


class Builder:
    def __init__(self):
        self.ch = factory.new_character()
        self.steps = []

    def run(self, cmd, **kw):
        r = dispatch(self.ch, cmd, **kw)
        self.ch = r.state
        return r

    def paid(self, group, what, cmd, **kw):
        before = self.ch.training
        self.run(cmd, **kw)
        self.steps.append((group, what, before - self.ch.training))

    def skill(self, sid, sub=""):
        self.run("catalog_add", kind="skills", entry=_skills()[sid], sub=sub)
        return self.ch.skills[-1].name

    def pack(self, pid):
        return self.run("pack_add", **packs.shipped_params(pid))


def build():
    b = Builder()
    b.run("set_character_name", name=NAME)
    b.run("catalog_add", kind="mechanics", entry=_mechanics()["ranniag"])
    for a, v in STATS.items():
        b.run("edit_ability", name=a, base=v)
    b.run("set_hp_roll", level=1, value=4)
    b.pack("ragmal")
    for title, native in LANGUAGES:
        b.run("buy_language", title=title, native=native, source=RACE)
    b.pack("volshebnik_1")
    b.pack("volsh_school_transmutation")
    b.pack("volsh_familiar")
    b.pack("volsh_bond_staff")
    b.run("set_class_numbers", bab=0, fort=0, ref=0, will=2, caster="mana", mana=2)   # package 51 (Q380): the class
    b.paid("\u041e\u0441\u043e\u0431\u043e\u0435", "\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c", "catalog_buy", kind="feats", entry=_feats()[LITERACY])
    b.paid("\u041a\u043b\u0430\u0441\u0441", "\u041f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u0438\u0437\u043c 1", "buy_professionalism")   # pack 1 (pkg 49)
    b.run("learn_spell", name=PROF_SPELL, circle=1, source=PROF)
    wood = b.skill("craft_3", WOOD)
    conc = b.skill("concentration")
    magic = b.skill("know_magic")
    art = b.skill("magic_art")
    for name, what in ((wood, "\u041e\u0431\u0440\u0430\u0431\u043e\u0442\u043a\u0430 \u0434\u0435\u0440\u0435\u0432\u0430"), (conc, "\u041a\u043e\u043d\u0446\u0435\u043d\u0442\u0440\u0430\u0446\u0438\u044f"), (magic, "\u041c\u0430\u0433\u0438\u044f"),
                       (art, "\u0418\u0441\u043a\u0443\u0441\u0441\u0442\u0432\u043e \u043c\u0430\u0433\u0438\u0438")):
        b.paid("\u041f\u0440\u043e\u0434", what, "promote_skill", name=name, to_tier="advanced")
    cook = b.skill("craft_3", COOK)
    b.run("set_ability_choice", fid="volsh_familiar_2", value=cook)   # the familiar competence skill (package 48)
    b.steps.append(("\u0421\u043f\u0435\u0446", "\u041a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f", 0))   # Q365: counts as specialized
    before = b.ch.training
    for s in CIRCLE0:
        b.run("learn_spell", name=s, circle=0)
    b.steps.append(("\u041c\u0430\u0433\u0438\u044f", "\u041a\u0440\u0443\u0433 0 x7", before - b.ch.training))
    before = b.ch.training
    for s in CIRCLE1:
        b.run("learn_spell", name=s, circle=1)
    b.steps.append(("\u041c\u0430\u0433\u0438\u044f", "\u041a\u0440\u0443\u0433 1 x13", before - b.ch.training))
    b.paid("\u041e\u0440\u0443\u0436\u0438\u0435", "\u0412\u043b\u0430\u0434\u0435\u043d\u0438\u0435 \u0440\u0443\u043a\u0430\u043c\u0438 (\u0421\u0442\u0438\u043b\u044c ML)", "buy_combat_basics", wid="unarmed_combat")
    before = b.ch.training
    for name in (wood, magic, art):
        b.run("buy_skill_rank", name=name)
    b.steps.append(("\u041d\u0430\u0432\u044b\u043a\u0438", "\u0420\u0430\u043d\u0433\u0438 I (\u043f\u0440\u043e\u0434) x3", before - b.ch.training))
    club = next(e for e in cs.load_shipped("weapons").entries if e["id"] == "club")
    for title in ITEMS:
        stick = {k: club[k] for k in STICK}        # package 72 (Q494): the damage, the group and the weight of the club
        stick.update(slot="hands", groups=tuple(club["groups"]))
        b.run("add_entry", collection="items", record=Item(iid="", name=title, **(stick if title == ITEMS[0] else {})))
    b.run("equip_hands", iid=next(i.iid for i in b.ch.items if i.name == ITEMS[0]))
    b.run("edit_sheet", hp_current=dv.hp_max(b.ch))   # the player fixes the current HP to the new max by hand
    b.run("long_rest")                  # a new character starts with every resource at its max
    return b.ch, b.steps


def main():
    ch, steps = build()
    cio.save(ch, PATH)
    for g, w, c in steps:
        print("%-8s %-30s %d" % (g, w, c))
    print("left", ch.training, "->", PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
