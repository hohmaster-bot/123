"""Package 47 P3: the owner's character Klementin ("Klem" Kroncel'): Volshebnik level 1, school Prevrashchenie, race
Ragmal (Ranniag), the rule set Ranniag; the save file Wp_claude/tests/characters/clementine.json made by
characters/make_clementine.py through the normal commands only (clementine_source.md = the owner data word for word).
EXPECTED numbers = the owner's table and the owner's Google sheet (read by the chat assistant), checked by hand:
- training: 100 + 300 + 0 + 40 + 60 + 80 + 100 + 56 + 169 + 50 + 45 = 1000 spent, 0 left; the app prices by hand:
  advanced 40 + 20 * others (skills.md): 40, 60, 80, 100; spells (training.md) circle 0: 20 / 2 (book) - 2 (familiar,
  2 x level) = 8 x 7 = 56; circle 1: (20 + 10) / 2 - 2 = 13 x 13 = 169; combat basics scale 1 = 50 (weapons.md);
  advanced rank 1 = 15 x 3 = 45; professionalism 300; Gramotnost' 100 (the owner's line).
- the sheet: HP 4/4 (d4, Con 11 -> +0), Spirit 5/5 (5 + 5 x Cha mod 0), Mana 8/8 (Ragmal 6 + class 2), BP 1/1
  (ceil(4 / 4)), Balance 4/4 (armor 0 + BP 1 + Ragmal 3), regen +1 (level 1 + Con mod 0), HP per 1 BP +6 ((2 + level)
  doubled by Ragmal); Fort +2 (0 + Con 0 + racial 2), Ref 0, Will +2 (2 + Wis 0); BAB 0, CMB 0, CMD 10; AC / touch /
  flat-footed 10; Speed 20 (Ragmal); Initiative 0; skills: Carpentry III +6 (rank 1 + Int 2 + advanced 3),
  Concentration +3 (0 + Con 0 + 3), Spellcraft +6, Arcana +6; Cooking III +9 (specialized rank 1 + Int 2 + 3 + the
  familiar competence +3 circumstance on the chosen skill: package 48, Q354 was a bug).
Run: python Wp_claude/tests/model/test_pkg47b.py"""
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402
import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import ac as acm  # noqa: E402
from wp.core import rest as crest  # noqa: E402
from wp.model import body_view as bv  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.model import stats_view as sv  # noqa: E402
from wp.model import switches  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg47b")
CH, STEPS = mk.build()
MECH = {e["id"]: e for e in cs.load_shipped("mechanics").entries}
TMP = tempfile.mkdtemp(prefix="wp_p47b_")


def pool(p):
    return p.current, p.max


# the owner's table, row by row (group, purchase, cost)
TABLE = [("\u041e\u0441\u043e\u0431\u043e\u0435", "\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c", 100), ("\u041a\u043b\u0430\u0441\u0441", "\u041f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u0438\u0437\u043c 1", 300),
         ("\u041f\u0440\u043e\u0434", "\u041e\u0431\u0440\u0430\u0431\u043e\u0442\u043a\u0430 \u0434\u0435\u0440\u0435\u0432\u0430", 40), ("\u041f\u0440\u043e\u0434", "\u041a\u043e\u043d\u0446\u0435\u043d\u0442\u0440\u0430\u0446\u0438\u044f", 60), ("\u041f\u0440\u043e\u0434", "\u041c\u0430\u0433\u0438\u044f", 80),
         ("\u041f\u0440\u043e\u0434", "\u0418\u0441\u043a\u0443\u0441\u0441\u0442\u0432\u043e \u043c\u0430\u0433\u0438\u0438", 100), ("\u0421\u043f\u0435\u0446", "\u041a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f", 0), ("\u041c\u0430\u0433\u0438\u044f", "\u041a\u0440\u0443\u0433 0 x7", 56),
         ("\u041c\u0430\u0433\u0438\u044f", "\u041a\u0440\u0443\u0433 1 x13", 169), ("\u041e\u0440\u0443\u0436\u0438\u0435", "\u0412\u043b\u0430\u0434\u0435\u043d\u0438\u0435 \u0440\u0443\u043a\u0430\u043c\u0438 (\u0421\u0442\u0438\u043b\u044c ML)", 50),
         ("\u041d\u0430\u0432\u044b\u043a\u0438", "\u0420\u0430\u043d\u0433\u0438 I (\u043f\u0440\u043e\u0434) x3", 45)]

