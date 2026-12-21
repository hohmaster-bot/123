"""Package 74 D: the basic conditions of PF1e (Q497; RULES/buffs.md "Basic conditions") and the effect that SETS a stat.
Numbers by hand from the PF1e condition texts. Run: python Wp_claude/tests/model/test_pkg74d.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import ability_sources as ab  # noqa: E402
from wp.model import ac_zones_view as azv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import effect_form as ef  # noqa: E402
from wp.model import situational as sit  # noqa: E402
from wp.model import spell_view as sv  # noqa: E402
from wp.model import stats_view as stats  # noqa: E402
from wp.model import status_kinds as sk  # noqa: E402
from wp.model.character import Ability, Character, Feat  # noqa: E402

S = Suite("test_pkg74d")
SHIPPED = {e["id"]: e for e in cs.load_shipped("statuses").entries}
NEW = ("confused", "cowering", "deafened", "disabled", "energy_drained", "exhausted", "fascinated", "flat_footed", "grappled",
       "helpless", "incorporeal", "panicked", "paralyzed", "petrified", "pinned", "prone", "staggered", "unconscious")


def hero(*effects, **kw):
    """Str 14 (+2), Dex 16 (+3) of which +2 comes from a feat."""
    base = {a: Ability(10) for a in ("con", "int", "wis", "cha")}
    base.update(str=Ability(14), dex=Ability(14))
    return Character(abilities=base, hp_current=8, feats=(Feat("quick", "quick", effects=(Effect("stat:dex", 2),) + effects),), **kw)


def under(cid, ch=None):
    """The character with this condition switched on (rounds typed where it needs them)."""
    e = SHIPPED[cid]
    return dispatch(ch or hero(), "apply_status", entry=e, ticks=3 if e["duration"] == "ticks" else None).state


def nums(ch):
    """(Str, Dex, AC front, AC back, CMB, CMD, initiative, will, HP max)."""
    m = azv.modes(ch)
    return (dv.ability_current(ch, "str"), dv.ability_current(ch, "dex"), m["front"], m["flat_footed"], stats.cmb(ch).total,
            stats.cmd(ch).total, stats.initiative(ch).total, stats.save(ch, "will").total, dv.hp_max(ch))


BARE = nums(hero())
S.case("there", "Q497: all eighteen, in the tab of the basic ones, with a Russian name and the text; Broken is not", (True, 0, False))(
    lambda: (all(i in SHIPPED and sk.entry_kind(SHIPPED[i]) == "basic" for i in NEW),
             sum(1 for i in NEW if SHIPPED[i]["name"].isascii() or len(SHIPPED[i]["text"]) < 40), "broken" in SHIPPED))


def change(cid):
    return tuple(b - a for a, b in zip(BARE, nums(under(cid))))


# hero: Str +2, Dex +3: AC front 13, back 10 (cell 8 loses Dex), CMB 2, CMD 15, initiative 3
S.case("bare", "the hero without a condition", (14, 16, 13, 10, 2, 15, 3, 0))(lambda: BARE[:8])
S.case("cowering", "AC -2, no Dex bonus: front 13 -> 8 (-5), back 10 -> 8", (0, 0, -5, -2, 0, 0, 0, 0, 0))(lambda: change("cowering"))
S.case("flat", "flat-footed: no Dex in the AC (13 -> 10) and in the CMD (15 -> 12); the back has none anyway", (0, 0, -3, 0, 0, -3, 0, 0, 0))(
    lambda: change("flat_footed"))
S.case("pinned", "AC -4 more and no Dex: 13 -> 6, back 10 -> 6", (0, 0, -7, -4, 0, 0, 0, 0, 0))(lambda: change("pinned"))
S.case("deafened", "initiative -4", (0, 0, 0, 0, 0, 0, -4, 0, 0))(lambda: change("deafened"))
S.case("drained", "one negative level: CMB, CMD, saves -1, HP max -5", (0, 0, 0, 0, -1, -1, 0, -1, -5))(lambda: change("energy_drained"))
S.case("drained-hp", "the current HP go down by 5 once: 8 -> 3", 3)(lambda: under("energy_drained").hp_current)
S.case("exhausted", "Str 14 -> 8 (-1), Dex 16 -> 10 (0): CMB -3, CMD -3 - 3, AC and initiative -3", (-6, -6, -3, 0, -3, -6, -3, 0, 0))(
    lambda: change("exhausted"))
S.case("grappled", "Dex -4 -> 12 (+1), CMB -2, CMD -2 by the Dex", (0, -4, -2, 0, -2, -2, -2, 0, 0))(lambda: change("grappled"))
S.case("panicked", "saves -2", (0, 0, 0, 0, 0, 0, 0, -2, 0))(lambda: change("panicked"))
S.case("helpless", "Dex IS 0 (-5), the feat bonus included: AC 13 -> 5, back 10 -> 5, CMD and initiative -8", (0, -16, -8, -5, 0, -8, -8, 0, 0))(
    lambda: change("helpless"))
S.case("paralyzed", "Str and Dex are 0: CMB 2 -> -5, CMD 15 -> 10 - 5 - 5 = 0", (-14, -16, -8, -5, -7, -15, -8, 0, 0))(lambda: change("paralyzed"))
S.case("both", "two conditions that set the same stat do not add up: still 0", (0, 0))(
    lambda: (lambda c: (dv.ability_current(c, "dex"), dv.ability_current(c, "str")))(under("unconscious", under("paralyzed"))))
S.case("actions", "combat.md: a standard action costs 2 of the 3: staggered and disabled leave 2", (3, 2, 2))(
    lambda: tuple(_actions(c) for c in (hero(), under("staggered"), under("disabled"))))


def _actions(ch):
    from wp.commands import active_cmds  # noqa: F401
    from wp.model import screen_view  # noqa: F401
    from wp.model import sheet_targets as stg
    return 3 + stg.value(ch, "actions_max")


S.case("prone", "prone: attack -4 in the number; +4 / -4 of the AC by the kind of the attack stay beside it, not in it",
       (-4, 0, [-4, 4]))(
    lambda: (lambda c: (_melee(c) - _melee(hero()), azv.modes(c)["front"] - 13,
                        sorted(v for v, _t, _s in sit.by_number(c)["ac:2"])))(under("prone")))


def _melee(ch):
    from wp.model import attack_view as av
    from wp.model.character import AttackRecord
    return av.attack(ch, AttackRecord("fist", "unarmed", "unarmed")).to_hit


S.case("deaf-caster", "RULES classes_magic.md: only a slot caster can fail: 20 %, a mana caster 0", (20, 0))(
    lambda: tuple(sv.view(under("deafened", hero(caster=c))).failure_pct for c in ("slots", "mana")))
S.case("text-only", "no number of the sheet moves: confused, fascinated, incorporeal", [(0,) * 9] * 3)(
    lambda: [change(i) for i in ("confused", "fascinated", "incorporeal")])
S.case("aftermath", "an exhausted one becomes fatigued: the end asks", ("fatigued", True))(
    lambda: (convert.status_from_entry(SHIPPED["exhausted"]).aftermath, convert.status_from_entry(SHIPPED["exhausted"]).aftermath_ask))

# ------------------------------------------------------------ the effect that sets a stat
S.case("sources", "the window of the sources: 14 + 2 - 16 = 0, the row names the condition", (0, 0, True))(
    lambda: (lambda c: (lambda t, rows: (t, sum(r["value"] for r in rows if r["counted"]), any(r["value"] == -16 for r in rows)))(
        *ab.view(c, "dex")))(under("helpless")))
S.case("mark", "the stat is marked as lowered", ("bad", 0))(
    lambda: (lambda c: (ab.mark(c, "dex"), ab.table(c)["dex"]["current"]))(under("helpless")))
S.case("form", "the effect editor offers \"replace\" for a stat; another number stays refused", ("replace", "replace_const_only"))(
    lambda: (ef.build({"target": "stat:dex", "value": "0", "mode": "replace"}).note, _refused()))
S.case("nonzero", "a stat set to 6: with +2 from the feat it is 6", 6)(
    lambda: dv.ability_current(hero(Effect("stat:dex", 6, note="replace")), "dex"))


def _refused():
    try:
        ef.build({"target": "ac", "value": "1", "mode": "replace"})
    except ef.EffectFormError as e:
        return e.reason


if __name__ == "__main__":
    sys.exit(S.run())
