"""Package 87D part N (RULES/weapons.md "The groups of Godbound", RULES/combat.md "Loading", "After an attack"): the eleven
mechanisms in the window. The hero: Str 16 (+3), Dex 10, BAB 0, 60 balance, 3 actions; all numbers by
hand from the documents of the owner. Run: python Wp_claude/tests/ui/test_p87d_rules.py"""
import os
import sys
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _p87d_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app import weapon_words as ww  # noqa: E402
from wp.catalog import weapons_catalog as wc  # noqa: E402
from wp.commands.reaction_cmds import reactions_max  # noqa: E402
from wp.model import weapon_props as wpr  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

S, t, tr = Suite("test_p87d_rules"), kit.t, kit.tr
text, rolls, press = kit.text, kit.rolls, kit.press


def strike(w, n=0):
    """The attack of the n-th thing in the hands."""
    w.clipboard.text = ""
    s = w.session
    rid = [a.rid for a in s.character.attacks if a.item == "w%d" % n][-1]
    rc.copy_attack(w, rc._run(w), rid)
    return rolls(w)


def after(w, *names):
    """Press the buttons under the last attack; the rolls they put."""
    s, out = w.session, []
    for name in names:
        m = st.last(tr, s)
        b = next(x for x in st.after_buttons(s, m) if name in (x["aid"], x["name"]))
        w.clipboard.text = ""
        assert rc.after_press(w, None, m, b).ok
        out += rolls(w)
    return out


# ------------------------------------------------------------------ N1-N4, N10, N11
@S.case("n1", "Momentum: 2d4+4 (Str 3 x1.5), the second +2 at -5, the third +4 at -10",
        (["1d20cs>20+3", "2d4+4"], ["1d20cs>20-2", "2d4+6"], ["1d20cs>20-7", "2d4+8"]))
def _():
    _s, w = kit.window("n1", "gb_polearms", 4, ("gb_guisarme",))
    return tuple(press(w, "gb_polearms.momentum") for _n in range(3))


@S.case("pressing", "Pressing: the second -4, the third -8 instead of -5 and -10", ("1d20cs>18+3", "1d20cs>18-1", "1d20cs>18-5"))
def _():
    _s, w = kit.window("pressing", "gb_heavy_blades", 5, ("gb_falchion",))
    return tuple(press(w, "gb_heavy_blades.pressing")[0] for _n in range(3))


@S.case("n2", "Crushing: the dice of the mace x2, not the Str; Reaping: +1d6 is only said", (["1d20cs>20+3", "2d6+3"], True))
def _():
    _s, w = kit.window("n2", "gb_clubs", 1, ("club",))
    one = press(w, "gb_clubs.crush")
    _s, w = kit.window("n2b", "gb_light_blades", 5, ("gb_sickle",))
    press(w, "gb_light_blades.harvest")
    return one, "+1d6 " in text(w) and "1d6+3" in rolls(w)


@S.case("n3", "a met charge: the whole damage x2; an aimed throw: half of it, down", ("(1d6+3)*2", "floor((1d4+3)/2)"))
def _():
    _s, w = kit.window("n3", "gb_spears", 4, ("gb_short_spear",))
    one = press(w, "gb_spears.meet")[1]
    _s, w = kit.window("n3b", "gb_thrown", 4, ("gb_throwing_knives",))
    return one, press(w, "gb_thrown.aimed")[1]


@S.case("n4", "two short swords -2 / -6 (-4 / -8 less 2); two hand crossbows 0 / 0; two fists 0 / 0",
        (["1d20cs>19+1", "1d20cs>19-3"], ["1d20cs>19", "1d20cs>19"], ["1d20cs>20+3", "1d20cs>20+3"]))
def _():
    out = []
    for gid, lv, held, tid in (("gb_light_blades", 5, ("gb_short_sword",) * 2, "pair_swords"), ("gb_crossbows", 5, ("gb_hand_crossbow",) * 2, "grip"),
                               ("contact", 6, (), "both_fists")):
        _s, w = kit.window("n4" + tid, gid, lv, held)
        out.append(press(w, "%s.%s" % (gid, tid))[::2])
    return tuple(out)


