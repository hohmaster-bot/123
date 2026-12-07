"""Package 49 P1: professionalism BY NUMBER (owner: "Ya poetomu i govoril tebe narezat' vse sposobnosti").
- Packs "Professionalizm <Klass> N": Volshebnik 1 = Nauchnoe koldovstvo + Kontrol' polya + 1 spell of the max circle
  ("Kazhdyj raz ... odno zaklinanie", "Kogda Vy berete professionalizm pervyj raz ..."); 2 = Magicheskaya bashnya
  ("Nachinaya so vtorogo professionalizma") + 1 spell; 3+ = 1 spell. Koldun: the line "Vy poluchaete 2 prodvinutyh
  navyka ... 1 zaklinanie Vashego vysshego kruga" each time, odd: spell DC +1, even: a spell a circle above (reminders).
- Buy of pack N: pay 300, the count +1, the abilities of number N; Add (the editor mode) the same for free.
- Warnings, never blocks: N is not count + 1; the count would exceed the level.
- The Training tab purchase of an own-professionalism class = the same code path as Buy of the next number.
- Klementin: exactly the pack 1 abilities, training 1000 / 0.
- D-C3: an active is a panel button whose hover shows the live numbers (Stabil'naya magiya: (level + 1) / 2).
Run: python Wp_claude/tests/model/test_pkg49b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import views  # noqa: E402
from wp.catalog import packs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg49b")
PROF = {"volsh_prof_spells", "volsh_prof_science", "volsh_prof_field_control", "volsh_tower"}


def wizard(level):
    return ck.at(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, level=level)


def held(ch):
    return sorted(f.fid for f in ch.feats if f.fid in PROF)


def warns(r):
    return sorted(w for w in r.info.get("warnings", ()) if str(w[0]).startswith("prof_"))


def _packs():
    ch = wizard(3)
    t0 = ch.training
    r1 = dispatch(ch, "pack_buy", **packs.shipped_params("volsh_prof_1"))
    r3 = dispatch(r1.state, "pack_buy", **packs.shipped_params("volsh_prof_3"))       # skips number 2
    r2 = dispatch(r3.state, "pack_add", **packs.shipped_params("volsh_prof_2"))       # the editor Add: free
    return ((r1.state.professionalism, t0 - r1.state.training, held(r1.state), warns(r1)),
            (r3.state.professionalism, r1.state.training - r3.state.training, held(r3.state), warns(r3)),
            (r2.state.professionalism, r3.state.training - r2.state.training, held(r2.state), warns(r2)))


# level 3: pack 1 -> count 1, 300 paid, the 3 abilities, no warning; pack 3 next -> count 2, 300, no new ability,
# warning "number 3, expected 2"; pack 2 added free -> count 3, 0 paid, + the tower, warning "number 2, expected 3"
S.case("prof-packs", "packs 1 / 3 / 2: count 1 / 2 / 3, price 300 / 300 / 0 (Add), abilities, number warnings",
       ((1, 300, ["volsh_prof_field_control", "volsh_prof_science", "volsh_prof_spells"], []),
        (2, 300, ["volsh_prof_field_control", "volsh_prof_science", "volsh_prof_spells"], [("prof_number", 3, 2)]),
        (3, 0, ["volsh_prof_field_control", "volsh_prof_science", "volsh_prof_spells", "volsh_tower"],
         [("prof_number", 2, 3)])))(_packs)


def _over():
    from wp.model import class_view as cv
    ch = replace(wizard(1), professionalism=1)
    r = dispatch(ch, "pack_buy", **packs.shipped_params("volsh_prof_2"))
    return r.state.professionalism, warns(r), ("prof_over_level", 2, 1) in cv.warnings(r.state)


# level 1, count 1: pack 2 is still bought (never blocked): count 2, the warning "2 over level 1" (also in the view)
S.case("prof-over-level", "level 1: the 2nd professionalism is bought with the over-level warning",
       (2, [("prof_over_level", 2, 1)], True))(_over)


def _same_path():
    ch = wizard(3)
    out = []
    for _ in range(3):
        a = dispatch(ch, "buy_professionalism")
        b = dispatch(ch, "pack_buy", **packs.shipped_params("volsh_prof_%d" % (ch.professionalism + 1)))
        same = replace(a.state, log=(), log_seq=0) == replace(b.state, log=(), log_seq=0)
        out.append((same, a.state.professionalism, ch.training - a.state.training))
        ch = a.state
    return tuple(out)


# the Training tab purchase = Buy of the next number: the same character (but the journal line), count 1 / 2 / 3,
# 300 each
S.case("training-same-path", "buy_professionalism == pack_buy of the next number, three times",
       ((True, 1, 300), (True, 2, 300), (True, 3, 300)))(_same_path)


def _koldun():
    ch = ck.at(ck.pack(ck.hero(stats={"cha": 14}), "koldun_1").state, level=2)
    dc0 = ck.number(ch, "prof_dc")
    one = dispatch(ch, "buy_professionalism").state
    two = dispatch(one, "buy_professionalism").state
    entry = {p: packs.shipped_params(p)["pack"]["reminder"] for p in ("koldun_prof_1", "koldun_prof_2")}
    notes = [n.text for n in two.trigger_notes]
    return (ck.number(one, "prof_dc") - dc0, ck.number(two, "prof_dc") - dc0, ck.number(two, "prof_circle_up"),
            notes == [entry["koldun_prof_1"], entry["koldun_prof_2"]], ch.training - two.training)


# Koldun: odd -> DC +1 (count 1: +1; count 2: still +1), even -> a circle above (count 2: 1); the two reminders in
# order; 600 paid
S.case("koldun-prof", "Koldun: DC +1 / +1, circle up 1 at count 2, the reminders 1 and 2, 600 paid",
       (1, 1, 1, True, 600))(_koldun)


def _clementine():
    clem = cio.load(os.path.join(HERE, "..", "characters", "clementine.json"))
    import make_clementine as mk
    _ch, steps = mk.build()
    return held(clem), clem.professionalism, sum(c for _g, _w, c in steps), clem.training


# owner: Klementin has exactly the professionalism 1 abilities (no tower), professionalism 1, 1000 spent, 0 left
S.case("clementine", "Klementin: pack 1 abilities only, professionalism 1, training 1000 / 0",
       (["volsh_prof_field_control", "volsh_prof_science", "volsh_prof_spells"], 1, 1000, 0))(_clementine)


def _hover():
    ch = ck.at(ck.packed(wizard(5), "volsh_bond_book"), overload=3)
    rows = {(r[0], r[1]): r for r in views.statuses(ch)["actives"]}
    row = rows[("volsh_bond_book_2", "stable")]
    return row[4]["numbers"][0][1], row[4]["charges"], row[4]["refused"]


# D-C3: the Stabil'naya magiya button hover: "KS i popadanie ... ravnye svoemu urovnyu popolam, okruglennomu vverh":
# level 5 -> 3; charges 1 of 1; can be pressed
S.case("hover", "Stabil'naya magiya hover: (5 + 1) / 2 = 3, charges (1, 1), no refusal", (3, (1, 1), ""))(_hover)


def _secret():
    ch = ck.at(ck.taken(ck.pack(ck.hero(stats={"int": 10}), "otstupnik_1").state, "otst_destab"), level=5)
    ch = dispatch(ch, "gain_pool", pid="unstable", amount="3").state
    row = {(r[0], r[1]): r[4] for r in views.statuses(ch)["actives"]}[("otst_destab", "pay")]
    used = dispatch(ch, "use_active", fid="otst_destab", aid="pay").state
    short = {(r[0], r[1]): r[4] for r in views.statuses(used)["actives"]}[("otst_destab", "pay")]
    return row["numbers"][0][1], row["charges"], row["refused"], ck.pool(used, "unstable")[0], short["refused"]


# audit A50 (D-C3): an Otstupnik secret that spends unstable energy is an active: level 5, Int 10: the pool max
# 5 + 0 = 5, 3 gained; Destabilizaciya hover: the weapon bonus 1 + (5 - 1) / 4 = 2, energy 3 / 5; pressed: -2 -> 1;
# then the hover shows the refusal (2 needed, 1 left)
S.case("secret-active", "Destabilizaciya: hover bonus 2, energy (3, 5); pressed -> 1; then refused",
       (2, (3, 5), "", 1, "not_enough_need_have"))(_secret)

if __name__ == "__main__":
    sys.exit(S.run())
