"""What is learned with a weapon (package 102, A12 [OWNER 30 Dec]): three short questions of the row "Weapon" of the training: my own weapon by its
name / a kind of weapon / a whole group or style; then which one; then, when it stands in several groups, in which style. Qt-free; the prices are dry
runs of the commands; the rules: RULES/weapons.md, model/mastery.py."""
from wp.app import mastery_data as md
from wp.app import purchases as pu
from wp.model import items as itm
from wp.model import mastery as mst
from wp.rules_data import rules as rd

NAMED, KIND, GROUP = "named", "kind", "group"
SCALES = (NAMED, KIND, GROUP)
GRADE, BASICS = "buy_weapon_grade", "buy_combat_basics"


def scale_of(ch, wid):
    if not wid:
        return ""
    if mst.way_key(wid).startswith(mst.KIND):
        return KIND
    return NAMED if mst.is_named(wid) or wid == mst.UNARMED_NODE else GROUP


def base_prices(ch):
    """{scale: (a grade, the basics)} of a group of difficulty 1 with nothing learned: the words of the first question."""
    from wp.core import weapons as wpn
    with rd.using(ch):
        x = sum(1 for e in ch.weapons if mst.level(ch, e.weapon.name) >= wpn.EXPERT_LEVEL)
        grade = wpn.GRADE_COST_BASE + wpn.GRADE_COST_PER_EXPERT * x
        return {s: (grade * n, wpn.basics_cost(n)) for n, s in enumerate(SCALES, 1)}


def things(session, scale):
    """((key, its name, (group, ...)), ...) for the second question; a whole group has no third one."""
    ch = session.character
    if scale == NAMED:
        out = [(mst.FIST, md.way_title(session, mst.way_id(mst.FIST, mst.CONTACT)), md.fist_ways(session))]
        for it in ch.items:
            if mst.can_be_named(it) and not itm.unarmed(it):
                own = tuple(g for g in mst.groups(ch, it) if g != mst.BASIC_GROUP)
                more = tuple(g for k in mst.kinds_of(it) for g in md.kind_ways(session).get(k, ("", ()))[1])
                out.append((mst.named_id(it.iid), it.name, tuple(dict.fromkeys(own + more))))
        return tuple(x for x in out if x[2])
    if scale == KIND:
        return tuple(sorted(((mst.KIND + k, name, ways) for k, (name, ways) in md.kind_ways(session).items()), key=lambda x: x[1].casefold()))
    return tuple((wid, md.group_name(session, wid), ()) for wid in md.targets(session)
                 if not mst.is_named(wid) and wid not in (mst.UNARMED_NODE, mst.BASIC_GROUP))


def ways(session, key, groups):
    """((the node, the name of the group, the level now, the price of a grade, of the basics), ...) for the third question."""
    ch = session.character
    out = []
    for gid in groups:
        wid = mst.way_id(key, gid)
        out.append((wid, md.group_name(session, gid), mst.level(ch, wid) if mst.node(ch, wid) is not None else 0, price(session, GRADE, wid), price(session, BASICS, wid)))
    return tuple(out)


def price(session, command, wid):
    return pu.price_of(session.character, command, md.node_params(session, wid))


def name_of(session, wid):
    return md.group_name(session, wid)