@S.case("n10", "the tail of the dragon: three checks of the trip; Sheaf: a check AND the attack",
        (3, ["1d20+3", "1d20cs>20+3", "2d4+4"]))
def _():
    _s, w = kit.window("n10", "gb_clubs", 8, ("quarterstaff",))
    w.answer_int = 3
    one = press(w, "gb_clubs.dragon_tail")
    _s, w = kit.window("n10b", "gb_hammers", 7, ("gb_scythe",))
    return len(one), press(w, "gb_hammers.sheaf")


@S.case("n11", "the net: 0 the first time, -4 in the next round of the same combat, 0 in the next combat; no damage in the text",
        (["1d20cs>20"], ["1d20cs>20-4"], ["1d20cs>20"]))
def _():
    s, w = kit.window("n11", "gb_thrown", 4, ("gb_net",))
    out = [press(w, "gb_thrown.entangle")]
    assert s.dispatch("tick").ok
    out.append(press(w, "gb_thrown.entangle"))
    assert s.dispatch("end_combat").ok and s.dispatch("start_combat").ok
    return tuple(out) + (press(w, "gb_thrown.entangle"),)


# ------------------------------------------------------------------ N5 loading
def loaded(s):
    return tuple(not wpr.empty(s.character, it) for it in s.character.items if it.iid.startswith("w"))


@S.case("n5", "a heavy crossbow: loaded, the shot empties it, the question, 3 actions; undone; free outside; loaded at the end of a combat",
        ((True,), (False,), True, 3, (True,), (False,), 0, (True,)))
def _():
    s, w = kit.window("n5", "gb_crossbows", 5, ("gb_heavy_crossbow",))
    out = [loaded(s)]
    strike(w)
    out.append(loaded(s))
    w.answer_choice = ""
    had = s.character
    out.append(strike(w) == [] and s.character is had)
    assert s.dispatch("tick").ok
    assert s.dispatch("reload_weapon", iid="w0").ok
    out += [3 - s.character.actions_current, loaded(s)]
    s.undo()
    out.append(loaded(s))
    assert s.dispatch("end_combat").ok
    out += [s.dispatch("reload_weapon", iid="w0").ok and 1 or 0, loaded(s)]
    return tuple(out)


@S.case("n5-both", "two hand crossbows: one press loads one below Specialist 2, both from it; the light one 1 action; switched off at the thing",
        ((True, False), (True, True), 1, 0))
def _():
    out = []
    for lv in (5, 6):
        s, w = kit.window("both%d" % lv, "gb_crossbows", lv, ("gb_hand_crossbow",) * 2)
        press(w, "gb_crossbows.grip")
        assert loaded(s) == (False, False)
        assert s.dispatch("reload_weapon", iid="w0").ok
        out.append(loaded(s))
    s, w = kit.window("light", "gb_crossbows", 5, ("light_crossbow",))
    it = s.character.item("w0")
    out.append(wpr.reload_cost(s.character, it))
    out.append(wpr.reload_cost(s.character, replace(it, reload=0)))
    return tuple(out)


# ------------------------------------------------------------------ N6, N7, N8
def reactions(s):
    return reactions_max(s.character)


@S.case("n6", "Knock-out: a switch of the sheet, off at first; on = said at every damage until it is switched off; the halberd: blunt",
        (False, False, True, True, True))
def _():
    s, w = kit.window("n6", "gb_clubs", 1, ("club",))
    sid = next(x.sid for x in s.character.statuses if x.source == "group:gb_clubs")
    word = "\u043d\u0435\u043b\u0435\u0442\u0430\u043b\u044c\u043d"
    out = [next(x for x in s.character.statuses if x.sid == sid).active]
    strike(w)
    out.append(word in text(w))
    assert s.dispatch("activate_status", sid=sid).ok
    strike(w)
    out.append(word in text(w))
    strike(w)
    out.append(word in text(w))
    s, w = kit.window("n6b", "gb_polearms", 5, ("gb_halberd",))
    sid = next(x.sid for x in s.character.statuses if x.source == "group:gb_polearms")
    assert s.dispatch("activate_status", sid=sid).ok
    strike(w)
    return tuple(out) + ("\u0434\u0440\u043e\u0431\u044f\u0449" in text(w) and "\u0440\u0443\u0431\u044f\u0449" not in text(w),)


