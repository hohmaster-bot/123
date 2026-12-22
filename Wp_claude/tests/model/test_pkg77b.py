"""Package 77 B (the bugs the check found, without the window): the first hit die follows the class (RULES/progression.md "Max HP"), a
weapon in the hands without a record has an attack (RULES/combat.md "Attack records"), no list of a form shows an id, the choice group
of an own class ability is a text, the signs that a Ctrl+Alt key takes away. By hand from the rules.
Run: python Wp_claude/tests/model/test_pkg77b.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import effect_targets as et  # noqa: E402
from wp.app import form_enums, form_words, forms  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import AttackRecord, Character, Item  # noqa: E402

S = Suite("test_pkg77b")
TMP = tempfile.TemporaryDirectory()


def tr(key, **kw):
    return i18n.t(key, "ru", **kw)


def session():
    s = Session(os.path.join(TMP.name, "characters"), os.path.join(TMP.name, "settings"))
    s.new("one%d" % len(s.list_characters()))
    return s


def take(ch, cid):
    from wp.catalog import store as cs
    s = session()
    e = next(e for e, _l in cs.merged(s.catalog("classes")) if e["id"] == cid)
    return dispatch(ch, "catalog_add", kind="classes", entry=e).state


# ------------------------------------------------------------ the first hit die
@S.case("die", "a new character (d8, HP 8/8) takes the wizard (d4): HP 4/4; the roll typed by hand (5) stays; HP 3 of 8 stay 3; "
        "one undo step (one command)", ((4, 4, (4,)), (5, 5, (5,)), (3, 4)))
def _():
    ch = Character()
    a = take(ch, "volshebnik")
    b = take(replace(ch, hp_rolls=(5,), hp_current=5), "volshebnik")
    c = take(replace(ch, hp_current=3), "volshebnik")
    return (a.hp_current, dv.hp_max(a), a.hp_rolls), (b.hp_current, dv.hp_max(b), b.hp_rolls), (c.hp_current, dv.hp_max(c))


# ------------------------------------------------------------ the attack of a weapon without a record
def armed(*items, **kw):
    return replace(ck.hero(stats={"str": 16}), items=items, **kw)


SWORD = Item("sword", "Sword", kind="weapon", hands=1, groups=("long_swords", "heavy_blades"), damage_medium="1d8", in_hands=True)
POLE = replace(SWORD, iid="pole", hands=2, )


def shown(ch):
    return [(r.rid, r.group, r.grip) for r in rec.visible(ch) if r.item != "unarmed"]


@S.case("weapon", "a sword in the hand: one attack, its first group, one hand; a pole: two hands; a sword in the bag: none; a sword with "
        "a record of its own: only that one; nothing is stored", ([("weapon:sword", "long_swords", "one")], [("weapon:pole", "long_swords", "two")],
                                                                [], [("r1", "heavy_blades", "one")], ()))
def _():
    ch = armed(SWORD)
    own = replace(ch, attacks=(AttackRecord("r1", item="sword", group="heavy_blades"),))
    return shown(ch), shown(armed(POLE)), shown(armed(replace(SWORD, in_hands=False))), shown(own), ch.attacks


@S.case("weapon-number", "Str 16: +3 to hit, +3 to damage; with two hands 3 x 1.5 = 4", ((3, 3), (3, 4)))
def _():
    from wp.app import attack_rows as ar

    def nums(ch, iid):
        r = next(ar.attack_row(ch, a) for a in av.all_attacks(ch) if a.record == "weapon:" + iid)
        return r["to_hit"], r["damage"]
    return nums(armed(SWORD), "sword"), nums(armed(POLE), "pole")


# ------------------------------------------------------------ words, not ids
def forms_of(s):
    return ["catalog:" + k for k in ("items", "weapons", "spells", "statuses", "feats", "class_abilities", "race_abilities", "classes", "packs")]


@S.case("words", "every choice of every form of the catalog has a Russian name (no English id)", [])
def _():
    s, bad = session(), []
    for form in forms_of(s):
        for f in forms.fields(s, form, ""):
            cols = f.columns or () if f.kind == forms.TABLE else (f,)
            sub = f.table.get("enums", f.key) if f.kind == forms.TABLE else form
            for c in cols:
                if c.key in ("entry", "resource", "aftermath", "on_use_status", "target"):      # named by the window itself: ui/test_p77b
                    continue
                for v in c.choices or ():
                    word = form_words.word(s, tr, sub, c.key, v) if v else ""
                    if word and word == v and not v.isdigit():
                        bad.append((form, c.key, v))
    return bad


@S.case("targets", "the list of an effect: six abilities first; a skill, a resistance, a way to move by their names; the words give the id back",
        (["stat:str", "stat:dex", "stat:con", "stat:int", "stat:wis", "stat:cha"], True, True, "save:will", "typed"))
def _():
    s = session()
    offers = et.offers(s, tr)
    ids = [i for i, _w in offers]
    return (ids[:6], {"resist:fire", "move:fly", "check:str"} <= set(ids) and any(i.startswith("skill:") for i in ids),
            not [w for i, w in offers if w == i], et.id_of(offers, et.words_of(offers, "save:will")), et.id_of(offers, " typed "))


@S.case("group", "the choice group of a class ability is a text of the player; the weapon group of an attack stays a list", (None, True))
def _():
    s = session()
    f = next(x for x in forms.fields(s, "catalog:class_abilities", "") if x.key == "group")
    return f.choices, "basic_simple" in forms.choices(s, "group", "attacks")


@S.case("pack", "what a pack holds is picked by name: every ability of a race and a class; an unknown kind stays as typed", (True, True, "x:y"))
def _():
    s = session()
    got = form_enums.of(s, "pack_entries")
    ref = next(x for x in got if x.startswith("race_abilities:"))
    word = form_words.word(s, tr, "entries", "entry", ref)
    return len(got) > 200, tr("catalog.kind.race_abilities") in word and ref.split(":")[1] not in word, form_words.entry_name(s, "x", "y") and "x:y"


# ------------------------------------------------------------ AltGr
class Layouts:
    """Windows with one Estonian layout: AltGr+2 = @, AltGr+7 = {, AltGr+1 = nothing."""
    SIGNS = {0x32: "@", 0x37: "{"}

    def GetKeyboardLayoutList(self, _n, _out):
        return 1

    def MapVirtualKeyExW(self, _vk, _kind, _hkl):
        return 0

    def ToUnicodeEx(self, vk, _scan, state, out, _room, _flags, _hkl):
        sign = self.SIGNS.get(vk, "") if state[0xA5] and state[0xA2] else ""
        out.value = sign
        return len(sign)


@S.case("altgr", "Ctrl+Alt+2 takes @ away, Ctrl+Alt+7 the bracket; Ctrl+Alt+1, Ctrl+Shift+2, F2 take nothing; no shipped key of a cell is Ctrl+Alt",
        (["@", "{", "", "", ""], []))
def _():
    from wp.settings import keys as ks
    from wp.settings import store as st
    from wp.ui import overlay_win as ow
    keys = st.default_of(ks.SETTING)
    return ([ow.altgr(Layouts(), k) for k in ("Ctrl+Alt+2", "Ctrl+Alt+7", "Ctrl+Alt+1", "Ctrl+Shift+2", "F2")],
            [a for a, k in keys.items() if a.startswith(ks.CELL) and "Alt" in k])


if __name__ == "__main__":
    code = S.run()
    TMP.cleanup()
    sys.exit(code)