S.case("training", "every purchase at the owner's price; 1000 spent, 0 left",
       (sorted(TABLE), 1000, 0))(lambda: (sorted(STEPS), sum(c for _g, _w, c in STEPS), CH.training))


def _file():
    loaded = cio.load(mk.PATH)
    return loaded == CH, loaded.name == mk.NAME


# the save file is the output of the builder (nothing written by hand)
S.case("file", "clementine.json = the character the commands build", (True, True))(_file)


def _spells():
    by = {}
    for s in CH.spells:
        by.setdefault(s.circle, []).append(s.name)
    prof = [s for s in CH.spells if s.name == mk.PROF_SPELL]
    return (len(by[0]), len(by[1]) - len(prof), len(prof), sorted(by[0]) == sorted(mk.CIRCLE0),
            sorted(n for n in by[1] if n != mk.PROF_SPELL) == sorted(mk.CIRCLE1), prof[0].source, len(CH.spells))


# owner: circle 0 x7, circle 1 x13 and the professionalism spell Expeditious Retreat (circle 1, free): 7 + 13 + 1;
# package 51 (owner Q377): its source is "professionalism" (was "class")
S.case("spells", "spell list 7 + 13 + 1 = 21, the owner's names; the professionalism spell free (source "
       "professionalism, Q377)", (7, 13, 1, True, True, "professionalism", 21))(_spells)


def _resources():
    heal = switches.percent(crest.free_heal_amount(CH.level), switches.value(CH, "natural_regen_percent"))
    return (pool(dv.hp_pool(CH)), pool(dv.spirit_pool(CH)), pool(dv.mana_pool(CH)), pool(dv.bp_pool(CH)),
            pool(dv.balance_pool(CH)), dv.balance_regen(CH), heal)


S.case("resources", "sheet: HP 4/4, Spirit 5/5, Mana 8/8, BP 1/1, Balance 4/4, restore +1, HP per 1 BP +6",
       ((4, 4), (5, 5), (8, 8), (1, 1), (4, 4), 1, 6))(_resources)


def _combat():
    return (tuple(sv.save(CH, k).total for k in ("fort", "ref", "will")), klass.bab(CH), sv.cmb(CH).total,
            sv.cmd(CH).total, (dv.ac(CH), dv.ac(CH, acm.TOUCH), dv.ac(CH, acm.FLAT_FOOTED)), bv.speed(CH),
            sv.initiative(CH).total)


S.case("combat", "sheet: Fort +2 Ref 0 Will +2; BAB 0, CMB 0, CMD 10; AC 10 / touch 10 / flat 10; Speed 20; Init 0",
       ((2, 0, 2), 0, 0, 10, (10, 10, 10), 20, 0))(_combat)

S.case("stats", "owner: Str 11, Dex 10, Con 11, Int 14, Wis 10, Cha 11 after the race changes",
       {"str": 11, "dex": 10, "con": 11, "int": 14, "wis": 10, "cha": 11})(
    lambda: {a: dv.ability_current(CH, a) for a in ("str", "dex", "con", "int", "wis", "cha")})


def _skills():
    out = {}
    for s in CH.skills:            # package 49 (Q365): the tier the skill counts as (the familiar skill: specialized)
        out[s.name] = (dv.skill(CH, s.name).tier, dv.skill_bonus(CH, s.name))
    return (out["craft_3:" + mk.WOOD], out["concentration"], out["magic_art"], out["know_magic"],
            out["craft_3:" + mk.COOK])


