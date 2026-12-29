"""What a radial menu holds now (package 79 A), Qt-free: the menus of the open character and the cells of each by its source.
The cells are the cells of the quick panel (wp/app/quick_cells.py): one kind, one look, one press. Geometry of the circle:
wp/app/radial.py; the commands on the menus: wp/settings/radial_menus.py; the keys: wp/app/key_table.py."""
from wp.app import creation_rows
from wp.app import creature_cells as cc
from wp.app import creature_view as cv
from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial_ways as rw
from wp.app import skill_rows as sr
from wp.app import standard_rows as sdr
from wp.app.spell_reach import short_names
from wp.settings import radial_menus as _menus
from wp.settings.radial_menus import LATE_KEYS, LIST, PAGE_ITEMS, SHIPPED_IDS, SOURCES, TIMES, repeats  # noqa: F401


SKILLS, CREATURE = "skills", "creature"  # package 96.2


def menus(session):
    return _menus.kept(session.profile(_menus.MODE))


def menu(session, mid):
    return next((m for m in menus(session) if m["id"] == mid), None)


def _strip(session):
    """The creatures in the order of the strip."""
    return [b for b in cv.listed(session) if b["head"]["active"] or b["head"]["tier"] == cv.COMPANION] if session.character is not None else []


def beast_of(session, m):
    """The creature of the wheel `m` (package 96.2): the first, second, third of the strip, as its "place" says; None = nobody stands there."""
    found = _strip(session)
    n = int(m.get("place") or 1)
    return found[n - 1] if 0 < n <= len(found) else None


def menu_name(tr, m, session=None):
    """session given = the wheel of a creature is called by its name."""
    if m["name"]:
        return m["name"]
    beast = beast_of(session, m) if session is not None and m["source"] == CREATURE else None
    if beast is not None:
        found = [b["head"]["name"] for b in _strip(session)]
        return short_names(found)[found.index(beast["head"]["name"])]
    return tr("menu.name." + m["id"]) if m["id"] in SHIPPED_IDS else tr("menu.unnamed")


def _cell(kind, oid, name):
    return {"kind": kind, "id": oid, "name": name}


def items(session, tr, m, lite=True, tabs=()):
    """The cells of the menu `m` of this moment; lite = False: the full window, where the pages are its tabs (package 80:
    `tabs` = the visible ones in their order)."""
    if m["source"] == LIST:
        return tuple(m["items"])          # an unknown kind is shown and not pressable (A7)
    if m["source"] == "pages" and not lite:
        return tuple(_cell(qc.PAGE, qm.TAB + t, tr("tab." + t)) for t in tabs)
    if m["source"] == "pages":
        return tuple(_cell(qc.PAGE, p["id"], ld.page_name(tr, p)) for p in ld.pages(session))
    if m["source"] == "attacks":          # package 83 F1: what one is armed with; its ways are on the outer ring
        return tuple(_cell(qc.ATTACK, *r) for r in qm.numbered(tr, [(r["id"], qm.attack_name(tr, r)) for r in rw.armed_attacks(session)]))
    if m["source"] == "spells":
        return tuple(_cell(qc.SPELL, s.spid, s.name) for s in known_spells(session))
    if m["source"] == "stances":
        return tuple(_cell(qc.STANCE, s.fid, s.title) for s in qm.stances(session))
    if m["source"] == SKILLS:
        return skill_items(session, tr)
    if m["source"] == CREATURE:
        beast = beast_of(session, m)
        return () if beast is None else (_cell(qc.CREATURE, cc.cell_id(cc.OPEN, beast["head"]["id"]), beast["head"]["name"]),)
    if m["source"] not in SOURCES:            # a source of a newer version: nothing is offered (A7)
        return ()
    return maneuver_items(session, tr)


