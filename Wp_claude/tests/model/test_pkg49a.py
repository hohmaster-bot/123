"""Package 49 P1: the owner decisions on the built classes (owner 2026-12-07, quoted in the package text).
- Q358 (a bug): "Esli chislo zhetonov nenavisti kolduna prevyshaet ego uroven' ... vyzyvaet zverya": the hate tokens
  are a COUNTER (no max); the threshold number = the level.
- Q359: "Esli skazano analogichno, znachit tot zhe bonus": the Otstupnik familiar = the Volshebnik familiar from the
  Otstupnik level (discount 2 x level, competence 3 + level / 3 on the chosen skill, mana grab pool = level).
- Q360: "kogda aktivna peregruzka i on ne snimal metku magii, on budet poluchat' bonus AC": Pole zashchity gives the
  wizard deflection AC = overload while the field mark is on.
- Q365 (a bug): "pozvolyaet schitat' ego specializirovannym i prodvinutym": the familiar skill counts as specialized
  and advanced (+3, ranks = level), the stored tier unchanged.
- Field mark kinds: (a) Magicheskoe sderzhivanie "Bonus ne mozhet prevyshat' uroven' volshebnika"; (b) Shag cherez
  izmereniya drops the mark, "Do konca boya ..." = a status until the end of combat; (c) Stabil'naya magiya "Odin raz
  za boj": a charge refilled at the combat start.
- Kontrol' polya: "nachat' svoj pervyj raund s chetyr'mya raundami peregruzki ... Eto tratit chislo dostupnyh emu
  kantripov v den'": overload 4, cantrips -1, refused at 0.
- Magicheskaya bashnya: "bashnya daet dop. sloty bazy": the bonuses are base buffs taking X slots (lab 1, silver 2,
  gold 3, secret 4); over the slots = the usual over mark.
Numbers by hand: skills.md roll = effective ranks + stat mod + 3 (advanced / specialized) + bonuses; specialized
ranks = the level. Run: python Wp_claude/tests/model/test_pkg49a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import views  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg49a")
SKILLS = {e["id"]: e for e in cs.load_shipped("skills").entries}
ITEMS = {e["id"]: e for e in cs.load_shipped("items").entries}


def feat(ch, fid):
    return next(f for f in ch.feats if f.fid == fid)


def status(ch, sid):
    return next(s for s in ch.statuses if s.sid == sid)


def _hate():
    ch = ck.at(ck.packed(ck.pack(ck.hero(), "koldun_1").state, "koldun_eldri"), level=2)
    for _ in range(3):
        ch = ck.press(ch, "koldun_eldri_hate", "hate_turn")
    return ck.pool(ch, "eldri_hate"), ck.number(ch, "beast_threshold"), ck.pool(ch, "eldri_hate")[0] > ch.level


# owner Q358: 3 tokens at level 2 are kept (no max: the counter reads its current); the threshold = level 2; 3 > 2
S.case("hate-over-level", "level 2: three tokens -> 3 (no cap), threshold 2, over the level",
       ((3, 3), 2, True))(_hate)


def otst(level):
    ch = ck.pack(ck.hero(stats={"int": 10}), "otstupnik_1").state
    ch = ck.taken(ch, "otst_familiar")
    ch = dispatch(ch, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    return ck.at(ch, level=level)


def _otst_familiar():
    out = []
    for level in (3, 6):
        ch = otst(level)
        before = dv.skill_bonus(ch, "magic_art")
        ch = dispatch(ch, "set_ability_choice", fid="otst_familiar", value="magic_art").state
        out.append((dv.total(ch, "spell_price_discount"), dv.skill_bonus(ch, "magic_art") - before,
                    ck.pool(ch, "otst_mana_grab")[1]))
    return tuple(out)


# owner Q359 (= the Volshebnik familiar, Otstupnik level): level 3: discount 6, skill +3 (advanced) + 3 ranks + 4
# (3 + 3 / 3) = 10, pool 3; level 6: discount 12, skill 3 + 6 + 5 = 14, pool 6
S.case("otst-familiar", "Otstupnik familiar at levels 3 / 6: discount 6 / 12, skill +10 / +14, mana grab 3 / 6",
       ((6, 10, 3), (12, 14, 6)))(_otst_familiar)


def wizard(*packs_):
    ch = ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state
    return ck.packed(ch, *packs_)


def _field_defence():
    ch = ck.at(wizard("volsh_school_abjuration"), overload=3)
    off = dv.ac(ch)
    on = dispatch(ch, "activate_status", sid="volsh_field_mark").state
    ticked = dispatch(ck.at(on, overload=1), "tick").state          # the tick lowers the overload 1 -> 0
    return dv.ac(on) - off, status(ticked, "volsh_field_mark").active, dv.ac(ticked) - off


# owner Q360: overload 3 and the mark on -> deflection +3; the tick takes the overload to 0: the mark drops ("Metka
# ... spadaet, kogda peregruzka dostignet nulya"), the bonus is gone
S.case("field-defence", "Pole zashchity: +3 AC on the wizard with the mark at overload 3; overload 0 -> mark off, +0",
       (3, False, 0))(_field_defence)


def _familiar_tier():
    ch = ck.at(wizard("volsh_familiar"), level=1)
    ch = dispatch(ch, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    before = dv.skill_bonus(ch, "magic_art")
    ch = dispatch(ch, "set_ability_choice", fid="volsh_familiar_2", value="magic_art").state
    stored = next(s.tier for s in ch.skills if s.name == "magic_art")
    try:
        dispatch(ch, "promote_skill", name="magic_art", to_tier="specialized")
        refused = None
    except CommandError as err:
        refused = err.reason
    clem = cio.load(os.path.join(HERE, "..", "characters", "clementine.json"))
    cook = next(s.name for s in clem.skills if s.name.endswith("\u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f"))
    return (dv.skill_bonus(ch, "magic_art") - before, stored, dv.skill(ch, "magic_art").tier, refused,
            dv.skill_bonus(clem, cook))


# owner Q365: level 1, Int 16: before 0 + 3 = 3; chosen: rank 1 (specialized = level) + 3 + 3 (advanced) + 3
# (competence) = 10 -> +7; stored tier stays normal, counted specialized; promoting it is refused (already);
# Klementin Kulinarija +9 (owner sheet)
S.case("familiar-spec-adv", "the familiar skill counts as specialized: +7 at level 1, stored normal; Klementin +9",
       (7, "normal", "specialized", "already_promoted", 9))(_familiar_tier)


def _kind_a():
    ch = ck.at(wizard("volsh_bond_jewelry"), overload=5, level=2)
    low = ck.at(ch, overload=1)
    return dv.ac(ch) - dv.ac(ck.at(ch, overload=0)), dv.ac(low) - dv.ac(ck.at(ch, overload=0))


# (a) Magicheskoe sderzhivanie: luck AC = overload, "Bonus ne mozhet prevyshat' uroven' volshebnika": overload 5,
# level 2 -> +2; overload 1 -> +1
S.case("kind-a", "(a) Magicheskoe sderzhivanie: overload 5 at level 2 -> +2 (capped), overload 1 -> +1",
       (2, 1))(_kind_a)


def _kind_b():
    ch = dispatch(ck.at(wizard("volsh_school_conjuration"), overload=4), "activate_status", sid="volsh_field_mark").state
    used = dispatch(ch, "use_active", fid="volsh_school_conjuration_3", aid="drop_mark").state
    st = status(used, "volsh_step_origin")
    ended = dispatch(dispatch(used, "start_combat").state, "end_combat").state
    return (status(used, "volsh_field_mark").active, st.active, st.duration, status(ended, "volsh_step_origin").active,
            used.overload)


# (b) Shag cherez izmereniya: "sbrosit' metku magicheskogo polya ... Do konca boya ...": the mark off, the status on
# until the end of combat (then off); the overload is not touched (4)
S.case("kind-b", "(b) Shag cherez izmereniya: mark dropped, status until the end of combat, overload kept",
       (False, True, "end_of_combat", False, 4))(_kind_b)


def _kind_c():
    ch = ck.at(wizard("volsh_bond_book"), overload=5)
    used = dispatch(ch, "use_active", fid="volsh_bond_book_2", aid="stable").state
    again = ck.refused(used, "use_active", fid="volsh_bond_book_2", aid="stable")
    fresh = dispatch(used, "start_combat").state
    return used.overload, feat(used, "volsh_bond_book_2").usage.charges_current, again, \
        feat(fresh, "volsh_bond_book_2").usage.charges_current


# (c) Stabil'naya magiya "Odin raz za boj ... sbrosit' s sebya vse raundy peregruzki": overload 5 -> 0, charge 1 -> 0,
# a second press refused, the combat start refills it
S.case("kind-c", "(c) Stabil'naya magiya: overload 0, charge 0, again refused, the combat start refills it",
       (0, 0, "not_enough_charges_have", 1))(_kind_c)


def _tower():
    ch = ck.at(wizard(), professionalism=2)
    plain = sn.base_view(ch)
    ch = ck.taken(ch, "volsh_tower")
    lab = dispatch(ch, "catalog_add", kind="items", entry=ITEMS["volsh_tower_lab"]).state
    lab = dispatch(lab, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    no_lab = dispatch(ch, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    full = lab
    for k in ("silver", "gold", "secret"):
        full = dispatch(full, "catalog_add", kind="items", entry=ITEMS["volsh_tower_" + k]).state
    return (sn.base_view(ch)[1] - plain[1], sn.base_view(lab)[0] - plain[0],
            dv.skill_bonus(lab, "magic_art") - dv.skill_bonus(no_lab, "magic_art"),
            sn.base_view(full)[0] - plain[0], sn.base_view(full)[2])


# owner: the tower slots at professionalism 2 = +4 (Q339); Lab (1) takes 1 slot, +1 magic art; lab + silver (2) +
# gold (3) + secret (4) = 10 slots > 5 + 4 = 9 -> the usual over mark (never refused)
S.case("tower-base-buffs", "tower +4 slots; Lab takes 1, +1 skill; 10 slots used of 9 -> over",
       (4, 1, 1, 10, True))(_tower)


def _tower_at(prof):
    ch = ck.at(wizard(), professionalism=prof)
    from wp.model import class_view as cvw
    held = ck.taken(ch, "volsh_tower")
    return (sn.base_view(held)[1] - sn.base_view(ch)[1],
            next((n[3] for n in cvw.numbers(held) if n[1] == "tower_slots"), None))


# owner (package 47) "Magicheskaya bashnya daet 0 / 4 / 6": the tower held (Add, out of order) at professionalism 1
# gives +0; at 3 it gives +6
S.case("tower-at-1", "the tower at professionalism 1 -> +0 base slots (number 0), at 3 -> +6 (number 6)",
       ((0, 0), (6, 6)))(
    lambda: (_tower_at(1), _tower_at(3)))


def _field_control():
    ch = dispatch(wizard(), "buy_professionalism").state
    used = dispatch(ch, "use_active", fid="volsh_prof_field_control", aid="field_control").state
    empty = dispatch(ch, "set_charges", owner_kind="feat", owner_id="volsh_spellcasting", value=0).state
    rows = {(r[0], r[1]): r[4] for r in views.statuses(empty)["actives"]}
    hover = rows[("volsh_prof_field_control", "field_control")]
    return (used.overload, feat(used, "volsh_spellcasting").usage.charges_current,
            ck.refused(empty, "use_active", fid="volsh_prof_field_control", aid="field_control"),
            hover["charges"], hover["refused"])


# owner: "nachat' svoj pervyj raund s chetyr'mya raundami peregruzki ... tratit chislo dostupnyh emu kantripov":
# overload 4, cantrips 5 -> 4; at 0 refused; the hover shows the cantrips left (0 of 5) and the refusal
S.case("field-control", "Kontrol' polya: overload 4, cantrips 4; at 0 refused; hover 0 / 5 + the refusal",
       (4, 4, "not_enough_charges_have", (0, 5), "not_enough_charges_have"))(_field_control)

if __name__ == "__main__":
    sys.exit(S.run())