@S.case("n7", "Valour of the guardsman: +2 reactions, +4 CMD said; at Specialist 3 and with another weapon it is refused",
        (2, "special_level", "stance_weapon"))
def _():
    s, _w = kit.window("n7", "gb_polearms", 8, ("gb_guisarme",))
    was = reactions(s)
    r = s.dispatch("set_active_stance", fid="gb_polearms.valor")
    assert r.ok, r.reason
    now = reactions(s) if was is not None else None
    out = [now - was]
    for lv, kind in ((7, "gb_guisarme"), (8, "gb_glaive")):
        s, _w = kit.window("n7" + kind, "gb_polearms", lv, (kind,))
        out.append(s.dispatch("set_active_stance", fid="gb_polearms.valor").reason)
    return tuple(out)


def held(name, gid, level, kinds, field):
    ch = t.hero(gid, level, kinds).character
    return getattr(wpr.held(ch, ch.item("w0")), field)


@S.case("n8", "a level below / at the level: finesse of the light mace and the scimitar, the staff double, thrown, hardness, the dice",
        ((False, True), (False, True), (False, True), (0, 10), (5, 10), ("2d6", "2d8")))
def _():
    rows = (("gb_clubs", 3, "gb_light_mace", "finesse"), ("gb_heavy_blades", 4, "gb_scimitar", "finesse"), ("gb_clubs", 4, "quarterstaff", "double"),
            ("gb_clubs", 5, "gb_light_mace", "range_ft"), ("gb_hammers", 8, "gb_heavy_pick", "durability"),
            ("gb_heavy_blades", 12, "gb_greatsword", "damage_medium"))
    return tuple(tuple(held("n8%d%d" % (i, n), g, n, (k,), f) for n in (lv - 1, lv)) for i, (g, lv, k, f) in enumerate(rows))


@S.case("n8-spear", "the spear beside a shield: one hand, and both are held; without the level it does not go; said at the thing",
        (2, True, 1, True, 2, False, 2, False))
def _():
    out, sh = [], replace(wc.make_item(wc.load_default(), "club", "sh"), kind="shield", groups=(), hands=1, wkind="", carried=True)
    for lv in (4, 3):
        s = t.hero("gb_spears", lv, ("gb_spear",))
        out.append(wpr.hands(s.character, s.character.item("w0")))
        s.character = replace(s.character, items=s.character.items + (sh,))
        r = s.dispatch("equip_hands", iid="sh")
        out += [r.ok, wpr.hands(s.character, s.character.item("w0"))]
        out.append(any("\u041b\u0443\u0447\u0448\u0438\u0439 \u0434\u0440\u0443\u0433" in x for x in ww.lines(tr, s.character, s.character.item("w0"))))
    return tuple(out)


# ------------------------------------------------------------------ N9 the buttons
@S.case("n9", "Wings: both hit = +1 morale, once; both missed = a status; the miss of the heavy halberd = 3; four hits = 2d4; killed = an action back",
        (1, True, True, ["3"], ["2d4"], (1, 2)))
def _():
    s, w = kit.window("n9", "gb_polearms", 8, ("gb_glaive",))
    press(w, "gb_polearms.wings")
    after(w, st.after_buttons(s, st.last(tr, s))[0]["aid"])
    out = [s.character.morale_scale, st.after_buttons(s, st.last(tr, s))[0]["done"]]
    n = len(s.character.statuses)
    after(w, st.after_buttons(s, st.last(tr, s))[1]["aid"])
    out.append(len(s.character.statuses) == n + 1)
    s, w = kit.window("n9b", "gb_polearms", 9, ("gb_heavy_halberd",))
    press(w, "gb_polearms.annihilate")
    out.append(after(w, st.after_buttons(s, st.last(tr, s))[0]["aid"]))
    s, w = kit.window("n9c", "gb_crossbows", 8, ("gb_hand_crossbow",))
    strike(w)
    out.append(after(w, "four"))
    s, w = kit.window("n9d", "gb_axes", 6, ("gb_great_axe",))
    press(w, "gb_axes.fury")
    had = s.character.actions_current
    after(w, "kill")
    return tuple(out) + ((had, s.character.actions_current),)