# sheet: Carpentry III +6, Concentration +3, Spellcraft +6, Arcana +6; Cooking III +9 (owner: the familiar +3 is
# an effect on the chosen skill, package 48)
S.case("skills", "Carpentry +6, Concentration +3, Spellcraft +6, Arcana +6 (advanced); Cooking specialized +9 "
       "(1 + Int 2 + 3 + familiar 3)", (("advanced", 6), ("advanced", 3), ("advanced", 6), ("advanced", 6),
                                        ("specialized", 9)))(
    _skills)


def _other():
    return ([(lg.name, lg.native) for lg in CH.languages], [it.name for it in CH.items],
            [(e.weapon.name, e.weapon.basics) for e in CH.weapons])


# sheet: languages Mordon (native), Lutz; weapons: a stick and fists (unarmed combat with the bought basics);
# other: mage's book, magic components
S.case("other", "languages Mordon (native), Lutz; items fists + stick + book + components; unarmed basics",
       ([("\u041c\u043e\u0440\u0434\u043e\u043d", True), ("\u041b\u044e\u0442\u0446", False)], ["\u0420\u0443\u043a\u043e\u043f\u0430\u0448\u043d\u044b\u0439 \u0431\u043e\u0439", "\u041f\u0430\u043b\u043a\u0430", "\u041a\u043d\u0438\u0433\u0430 \u043c\u0430\u0433\u0430", "\u041c\u0430\u0433\u0438\u0447\u0435\u0441\u043a\u0438\u0435 \u043a\u043e\u043c\u043f\u043e\u043d\u0435\u043d\u0442\u044b"],
        [("contact", False), ("unarmed_combat", True)]))(_other)


def _build():
    fids = {f.fid for f in CH.feats}
    race = [f.fid for f in CH.feats if f.source == "race:ragmal"]
    return (CH.mechanics.mid, CH.class_id, CH.race_name, len(race),
            all(x in fids for x in ("volsh_familiar", "volsh_school_transmutation", "volsh_bond_staff")),
            CH.professionalism, sn.base_slots(CH))


# owner: Volshebnik, school Prevrashchenie, race Ragmal (11 race abilities of the pack), Ranniag (base 5 + 3 = 8),
# professionalism 1 (the tower: +0 at professionalism 1)
S.case("build", "Ranniag, Volshebnik, race Ragmal (11 abilities), familiar + school + staff + professionalism; base 8",
       ("ranniag", "volshebnik", "\u0420\u0430\u0433\u043c\u0430\u043b", 11, True, 1, 8))(_build)

S.case("save-load", "save / load round trip", True)(lambda: cio.loads(cio.dumps(CH)) == CH)


def _switch():
    classic = dispatch(CH, "catalog_add", kind="mechanics", entry=MECH["classic"]).state
    back = dispatch(classic, "catalog_add", kind="mechanics", entry=MECH["ranniag"]).state
    same = replace(back, log=CH.log, log_seq=CH.log_seq) == CH       # only the two journal lines differ
    return sn.base_slots(classic), dv.balance_pool(classic).max, same, sn.base_slots(back)


# owner: switching "Ranniag -> Klassik -> Ranniag keeps everything" (nothing converted; Classic base 5)
S.case("switch", "Ranniag -> Classic (base 5, balance 4) -> Ranniag: the same character (base 8)",
       (5, 4, True, 8))(_switch)


def _app():
    folder = os.path.join(TMP, "characters")
    os.makedirs(folder)
    shutil.copy(mk.PATH, os.path.join(folder, "clementine.json"))
    s = Session(folder, os.path.join(TMP, "settings"))
    ch = s.open("clementine")
    v = s.view("resources")
    return ch == CH, (v["hp"]["current"], v["hp"]["max"]), v["mechanics"]["id"], v["mechanics"]["energy"]


S.case("app", "the app opens clementine.json: HP 4/4, Ranniag with the energy", (True, (4, 4), "ranniag", True))(_app)

if __name__ == "__main__":
    sys.exit(S.run())
