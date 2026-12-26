"""Package 92: what the full test as a player found. Expected values by hand from the package and RULES.
Run: python Wp_claude/tests/app/test_p92.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")]
from _runner import Suite  # noqa: E402
import test_p88c as c  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402

S = Suite("test_p92")
GODBOUND = {"mekhanik", "reindzher", "skaut"}


def seen(rules, chosen="koldun"):
    s = c.draft(chosen, 1, rules=rules)
    return sorted(GODBOUND & {row[0] for row in cv.classes(s)})


@S.case("classes", "the creation offers the classes of the rule set, like the races: those of Godbound only in Godbound; the common ones everywhere",
        (["mekhanik", "reindzher", "skaut"], [], [], True))
def _():
    common = all({"koldun", "volshebnik", "otstupnik"} <= {r[0] for r in cv.classes(c.draft("koldun", 1, rules=x))} for x in ("ranniag", "classic"))
    return seen("godbound"), seen("ranniag"), seen("classic"), common


@S.case("chosen", "a class chosen before the rule set was changed stays in the list, the others of it do not come", ["skaut"])
def _():
    return seen("ranniag", "skaut")


@S.case("groups", "a set of abilities to choose from has its words in both languages, never its code (the scout's instincts read skaut_instincts)", [])
def _():
    from wp.catalog import store
    from wp.i18n import i18n
    keys = {"creation.group." + e["group"] for e in store.load_shipped("class_abilities").entries if e.get("group")}
    return sorted(k for k in keys for lang in ("ru", "en") if i18n.t(k, lang) == k)


@S.case("free", "leather without its proficiency has no armor penalty: the shop does not say 'penalty -0'; a studded one says 1", (False, True))
def _():
    from wp.app import creation_things as ct
    from wp.app import ui_data
    from wp.commands import catalog_take_cmds as take
    from wp.i18n import i18n
    s = c.draft("skaut", 1, rules="godbound")
    tr = lambda key, **kw: i18n.t(key, "ru", **kw)
    out = []
    for eid in ("gb_leather", "gb_studded_leather"):
        new = take.catalog_add(s.character, kind="armor_shields", entry=ui_data.catalog_entry(s, "armor_shields", eid)).state
        item = next(i for i in new.items if i.iid not in {x.iid for x in s.character.items})
        text = ct.warning(tr, new, item)
        out.append(any(ch.isdigit() for ch in text) and bool(text))
    return tuple(out)


if __name__ == "__main__":
    sys.exit(S.run())
