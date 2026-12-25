"""Package 87B B-0: the row of attacks for every class [OWNER, 25 Dec: "all attacks and spells move the iteration, except
maneuvers that have none"]: what has the tag "attack" takes 0 / -5 / -10 / -20 and moves the row by one. And the secrets of
the Otstupnik: the save = 10 + Int mod + half the level, the actions of a press. Numbers by hand from RULES/combat.md and the
owner's words. Hero: Int 14 (+2), level 5: DC 10 + 2 + 2 = 14. Run: python Wp_claude/tests/model/test_p87b_row.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import throw_rows as tw  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.commands.catalog_take_cmds import taken  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import actives as ac  # noqa: E402
from wp.model.character import Maneuver  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p87b_row")
SPELLS = [e for e in store.load_shipped("spells").entries if e.get("hit")]
QUIET = [e for e in store.load_shipped("spells").entries if not e.get("hit")][:120]
CLASSES = ("volshebnik", "koldun", "otstupnik")
ROW = [0, -5, -10, -20, -20]


def tr(key, **kw):
    return i18n.t(key, "ru", **kw)


def hero(cid="otstupnik", *aids, level=5):
    ch = ck.pack(ck.hero(die=6, stats={"int": 14, "cha": 14}, mana=Pool(99, 99)), cid + "_1").state
    ch = ck.at(ck.taken(ch, *aids), level=level)
    ch = ck.at(ch, pools=tuple(replace(p, current=9) if p.pid == "unstable" else p for p in ch.pools))
    ch = dispatch(ch, "start_combat").state
    if cid == "mekhanik":                 # package 89B: his presses are made in the suit
        ch = dispatch(ch, "use_active", fid="mekh_exo", aid="exo").state
    return ch


def again(ch):
    """The next press has everything it needs; the row of attacks stays where it is."""
    return replace(ch, actions_current=9, balance_current=0, overload=0, mana=Pool(99, 99),
                   pools=tuple(replace(p, current=9) for p in ch.pools))


def row_of_spell(ch, sp):
    return tw.of_spell(tr, ch, sp)


def tour(ch, entry):
    """The penalties of five casts of one spell."""
    ch = taken(ch, "spells", store._plain(entry))
    sp, out = ch.spells[-1], []
    for _n in ROW:
        row = row_of_spell(ch, sp)
        out.append(row["iterative"])
        plain = tw.of_spell(tr, replace(ch, iterative_count=0), sp)
        assert row["to_hit"] - plain["to_hit"] == row["iterative"], entry["id"]
        ch = again(dispatch(ch, "cast_spell", spid=sp.spid, circle=0, mana_cost=0).state)
    return out


@S.case("spells", "all 92 spells with a roll to hit, a wizard, a koldun and an otstupnik: 0 / -5 / -10 / -20 / -20", (92, []))
def _():
    bad = []
    for cid in CLASSES:
        ch = hero(cid)
        bad += [(cid, e["id"], got) for e in SPELLS for got in (tour(ch, e),) if got != ROW]
    return len(SPELLS), bad[:5]


@S.case("quiet", "a spell without a roll to hit and a maneuver without the tick: the row stands, they take nothing", ([], 1))
def _():
    base, bad = replace(hero("volshebnik"), iterative_count=1), []
    for e in QUIET:
        ch = taken(base, "spells", store._plain(e))
        new = dispatch(again(ch), "cast_spell", spid=ch.spells[-1].spid, circle=0, mana_cost=0).state
        bad += [e["id"]] if new.iterative_count != 1 else []
    ch = replace(base, maneuvers=(Maneuver("m", "Trip", counts_attack=False),))
    return bad, dispatch(ch, "use_maneuver", mid="m").state.iterative_count


def shipped():
    """Every shipped ability with a button whose throw has a roll to hit."""
    return [(e["class"], e["id"], a["id"]) for e in store.load_shipped("class_abilities").entries
            for a in e.get("actives", ()) if a.get("throw", {}).get("hit")]


@S.case("secrets", "every shipped ability with a roll to hit takes the row and moves it once a press (package 89B: + 4 of the Mekhanik)", (8, []))
def _():
    bad = []
    for cid, fid, aid in shipped():
        ch, out = hero(cid, fid), []
        for _n in ROW:
            out.append(tw.of_active(tr, ch, *ac.find(ch, fid, aid), choice="fire")["iterative"])
            ch = again(dispatch(ch, "use_active", fid=fid, aid=aid).state)
        bad += [(fid, out)] if out != ROW else []
    return len(shipped()), bad


@S.case("tag", "the player's word wins: a ray that is no attack, a line that is one", ([0, 1], [0, 2], 1))
def _():
    ch = replace(hero("volshebnik"), iterative_count=1)
    ch = taken(ch, "spells", store._plain(SPELLS[0]))
    no = replace(ch, spells=(replace(ch.spells[-1], counts_attack=False),))
    sp = no.spells[0]
    one = [row_of_spell(no, sp)["iterative"], dispatch(no, "cast_spell", spid=sp.spid, circle=0, mana_cost=0).state.iterative_count]
    line = replace(hero("otstupnik", "otst_acid_line"), iterative_count=1)
    feats = tuple(replace(f, actives=tuple(replace(a, counts_attack=True) for a in f.actives)) for f in line.feats)
    line = replace(line, feats=feats)
    row = tw.of_active(tr, line, *ac.find(line, "otst_acid_line", "pay"))
    two = [row["iterative"], dispatch(line, "use_active", fid="otst_acid_line", aid="pay").state.iterative_count]
    calm = replace(line, in_combat=False, iterative_count=1)
    return one, two, dispatch(calm, "use_active", fid="otst_acid_line", aid="pay").state.iterative_count


SAVES = {"otst_bile": "fort", "otst_steal": "will", "otst_acid_line": "ref", "otst_ice_cone": "ref", "otst_arc": "ref",
         "otst_charm": "will", "otst_discord": "will"}


@S.case("dc", "Int +2, level 5: 14; Int +2, level 1: 12; in the hover, in the words of the throw and in the log",
        ({k: (v, 14) for k, v in SAVES.items()}, [12] * 7, [], []))
def _():
    now, first, silent, log = {}, [], [], []
    for fid, save in SAVES.items():
        ch = hero("otstupnik", fid)
        f, a = ac.find(ch, fid, "pay")
        now[fid] = ac.hover(ch, f, a)["save"]
        low = replace(ch, level=1)
        first.append(ac.hover(low, *ac.find(low, fid, "pay"))["save"][1])
        words = tw.of_active(tr, ch, f, a, "fire")["said"]
        silent += [] if any("\u041a\u0421 14" in w for w in words) else [(fid, words)]
        r = dispatch(ch, "use_active", fid=fid, aid="pay")
        log += [] if r.info.get("dc") == 14 else [(fid, dict(r.info))]
    return now, first, silent, log


@S.case("actions", "1: the three with a touch from afar; 2: a line, a cone, the first aid; 0: the veil and what changes a cast",
        {"otst_sonic": 1, "otst_ignite": 1, "otst_arc": 1, "otst_acid_line": 2, "otst_ice_cone": 2, "otst_first_aid": 2,
         "otst_veil": 0, "otst_crushing": 0, "otst_fake": 0, "otst_improvisation": 0, "otst_bile": 0})
def _():
    out = {}
    for fid in ("otst_sonic", "otst_ignite", "otst_arc", "otst_acid_line", "otst_ice_cone", "otst_first_aid", "otst_veil",
                "otst_crushing", "otst_fake", "otst_improvisation", "otst_bile"):
        ch = hero("otstupnik", fid)
        a = ac.find(ch, fid, "pay")[1]
        new = ch if a.at_cast else dispatch(ch, "use_active", fid=fid, aid="pay").state
        out[fid] = actions_current(ch) - actions_current(new)
    return out


@S.case("old-file", "a hero of the version before gets the actions and the saves; a number the player typed stays", (1, 14, 0))
def _():
    ch = hero("otstupnik", "otst_sonic", "otst_charm", "otst_arc")
    old = entry_fill._changes("2026.12.24.6")

    def was(f):
        from wp.model import races
        return replace(f, actives=races._actives(old[f.fid])) if f.fid in old else f
    feats = tuple(was(f) for f in ch.feats)
    feats = tuple(replace(f, actives=tuple(replace(a, actions=3) for a in f.actives)) if f.fid == "otst_arc" else f for f in feats)
    new = entry_fill.fill(replace(ch, feats=feats), "2026.12.24.6")
    f, a = ac.find(new, "otst_charm", "pay")
    return ac.find(new, "otst_sonic", "pay")[1].actions, ac.hover(new, f, a)["save"][1], ac.find(new, "otst_arc", "pay")[1].actions - 3


if __name__ == "__main__":
    sys.exit(S.run())
