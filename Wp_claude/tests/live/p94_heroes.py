"""Package 94: the fullest heroes for the new main screen: a Rejndzher of level 6 with his animal, two summoned creatures and six
statuses, a wizard with twenty spells, a scout. build(id) -> the character (the ids of the packages before work too). ASCII only."""
import p92_heroes
import p93_heroes as p93
import test_p88c as c

HEROES = ("full_ranger", "wizard20", "scout")
STATUSES = 6


def _do(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)
    return r


def full_ranger():
    d = c.draft("reindzher", 6, training=6000, scores=dict(str=16, dex=16, con=14, int=12, wis=16), rules="ranniag")
    s = c.played(d)
    for w in ("rn_longbow", "rn_longsword"):
        p93.take(s, "weapons", w)
        if w == "rn_longbow":
            _do(s, "equip_hands", iid=s.character.items[-1].iid)
    for g in ("rn_heavy_blades", "rn_bows"):
        p93.take(s, "weapon_groups", g)
        for _i in range(3):
            s.dispatch("buy_weapon_grade", wid=g)
    p93.take(s, "armor_shields", "leather")
    _do(s, "summon_from_template", entry=p93.entry("summon_templates", "sample_wolf"), bond="reind_bond")
    for t in ("sample_elemental", "sample_wolf"):
        _do(s, "summon_from_template", entry=p93.entry("summon_templates", t))
    have = {x.sid for x in s.character.statuses if x.active}
    from wp.catalog import store
    for e in store.load_shipped("statuses").entries:
        if len({x.sid for x in s.character.statuses if x.active} - have) >= STATUSES:
            break
        s.dispatch("catalog_add", kind="statuses", entry=e)
        s.dispatch("activate_status", sid=s.character.statuses[-1].sid)
    _do(s, "add_experience", amount=1500)
    _do(s, "edit_sheet", training=3000)
    return s.character


def wizard20():
    from wp.catalog import store
    d = c.draft("volshebnik", 6, training=9000, scores=dict(str=10, dex=14, con=14, int=18), rules="classic")
    s = c.played(d)
    for e in store.load_shipped("spells").entries:
        if len(s.character.spells) >= 20:
            break
        s.dispatch("catalog_add", kind="spells", entry=e)
    assert len(s.character.spells) >= 20
    return s.character


def build(hid):
    own = {"full_ranger": full_ranger, "wizard20": wizard20}.get(hid)
    if own is not None:
        return own()
    return (p93 if hid in p93.HEROES else p92_heroes).build(hid)
