"""Package 57 Part 4: the spells of the classes and the psionic powers in the catalog.
By hand from the sources (Pathfinder 1e class lists, the SRD 3.5 psionic powers):
- the paladin and the ranger lists have circles 1-4 only (no 0, no 5+); the druid has 0 and 9;
- a spell of the druid list keeps its own druid level in the card (Barkskin: druid 2, ranger 2 ... circle 2);
- the psionic file: 287 powers, the six disciplines; Mind Thrust: telepathy, Psion/wilder 1, 1 power point, circle 1,
  mana cost empty (= the circle table: 1 mana); Energy Push: "Psychokinetic" in the SRD = psychokinesis;
  Vampiric Blade (psychic warrior 3 only): circle 3;
- a power taken into a character: circle 1, school Telepathy [Mind-Affecting].
Run: python Wp_claude/tests/model/test_pkg57c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402
import class_kit as ck  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "Wp_claude", "tools"))
import spell_coverage as cov  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402

S = Suite("test_pkg57c")
ALL = cs.load_shipped("spells")
SPELLS = list(ALL.entries)
PSI = [e for e in SPELLS if e["id"].startswith("psi_")]
BY = {e["id"]: e for e in SPELLS}


def _classes():
    t = cov.table([e for e in SPELLS if not e["id"].startswith("psi_")])
    pal, ran, dru = t["paladin"], t["ranger"], t["druid"]
    return ([i for i, n in enumerate(pal) if n], [i for i, n in enumerate(ran) if n], dru[0] > 0, dru[9] > 0)


S.case("class-circles", "paladin and ranger: circles 1-4; druid has circle 0 and circle 9",
       ([1, 2, 3, 4], [1, 2, 3, 4], True, True))(_classes)


def _barkskin():
    e = next(x for x in SPELLS if x["name"] == "Barkskin")
    lv = cov.levels(e["levels"])
    return e["circle"], lv.get("druid"), lv.get("ranger"), "druid" in e["classes"]


S.case("barkskin", "Barkskin: circle 2, druid 2, ranger 2 kept in the card", (2, 2, 2, True))(_barkskin)


def _psionic():
    disc = sorted({e["discipline"] for e in PSI})
    mt = BY["psi_mind_thrust"]
    return (len(PSI), disc, (mt["discipline"], mt["levels"], mt["power_points"], mt["circle"], mt["mana_cost"]),
            BY["psi_energy_push"]["discipline"], BY["psi_vampiric_blade"]["circle"],
            dict(ALL.entry_sources).get("psi_mind_thrust"))


S.case("psionic", "287 powers, six disciplines; Mind Thrust telepathy 1 pp circle 1, mana from the table; "
       "Energy Push psychokinesis; Vampiric Blade circle 3; source label psionics",
       (287, ["clairsentience", "metacreativity", "psychokinesis", "psychometabolism", "psychoportation", "telepathy"],
        ("telepathy", "Psion/wilder 1", "1", 1, None), "psychokinesis", 3, "psionics"))(_psionic)


def _take():
    ch = dispatch(ck.hero(), "catalog_add", kind="spells", entry=BY["psi_mind_thrust"]).state
    sp = ch.spells[-1]
    return sp.name, sp.circle, sp.school


S.case("take", "a psionic power taken into a character: circle 1, the discipline as the school",
       ("Mind Thrust", 1, "Telepathy [Mind-Affecting]"))(_take)


if __name__ == "__main__":
    sys.exit(S.run())
