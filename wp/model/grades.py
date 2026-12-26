"""The armor and shield grade that works (package 87A2; RULES/training.md): the higher of the bought one and the one a
record of the character gives (Feat.grants, data of the entry: {"armor": "light"}). The bought field is never changed: the
record gone = its gift gone. THE place everything reads a grade from (parry, penalties, prices, the shown rows)."""
from wp.core import training as tr
from wp.model import stance_view as stv
from wp.model import template as tpl
from wp.rules_data import rules as rd

ARMOR, SHIELD = "armor", "shield"
FREE_ITEM = "free_item"
WEAPON = "weapon"                      # a level of one weapon the player chooses (Feat.choice = its iid): a formula
FIELD = {ARMOR: "armor_grade", SHIELD: "shield_grade"}
GRADES = {ARMOR: tr.ARMOR_GRADES, SHIELD: tr.SHIELD_GRADES}
WEARS = "wears_le:"                    # the condition "the worn armor is of this grade or lighter"
ARMOR_RANK = rd.ref("proficiency.armor_rank")
ARMOR_NEED = rd.ref("proficiency.armor_need")


def bought(ch, what):
    return getattr(ch, FIELD[what]) or GRADES[what][0]


def given(ch, what):
    """(the highest grade a record gives, the name of that record) or (the lowest grade, "")."""
    ladder, best, name = GRADES[what], 0, ""
    for f in ch.feats:
        for key, grade in f.grants:
            if key == what and grade in ladder and ladder.index(grade) > best and stv.reached(ch, f):
                best, name = ladder.index(grade), f.title or f.fid
    more, giver_ = tpl.grade_steps(ch, what)               # package 88: one step above what there is
    if more:
        best, name = min(len(ladder) - 1, max(best, ladder.index(bought(ch, what))) + more), giver_
    return ladder[best], name


def weapon_level(ch, iid, own=0):
    """The level of mastery with this very weapon: what is trained (own) and what a record gives ("the wizard masters his
    focus"), by the one rule of gifts (model/group_gift.py)."""
    from wp.core import weapons as wpn
    from wp.model import class_view as cv
    from wp.model import group_gift as gg
    best = own
    for f in ch.feats:
        for key, formula in f.grants:
            if key == WEAPON and iid and f.choice == iid and stv.reached(ch, f):
                best = max(best, gg.growing(own, f.choice_was, cv.formula_value(ch, formula)))
    return min(best, wpn.MAX_LEVEL)


def free_item(ch, iid):
    """The one thing an ability lets the character use for nothing (package 87C: Feat.grants "free_item", the chosen thing)."""
    return bool(iid) and any(key == FREE_ITEM and f.choice == iid and stv.reached(ch, f) for f in ch.feats for key, _v in f.grants)


def grade(ch, what):
    mine, gift = bought(ch, what), given(ch, what)[0]
    return max(mine, gift, key=GRADES[what].index)


def armor(ch):
    return grade(ch, ARMOR)


def shield(ch):
    return grade(ch, SHIELD)


def giver(ch, what):
    """The name of the record the working grade comes from; "" = it is bought."""
    got, name = given(ch, what)
    return name if GRADES[what].index(got) > GRADES[what].index(bought(ch, what)) else ""


def wears_le(ch, name):
    """Is every worn armor of this grade or lighter (none worn = yes)? An unknown grade is never true."""
    from wp.model import item_view as iv
    if name not in GRADES[ARMOR]:
        return False
    worn = [it for it in iv._equipped(ch) if iv.is_armor(it)]
    return all(ARMOR_NEED.get(it.armor_type, 1) <= ARMOR_RANK[name] for it in worn)