def skill_items(session, tr):
    """The skills of the page "Mine", then the six characteristics (package 96.2)."""
    if session.character is None:
        return ()
    mine, _rest = sr.mine(session, lambda sid: creation_rows.skill_name(tr, sid))
    return (tuple(_cell(qc.SKILL, r.sid, r.name) for r in mine)
            + tuple(_cell(qc.BONUS, "ability:" + a, tr("stat." + a)) for a, _n in sr.stats(session)))


def maneuver_items(session, tr):
    """The own maneuvers of no weapon group that roll the CMB or nothing (the marked ones first), then the ten everybody has;
    what belongs to a weapon or a style is in the wheel of the attacks (package 87B)."""
    if session.character is None:
        return ()
    own = sorted((r for r in qm.maneuvers(session) if not r["weapon"]), key=lambda r: not qm.is_favorite(session, r["id"]))
    return (tuple(_cell(qc.MANEUVER, r["id"], r["name"]) for r in own)
            + tuple(_cell(qc.STANDARD, r["id"], r["name"]) for r in sdr.rows(session, tr)))


def missing(rows):
    """The shipped menus the list has not (package 81)."""
    return _menus.missing(rows)


def known_spells(session):
    """The spells the character knows, as their menu shows them (package 81): the favourites first, then the last cast,
    then by circle."""
    ch = session.character
    if ch is None:
        return ()
    cast = {}
    for e in reversed(ch.log):
        if e.command == "cast_spell":
            cast.setdefault(dict(e.params).get("spid", ""), len(cast))
    return tuple(sorted(ch.spells, key=lambda s: ("spell:" + s.spid not in ch.favorites, cast.get(s.spid, len(ch.log)),
                                                  int(s.circle), s.name)))


def has_items(session, m):
    """Is there anything in the menu for this character? An empty one takes no key (package 81)."""
    if m["source"] == "pages":
        return True
    return bool(items(session, lambda k, **_kw: k, m))


def _charges(session, cell):
    """"2/3" for a thing with charges, else ""."""
    from wp.model import usage as us
    ch = session.character
    if cell["kind"] == qc.ITEM:
        owner = qc.item(session, cell["id"])
        kind = "item"
    elif cell["kind"] == qc.STATUS:
        owner, kind = qc.find_status(session, cell["id"]), "status"
    elif cell["kind"] == qc.ABILITY:
        owner = next((f for f in ch.feats if f.fid == cell["id"].partition(qc.ACTIVE)[0]), None)
        kind = qc.FEAT
    else:
        return ""
    got = None if owner is None else us.charges(kind, owner)
    return "" if got is None else "%s/%s" % got


def live(session, tr, cell, st):
    """The one live line of a plate: why it is unavailable, or its numbers of now."""
    kind = cell["kind"]
    if st.dim and st.why:
        return st.why
    if kind == qc.ATTACK:
        r = next((r for r in qm.attacks(session) if r["id"] == cell["id"]), None)
        return "" if r is None else "%s / %s" % (st.count, qm.damage_short(r))
    if kind == qc.MANEUVER:
        r = next((r for r in qm.maneuvers(session) if r["id"] == cell["id"]), None)
        return "" if r is None or not r["weapons"] else "%+d / %+d" % r["weapons"][0][1:3]
    if kind in (qc.CREATURE, qc.POOL):
        return st.count or ""
    if kind == qc.STANCE:
        return tr("radial.stance_on") if st.active else ""
    if kind == qc.SPELL:
        from wp.app import ui_data
        o = ui_data.cast_offer(session, spid=cell["id"])
        if o["refusal"] is None and o["circle"]:
            return tr("radial.mana", n=o["mana"])
        return tr("radial.cantrips", n=st.count) if st.count else ""       # a bare number would read as a price
    if kind == qc.STATUS:
        found = qc.find_status(session, cell["id"])
        if found is not None and found.active and st.count and found.duration == "ticks":
            return tr("radial.rounds", n=st.count)
    left = _charges(session, cell)
    return tr("radial.charges", n=left) if left else st.count
