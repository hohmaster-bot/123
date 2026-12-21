"""Package 72 A, C, D (owner 2026-12-17, RULES/buffs.md "Filters and colours", "How a status starts", "When a status ends").
Numbers by hand from the package text:
- A: the kind of a status by its source: class / race / item / spell / quirk / feat / stance / own ability / injury; a
  catalog status says it ("basic" for Flanked); made by the player -> own; only the kinds present are offered.
- C: "apply to myself": Doom (a debuff row) gives Shaken with its real effects (attack -2, save -2, skill -2); a spell
  without a status block gives a plain status with its name; a cast starts the buffs only.
- D: 3 rounds -> gone after the 3rd tick; each end button ends its own statuses, the long rest also those until a short
  rest (Q502, package 74); nothing chosen = by hand; by hand
  survives every button; a running status that gets 4 rounds has 4 left; removed by hand -> off, undo -> back.
Run: python Wp_claude/tests/model/test_pkg72a.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import spell_self, status_add, status_end, status_list as sl  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.effects import Effect, OneShot, Status  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import status_kinds as sk  # noqa: E402
from wp.model.character import Character, Feat, Item  # noqa: E402

S = Suite("test_pkg72a")
TMP = tempfile.mkdtemp(prefix="wp_p72a_")
SHIPPED = {e["id"]: e for e in cs.load_shipped("statuses").entries}
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
BUTTONS = ("end_combat", "short_rest", "long_rest")


def kind(src, ch=None, **kw):
    return sk.kind_of(ch or Character(), Status("x", sid="x", source=src, **kw))


def _kinds():
    ch = Character(feats=(Feat(fid="f", title="F"), Feat(fid="s", title="S", is_stance=True),
                          Feat(fid="o", title="O", source="own"), Feat(fid="r", title="R", source="race:elf"),
                          Feat(fid="c", title="C", source="class:wizard")),
                   items=(Item(iid="potion", name="P", on_use_status="x"),))
    return ([kind(s) for s in ("class:w", "race:r", "item:i", "spell:s", "quirk:q", "template:t", "training:t")],
            [kind("feat:" + f, ch) for f in "fsorc"], kind("", ch))


S.case("a-kinds", "72 A: the source ref names the kind; a feat by its own record (feat, stance, own ability, race, class); a "
       "status a consumable of the sheet switches on is an item one",
       (["class", "race", "item", "spells", "quirk", "template", "training"],
        ["feat", "stance", "ability", "race", "class"], "item"))(_kinds)
S.case("a-basic-own", "72 A: Flanked of the catalog = basic (also without the stored word: an old save); a status made by hand "
       "or of the player's own catalog = own", ("basic", "basic", "own", "own", "spells"))(
    lambda: (kind("catalog:flanked", source_kind="basic"), kind("catalog:flanked"), kind(""), kind("catalog:mine"),
             kind("catalog:haste")))
S.case("a-basic-list", "72 A: the basic conditions the catalog has (package 74 D added the other eighteen of PF1e)",
       ["bleeding", "blinded", "confused", "cowering", "dazed", "dazzled", "deafened", "disabled", "energy_drained",
        "entangled", "exhausted", "fascinated", "fatigued", "flanked", "flat_footed", "frightened", "grappled",
        "helpless", "incorporeal", "invisible", "nauseated", "panicked", "paralyzed", "petrified", "pinned", "prone",
        "shaken", "sickened", "staggered", "stunned", "unconscious"])(
    lambda: sorted(i for i, e in SHIPPED.items() if sk.entry_kind(e) == "basic"))
S.case("a-all-say", "72 A: every shipped status says where it comes from", [])(
    lambda: [i for i, e in SHIPPED.items() if sk.entry_kind(e) == "other"])


def items(*kinds):
    return [sl.Item(k + str(i), k, k, sl.STATUS) for i, k in enumerate(kinds)]


S.case("a-present", "72 A: the filter offers All, the kinds that have statuses right now, then always Own and Basic",
       (("all", "class", "spells", "own", "basic"), ("all", "own", "basic")))(
    lambda: (sl.filters(items("spells", "class", "spells", "own")), sl.filters(())))
S.case("a-split", "72 A: the filter shows only its kind", (["spells0", "spells2"], ["own3"]))(
    lambda: tuple([x.key for x in sl.split(items("spells", "class", "spells", "own"), f)[0]] for f in ("spells", "own")))


# ------------------------------------------------------------------ D: how a status ends
def put(ch, name, **kw):
    return dispatch(ch, "apply_status", entry={"name": name}, source="own", **kw).state


def on(ch):
    return sorted(s.name for s in ch.statuses if s.active)


def full():
    ch = dispatch(Character(), "start_combat").state
    for name, kw in (("rounds", {"ticks": 3}), ("fight", {"end": "end_of_combat"}), ("short", {"end": "short_rest"}),
                     ("long", {"end": "long_rest"}), ("hand", {"end": "infinite"}), ("nothing", {})):
        ch = put(ch, name, **kw)
    return ch


def _rounds():
    ch, out = put(Character(), "a", ticks=3), []
    for _ in range(3):
        ch = dispatch(ch, "tick").state
        out.append(on(ch))
    return out


S.case("d-rounds", "72 D: 3 rounds: there after the 1st and the 2nd tick, gone after the 3rd", [["a"], ["a"], []])(_rounds)


def _buttons():
    ch = full()
    fight = dispatch(ch, "end_combat").state
    short, long_ = dispatch(fight, "short_rest").state, dispatch(fight, "long_rest").state
    return on(ch), on(fight), on(short), on(long_)


S.case("d-buttons", "72 D: the end of combat, the short rest and the long rest end their own (the long rest also the "
       "round ones, package 63, and those until a short rest, package 74, Q502); by hand and nothing chosen survive all", (
           ["fight", "hand", "long", "nothing", "rounds", "short"], ["hand", "long", "nothing", "rounds", "short"],
           ["hand", "long", "nothing", "rounds"], ["hand", "nothing"]))(_buttons)


def _after_long():
    """An aftermath "until the long rest" that starts BY this rest is not eaten by it."""
    after = Status("Later", sid="later", duration="long_rest", active=False)
    ch = Character(statuses=(after, Status("First", sid="first", duration="long_rest", aftermath="later")))
    return on(dispatch(ch, "long_rest").state)


S.case("d-after-long", "72 D: the aftermath of a status the long rest ended starts and stays", ["Later"])(_after_long)


def _temp():
    st = Status("Ward", sid="ward", duration="short_rest", one_shot=(OneShot("temp_hp", 5),), active=False)
    ch = dispatch(Character(statuses=(st,)), "activate_status", sid="ward").state
    return dv.temp_hp_total(ch), ch.temp_hp, dv.temp_hp_total(dispatch(ch, "remove_status", sid="ward").state)


S.case("d-temp-hp", "72 D, resources.md: the temp HP of a status with an end live with it (5), not in the button pool (0)",
       (5, 0, 0))(_temp)


def _edit():
    ch = put(Character(), "a")
    sid = ch.statuses[0].sid
    four = dispatch(ch, "edit_entry", collection="statuses", oid=sid, duration="ticks", full_ticks=4).state
    back = dispatch(four, "edit_entry", collection="statuses", oid=sid, duration="short_rest", full_ticks=0).state
    again = dispatch(back, "apply_status", entry={"name": "a"}, source="own", end="end_of_combat").state
    return [(c.statuses[0].duration, c.statuses[0].remaining, len(c.statuses), on(c)) for c in (ch, four, back, again)]


S.case("d-edit", "72 D: the end of a running status is changed: 4 rounds count from now; another end has none; put on again "
       "with another end = the same status", [("infinite", 0, 1, ["a"]), ("ticks", 4, 1, ["a"]),
                                              ("short_rest", 0, 1, ["a"]), ("end_of_combat", 0, 1, ["a"])])(_edit)


def parsed(raw):
    try:
        return status_end.parse(raw)
    except status_end.EndError:
        return "refused"


S.case("d-field", "72 D: one field: a number of rounds or a picked end; nothing = by hand; 0, -1 and words are refused",
       [("ticks", 5), ("infinite", 0), ("short_rest", 0), "refused", "refused", "refused"])(
    lambda: [parsed(x) for x in ("5", "", "short_rest", "0", "-1", "soon")])


def _unknown():
    try:
        put(Character(), "a", end="never")
    except CommandError as e:
        return e.reason


S.case("d-unknown", "72 D: an unknown end is refused", "status_end_unknown")(_unknown)


# ------------------------------------------------------------------ C: spells, own ones, old saves
def _doom():
    (entry, source), = spell_self.statuses(SPELLS["doom"])
    ch = dispatch(Character(), "apply_status", entry=entry, source=source, ticks=5).state
    st = ch.statuses[0]
    return st.active, st.remaining, sorted((e.target, e.value) for e in st.effects), sk.kind_of(ch, st)


S.case("c-to-self", "72 C: Doom on the character: Shaken for real, 5 rounds, a spell status",
       (True, 5, [("attack", -2), ("save", -2), ("skill", -2)], "spells"))(_doom)


def _plain():
    e = next(e for e in SPELLS.values() if not e.get("status_block"))
    got = spell_self.statuses(e)
    ch = dispatch(Character(), "apply_status", entry=got[0][0], source=got[0][1], ticks=4).state
    return len(got), ch.statuses[0].name == e["name"], ch.statuses[0].effects, ch.statuses[0].remaining


S.case("c-plain", "72 C: a spell without a status block: one plain status with its name and N rounds", (1, True, (), 4))(_plain)


def _long():
    (entry, source), = spell_self.statuses(SPELLS["doom"])
    st = dispatch(Character(), "apply_status", entry=entry, source=source, ticks=30).state.statuses[0]
    return st.duration, st.nominal_rounds


S.case("c-long", "package 58 kept: a spell status of more than 20 rounds is until ended, the hover keeps the 30",
       ("infinite", 30))(_long)


def _own_twice():
    ch = Character()
    for v in (1, 2):
        e = status_add.own_entry("Mine", [status_add.effect({"target": "ac", "value": v, "btype": "dodge"})])
        ch = dispatch(ch, "apply_status", entry=e, source=status_add.own_ref(ch, "Mine")).state
    return [(s.name, s.effects[0].value, sk.kind_of(ch, s), s.duration) for s in ch.statuses]


S.case("c-own-twice", "72 C: two own statuses of one name are two statuses, both by hand",
       [("Mine", 1, "own", "infinite"), ("Mine", 2, "own", "infinite")])(_own_twice)


def _old_saves():
    out = []
    for name in ("clementine_before_68", "clementine"):
        d = os.path.join(TMP, name)
        os.makedirs(d)
        shutil.copy(os.path.join(HERE, "..", "characters", name + ".json"), d)
        s = Session(d, os.path.join(d, "settings"))
        s.open(name)
        out.append([i.kind for i in sl.items(s) if i.what == sl.STATUS])
        s.close()
    return out


S.case("c-old-saves", "old saves open: the five statuses of Clementine under Race and Class",
       [["race", "race", "class", "class", "class"]] * 2)(_old_saves)

if __name__ == "__main__":
    sys.exit(S.run())
