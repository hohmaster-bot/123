"""Package 56 (core): statuses - the model (kind, escape DC, aftermath, own source), the status catalog seed, the
round countdown with one-time effects, the aftermath, the spell status block, the consumable aftermath, the window rows.
Numbers by hand (owner 2026-12-08 "RAGE EXAMPLE"; RULES/buffs.md "Status window", "Aftermath"; the OGL conditions):
- rage (catalog "Yarost' (primer)"): Str 10 -> 14 (+4), AC -2, temp HP +2 ONCE at activation (still 2 after a tick,
  not 4), 6 rounds: started in round 1 it is on in rounds 1-6 (5 ticks: 1 round left), the 6th tick (start of round 7)
  ends it; the aftermath "Utomlyon" (fatigued, automatic) is on: Str 10 - 2 = 8, Dex 10 - 2 = 8 (mod -1: AC -1 from
  the start); the temp HP of the rage go with it (0).
- the rage ended by hand (remove_status) applies the aftermath too; an "asked" aftermath gives a reminder with the
  button add_status (nothing changes until pressed; pressed: fatigued on).
- Haste (spell, buff, duration "level") on myself at level 5: 5 rounds, AC +1 (dodge), Ref +1; at level 1: 1 round.
- Entangle (spell, debuff, duration "10 * level") as a timer only at level 3: 30 rounds, no effect (Dex 10, AC same).
- the catalog "Zaputan" applied with 3 rounds typed: Dex 10 -> 6 (mod -2: AC -2), attack -2, 3 rounds; applied again with 5: the same
  entry, 5 rounds (no second copy); 0 rounds refused (status_rounds_positive).
- a consumable with the status "potion" (2 rounds) and the aftermath fatigued: fatigued on after the 2nd tick; a
  consumable without a status: fatigued at once.
- Neostanovimoe chudovishche (class ability status) is shown under the source "Class" and gives fast healing 2 x 3 = 6
  when switched on from the window (one record).
Run: python Wp_claude/tests/model/test_pkg56a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg56a")
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}


def reason(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


def st(ch, name):
    return next((s for s in ch.statuses if s.name == name), None)


def tick(ch, n=1):
    for _ in range(n):
        ch = dispatch(ch, "tick").state
    return ch


# ------------------------------------------------------------------ P2: the catalog seed
SEED = ("flanked", "haste", "entangled", "fatigued", "frightened", "dazed", "invisible", "slowed", "nauseated")


def _seed():
    es = [STATUSES[i] for i in SEED]
    return (len(es), all(e.get("module") == "classic" for e in es), all(e["text"].startswith("\u0421\u0435\u043c\u044f, \u0430\u0432\u0442\u043e\u0440 \u0437\u0430\u043f\u043e\u043b\u043d\u0438\u0442")
                                                                       for e in es if e["id"] != "flanked"),
            [e["name"] for e in es], STATUSES["rage_example"]["name"])


S.case("seed", "9 OGL conditions of module classic, marked 'semya, avtor zapolnit', Russian names; the owner's rage",
       (9, True, True, ["\u0424\u043b\u0430\u043d\u043a\u0438\u0440\u043e\u0432\u0430\u043d", "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435", "\u0417\u0430\u043f\u0443\u0442\u0430\u043d", "\u0423\u0442\u043e\u043c\u043b\u0451\u043d", "\u0418\u0441\u043f\u0443\u0433\u0430\u043d", "\u041e\u0448\u0435\u043b\u043e\u043c\u043b\u0451\u043d", "\u041d\u0435\u0432\u0438\u0434\u0438\u043c\u043e\u0441\u0442\u044c",
                        "\u0417\u0430\u043c\u0435\u0434\u043b\u0435\u043d\u0438\u0435", "\u0422\u043e\u0448\u043d\u043e\u0442\u0430"], "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"))(_seed)


def _folder():
    shipped = cs.load_shipped("statuses")
    return sorted(set(dict(shipped.entry_sources).values())), "rage" in STATUSES, "bleeding" in STATUSES


S.case("folder", "the status catalog is a folder (core + classic; package 85: + ranniag) like feats; the old samples stay",
       (["classic", "core", "ranniag"], True, True))(_folder)


# ------------------------------------------------------------------ P1 / P6: the rage
def _rage():
    ch = dispatch(ck.hero(), "start_combat").state
    ac0, temp0 = dv.ac(ch), dv.temp_hp_total(ch)
    on = dispatch(ch, "apply_status", entry=STATUSES["rage_example"]).state
    r = st(on, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)")
    first = (dv.ability_current(on, "str"), dv.ac(on) - ac0, dv.temp_hp_total(on) - temp0, r.remaining, r.kind)
    one = tick(on)
    five = tick(on, 5)
    six = tick(on, 6)
    rage5, rage6 = st(five, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"), st(six, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)")
    tired = st(six, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d")
    return (first, dv.temp_hp_total(one) - temp0, (rage5.active, rage5.remaining, five.combat_round),
            (rage6.active, six.combat_round), (tired is not None and tired.active, dv.ability_current(six, "str"),
                                              dv.ability_current(six, "dex"), dv.ac(six) - ac0,
                                              dv.temp_hp_total(six) - temp0))


S.case("rage", "Str 14, AC -2, temp HP +2 once (still 2 after a tick), 6 rounds; 5 ticks: on, 1 left, round 6; "
       "6th tick: off at round 7; fatigued on: Str 8, Dex 8 (mod -1: AC -1), temp HP 0",
       ((14, -2, 2, 6, "buff"), 2, (True, 1, 6), (False, 7), (True, 8, 8, -1, 0)))(_rage)


def _rage_by_hand():
    on = tick(dispatch(ck.hero(), "apply_status", entry=STATUSES["rage_example"]).state)   # pkg 57: 1 round ran (Q404)
    r = dispatch(on, "remove_status", sid=st(on, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)").sid)
    return st(r.state, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d").active, r.info.get("aftermath")


S.case("rage-end-by-hand", "ended at will: the aftermath is applied the same way (automatic)",
       (True, (("\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)", "auto", "\u0423\u0442\u043e\u043c\u043b\u0451\u043d"),)))(_rage_by_hand)


def _rage_ask():
    entry = dict(STATUSES["rage_example"], aftermath_ask=True)
    on = dispatch(ck.hero(), "apply_status", entry=entry).state
    done = tick(on, 6)
    tired = st(done, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d")
    note = done.trigger_notes[-1]
    pressed = dispatch(done, "run_trigger_action", nid=note.nid).state
    return (tired.active, note.action, note.target == tired.sid, note.text, st(pressed, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d").active,
            dv.ability_current(pressed, "str"))


S.case("rage-ask", "asked aftermath: a reminder with add_status (fatigued still off); pressed: on, Str 8",
       (False, "add_status", True, "status.aftermath_note", True, 8))(_rage_ask)


def _no_aftermath_on_delete():
    on = dispatch(ck.hero(), "apply_status", entry=STATUSES["rage_example"]).state
    gone = dispatch(on, "delete_status", sid=st(on, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)").sid).state
    return st(gone, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d")


S.case("delete-no-aftermath", "a deleted entry has no aftermath", None)(_no_aftermath_on_delete)


# ------------------------------------------------------------------ the catalog applied with rounds typed by hand
def _apply():
    ch = ck.hero()
    a0 = dv.ac(ch)
    on = dispatch(ch, "apply_status", entry=STATUSES["entangled"], ticks=3).state
    e = st(on, "\u0417\u0430\u043f\u0443\u0442\u0430\u043d")
    again = dispatch(on, "apply_status", entry=STATUSES["entangled"], ticks=5).state
    return (dv.ability_current(on, "str"), dv.ability_current(on, "dex"), e.remaining, e.kind, dv.ac(on) - a0,
            st(again, "\u0417\u0430\u043f\u0443\u0442\u0430\u043d").remaining, sum(1 for s in again.statuses if s.name == "\u0417\u0430\u043f\u0443\u0442\u0430\u043d"),
            reason(ch, "apply_status", entry=STATUSES["entangled"], ticks=0))


S.case("apply-rounds", "Zaputan with 3 rounds: Dex 6 (-4: mod -2, AC -2), 3 rounds; again with 5: same entry, 5 rounds; 0 refused",
       (10, 6, 3, "debuff", -2, 5, 1, "status_rounds_positive"))(_apply)


def _typed_rounds():
    on = dispatch(ck.hero(), "apply_status", entry=STATUSES["fatigued"], ticks=2).state
    f = next(x for x in on.statuses if x.source == "catalog:fatigued")
    two = tick(on, 2)
    return f.duration, f.remaining, next(x for x in two.statuses if x.sid == f.sid).active


S.case("typed-rounds", "a status 'until ended' (fatigued) applied with 2 rounds typed: 2 rounds, off after 2 ticks",
       ("ticks", 2, False))(_typed_rounds)


def _apply_timer():
    ch = ck.hero()
    on = dispatch(ch, "apply_status", entry=STATUSES["entangled"], ticks=4, timer=True).state
    e = st(on, "\u0417\u0430\u043f\u0443\u0442\u0430\u043d")
    return dv.ability_current(on, "dex"), e.kind, e.effects, e.remaining, bool(e.note)


S.case("apply-timer", "timer only: no effect (Dex 10), kind timer, 4 rounds, the text kept",
       (10, "timer", (), 4, True))(_apply_timer)


def _haste_status():
    ch = ck.hero()
    a0 = dv.ac(ch)
    on = dispatch(ch, "apply_status", entry=STATUSES["haste"], ticks=2).state
    return dv.ac(on) - a0, stv.save(on, "ref").total - stv.save(ch, "ref").total


S.case("haste-numbers", "Uskorenie: AC +1 (dodge), Ref +1 (untyped: dodge is AC only here, Q402)", (1, 1))(_haste_status)


# ------------------------------------------------------------------ P4: the spell status block
def _spell(level, sid):
    ch = replace(ck.hero(), level=level)
    return dispatch(ch, "catalog_add", kind="spells", entry=SPELLS[sid]).state


def _haste_self():
    out = []
    for level in (5, 1):
        ch = _spell(level, "haste")
        sp = ch.spells[-1]
        r = dispatch(ch, "spell_status", spid=sp.spid, index=0)
        h = st(r.state, "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435")
        out.append((h.remaining, h.kind, h.source == "spell:" + sp.spid, dv.ac(r.state) - dv.ac(ch), r.info["rounds"]))
    return out


S.case("haste-self", "Haste on myself = caster level rounds: level 5 -> 5, level 1 -> 1; AC +1 (the catalog status)",
       [(5, "buff", True, 1, 5), (1, "buff", True, 1, 1)])(_haste_self)


def _entangle_timer():
    ch = _spell(2, "entangle")         # package 58: level 2 = 20 rounds (more than 20 = until ended, test_pkg58a)
    sp = ch.spells[-1]
    on = dispatch(ch, "spell_status", spid=sp.spid, index=0, timer=True).state
    e = st(on, "\u0417\u0430\u043f\u0443\u0442\u0430\u043d")
    return (e.remaining, e.kind, e.effects, dv.ability_current(on, "dex"), dv.ac(on) - dv.ac(ch), e.escape_dc,
            reason(ch, "spell_status", spid=sp.spid, index=3))


S.case("entangle-timer", "Entangle as a timer only at level 2: 10 x 2 = 20 rounds (the owner limit 20 keeps the "
       "timer, package 58), no effect, the escape DC text; a missing row refused", (20, "timer", (), 10, 0, "\u0421\u0438\u043b\u0430 \u0438\u043b\u0438 \u041c\u0430\u0441\u0442\u0435\u0440 \u043f\u043e\u0431\u0435\u0433\u0430, \u041a\u0421 \u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u044f",
                                 "spell_status_missing"))(_entangle_timer)


def _block_copied():
    sp = _spell(1, "slow").spells[-1]
    row = sp.status_block[0]
    return row.name, row.kind, row.rounds, row.status


S.case("block-copied", "the catalog spell's status block is copied into the spell card (Slow)",
       ("\u0417\u0430\u043c\u0435\u0434\u043b\u0435\u043d\u0438\u0435", "debuff", "level", "slowed"))(_block_copied)


# ------------------------------------------------------------------ P5: the consumable aftermath
def _consumable():
    potion = ef.Status("Zel'e", sid="potion", duration=ef.TICKS, full_ticks=2, active=False)
    a = Item("a", "Zel'e sily", consumable=True, quantity=2, on_use_status="potion", aftermath="fatigued")
    b = Item("b", "Stimulyator", consumable=True, quantity=1, aftermath="fatigued")
    ch = replace(ck.hero(), items=(a, b), statuses=(potion,))
    used = dispatch(ch, "use_consumable", iid="a").state
    one, two = tick(used), tick(used, 2)
    now = dispatch(ch, "use_consumable", iid="b")
    return (st(one, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d"), st(two, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d").active, st(now.state, "\u0423\u0442\u043e\u043c\u043b\u0451\u043d").active,
            now.info.get("aftermath"))


S.case("consumable", "potion 2 rounds: fatigued after the 2nd tick; a consumable without a status: at once",
       (None, True, True, (("Stimulyator", "auto", "\u0423\u0442\u043e\u043c\u043b\u0451\u043d"),)))(_consumable)


# ------------------------------------------------------------------ the class ability: one state, two places
def _monster_window():
    from wp.app import status_window as sw
    ch = ck.taken(replace(dispatch(ck.hero(), "set_class", class_id="volshebnik").state, level=5),
                  "volsh_school_transmutation_2")
    m = st(ch, "\u041d\u0435\u043e\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u043c\u043e\u0435 \u0447\u0443\u0434\u043e\u0432\u0438\u0449\u0435")
    cat = sw.category(ch, m)
    on = dispatch(ch, "activate_status", sid=m.sid).state
    return cat, stv.view(on)["fast_healing"].total, st(on, "\u041d\u0435\u043e\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u043c\u043e\u0435 \u0447\u0443\u0434\u043e\u0432\u0438\u0449\u0435").remaining


S.case("monster-class", "Neostanovimoe chudovishche: source Class in the window; on: fast healing 2 x 3 = 6, 5 rounds",
       ("class", 6, 5))(_monster_window)


def _own_toggle():
    from wp.app import status_window as sw
    r = dispatch(ck.hero(), "add_own_ability", title="Yarost'", mode="toggle")
    ch = r.state
    s0 = ch.statuses[-1]
    return sw.category(ch, s0), dispatch(ch, "activate_status", sid=s0.sid).state.statuses[-1].active


S.case("own-toggle", "an own on / off ability: its status is under Abilities (package 72: the source kind); switched on by the same record",
       ("ability", True))(_own_toggle)


def _group():
    on = dispatch(ck.hero(), "apply_status", entry=STATUSES["haste"], ticks=3).state
    sid = st(on, "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435").sid
    saved = dispatch(on, "set_status_group", sid=sid, group="\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438").state
    copy = dispatch(on, "set_status_group", entry=STATUSES["slowed"], group="\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438").state
    return (st(saved, "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435").own_source, st(copy, "\u0417\u0430\u043c\u0435\u0434\u043b\u0435\u043d\u0438\u0435").own_source, st(copy, "\u0417\u0430\u043c\u0435\u0434\u043b\u0435\u043d\u0438\u0435").active,
            reason(on, "set_status_group", entry=STATUSES["slowed"], group=""))


S.case("own-source", "save as a source 'Soyuzniki': a sheet status, a catalog copy (inactive); no name refused",
       ("\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438", "\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438", False, "name_required"))(_group)


# ------------------------------------------------------------------ storage
def _storage():
    ch = _spell(5, "haste")
    ch = dispatch(ch, "apply_status", entry=dict(STATUSES["rage_example"], aftermath_ask=True, escape_dc="\u0421\u0438\u043b\u0430 15"),
                  ticks=3).state
    ch = dispatch(ch, "set_status_group", sid=st(ch, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)").sid, group="\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438").state
    back = cio.loads(cio.dumps(ch))
    return back.statuses == ch.statuses, back.spells == ch.spells, st(back, "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)").escape_dc


S.case("storage", "the new status fields and the spell status block survive save / load", (True, True, "\u0421\u0438\u043b\u0430 15"))(
    _storage)


def _timer_bonuses():
    s = ef.Status("T", effects=(ef.Effect("ac", 5),), kind=ef.TIMER)
    return ef.bonuses_from((s,))


S.case("timer-no-bonus", "a timer-only status gives no bonus even with an effect", ())(_timer_bonuses)

if __name__ == "__main__":
    sys.exit(S.run())