# ------------------------------------------------------------------ the rest of W3
@S.case("counter", "Counterstroke: +2, the second in the round +4 at -5, the third +6 at -10", ("1d20cs>20+5", "1d20cs>20+2", "1d20cs>20-1"))
def _():
    _s, w = kit.window("counter", "gb_axes", 4, ("gb_battle_axe",))
    return tuple(press(w, "gb_axes.counter")[0] for _n in range(3))


def bow(tag, rating):
    s, w = kit.window(tag, "gb_bows", 7, ("gb_composite_longbow",))
    s.character = replace(s.character, items=tuple(replace(x, str_rating=rating) if x.iid == "w0" else x for x in s.character.items))
    return strike(w)


@S.case("bow", "Str +3, standing still (+2 / +2): a bow for +2 gives +2 to damage, for +3 gives 3, for +5 gives 3 and -2 to hit",
        (["1d20cs>20+2", "1d8+4"], ["1d20cs>20+2", "1d8+5"], ["1d20cs>20", "1d8+5"]))
def _():
    return bow("bow2", 2), bow("bow3", 3), bow("bow5", 5)


@S.case("bow-price", "a short composite bow for +2: 4 x 3 = 12 gold; a long one for +1: 6 x 2 = 12 gold; the plain bow is not asked",
        ((12, 2), (12, 1), False))
def _():
    a, b = t.WEAPONS["gb_composite_shortbow"], t.WEAPONS["gb_composite_longbow"]
    one, two = ww.with_strength(a, 2), ww.with_strength(b, 1)
    return (one["price_sp"], one["str_rating"]), (two["price_sp"], two["str_rating"]), ww.asks_strength(t.WEAPONS["gb_longbow"])


@S.case("sniper", "Sniper: the next attack +3 / +3, the one after it not", (["1d20cs>20+5", "1d10+5"], True))
def _():
    s, w = kit.window("sniper", "gb_bows", 6, ("gb_tall_bow",))
    press(w, "gb_bows.sniper")
    assert s.dispatch("tick").ok
    one = strike(w)
    return one, strike(w)[1] == "1d10+2"


@S.case("arc", "Arc hit: the next attack -2 instead of -5, the one after it -10", ("1d20cs>20+2", "1d20cs>20", "1d20cs>20-8"))
def _():
    s, w = kit.window("arc", "gb_bows", 5, ("gb_longbow",))
    one = press(w, "gb_bows.arc")[0]
    after(w, "hit")
    return one, strike(w)[0], strike(w)[0]


@S.case("gauntlet", "spiked gauntlets as the second weapon: the whole Str; two clubs of the same size only half", (3, 1))
def _():
    out = []
    for tag, gid, kind in (("g1", "contact", "spiked_gauntlet"), ("g2", "gb_clubs", "club")):
        s, w = kit.window(tag, gid, 5, (kind, kind))
        rid = next(a.rid for a in s.character.attacks if a.item == "w0" and a.group == gid)
        off = next(a.rid for a in s.character.attacks if a.item == "w1" and a.group == gid)
        s.character = replace(s.character, attacks=tuple(replace(a, twf=True, twf_off=off) if a.rid == rid else a for a in s.character.attacks))
        row = next(r for r in ar.rows(s) if r["kind"] == "off")
        out.append(row["damage"])
    return tuple(out)


@S.case("saved", "an unloaded crossbow, a bow for +2 and the count of the net are in the file", True)
def _():
    s, w = kit.window("saved", "gb_crossbows", 5, ("gb_heavy_crossbow",))
    strike(w)
    was = replace(s.character, log=(), log_seq=0)
    s.save()
    s.open(s.character_id if hasattr(s, "character_id") else "saved")
    return replace(s.character, log=(), log_seq=0) == was


if __name__ == "__main__":
    sys.exit(S.run())
