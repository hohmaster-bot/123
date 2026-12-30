"""Weapon mastery for the window (package 78; RULES/weapons.md "Training any group", "Ways of use"). Qt-free.

group_name(session, wid) - the name of a node, never an id: the item of a named weapon, else the catalog entry, else
    the stored title, else "Unknown group".
node_params(session, wid) - the parameters of a training command: {"wid", "entry", "parents"} (the catalog entry of a
    group that may not be on the sheet yet and of its ancestors: commands do not read catalogs).
targets(session) - every node that can be trained, in this order: the sheet, the other catalog groups, the weapons.
rows(session) - the lines of the Training tab.
"""
from wp.catalog import catalog_view as cv
from wp.catalog import store as cs
from wp.i18n import i18n
from wp.core import weapons as wpn
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import records as rec

GROUPS = "weapon_groups"
NL = "\n"


def lang_of(session):
    return session.setting("language") if session is not None else i18n.BASE


def entry(session, gid):
    """The catalog entry of a weapon group as a plain dict, or None."""
    for e, _layer in cs.merged(session.catalog(GROUPS)):
        if e["id"] == gid:
            return dict(e, parents=list(e.get("parents", ())))
    return None


def _card_node(session, gid):
    """The own node of a weapon card (the unarmed combat branch is not in the group list)."""
    for e, _layer in cs.merged(session.catalog("weapons")):
        n = e.get("node")
        if n and n.get("id") == gid:
            return n
    return None


def group_name(session, wid, lang=""):
    lang = lang or lang_of(session)
    ch = session.character
    if mst.way_group(wid):                               # package 102, A12: "Fists in Me liquescit"
        return i18n.t("mastery.in_way", lang, name=way_title(session, wid, lang), way=group_name(session, mst.way_group(wid), lang))
    if mst.is_named(wid):
        name = mst.stored_title(ch, wid) if ch is not None else ""
    else:
        e = entry(session, wid) or _card_node(session, wid)
        name = cv.display_name(e, lang) if e else (mst.stored_title(ch, wid) if ch is not None else "")
    return name or i18n.t("mastery.unknown_group", lang)


def way_title(session, wid, lang=""):
    """What is learned by a way node, without its group: the thing, its kind, the bare hand."""
    lang, key, ch = lang or lang_of(session), mst.way_key(wid), session.character
    if key == mst.FIST:
        return i18n.t("mastery.fists", lang)
    if key.startswith(mst.KIND):
        kid = key[len(mst.KIND):]
        found = [e for e in kinds(session) if kind_id(e) == kid]
        if found:
            return cv.display_name(next((e for e in found if e["id"] == kid), found[0]), lang)
    return (mst.stored_title(ch, wid) if ch is not None else "") or i18n.t("mastery.unknown_group", lang)


def kind_id(e):
    """The kind a weapon of the catalog is: what it counts as, else itself."""
    return str(e.get("wkind") or e["id"])


def kinds(session):
    """The weapons of the catalog, those of this rule set first."""
    from wp.app import module_view as mv
    every = [e for e, _l in cs.merged(session.catalog("weapons")) if not e.get("sample")]
    mine = {e["id"] for e in mv.listed(session, every, "weapons")}
    return sorted(every, key=lambda e: e["id"] not in mine)


def fist_ways(session):
    """The groups the bare hand is learned in: Contact and every style that fights with it, on the sheet or not."""
    from wp.app import module_view as mv
    found = [e["id"] for e in mv.listed(session, [e for e, _l in cs.merged(session.catalog(GROUPS))], GROUPS) if e.get("unarmed")]
    return tuple(dict.fromkeys(mst.fist_groups(session.character) + tuple(found)))


def kind_ways(session):
    """{kind: (its name, (group, ...))} of every weapon that can be learned as a kind: its own groups and the styles whose list names it."""
    from wp.app import module_view as mv
    ch, lang, out = session.character, lang_of(session), {}
    groups = {e["id"]: e for e in mv.listed(session, [e for e, _l in cs.merged(session.catalog(GROUPS))], GROUPS)}
    arms = {}
    for gid, e in groups.items():
        for a in e.get("arms") or ():
            arms.setdefault(str(a.get("kind")), []).append(gid)
    for n in ch.weapons:
        for a in n.arms:
            if not mst.is_named(n.gid) and n.works_in(ch):
                arms.setdefault(str(a[0]), []).append(n.gid)
    for e in mv.listed(session, [e for e, _l in cs.merged(session.catalog("weapons"))], "weapons"):
        kid = kind_id(e)
        own = [g for g in e.get("groups", ()) if g in groups or mst.node(ch, g) is not None] + arms.get(kid, []) + arms.get(e["id"], [])
        own = [g for g in dict.fromkeys(own) if not (groups.get(g) or {}).get("basic") and g != mst.BASIC_GROUP]
        if not own or mst.UNARMED_NODE in (e["id"], kid) or e.get("sample") or e.get("kind") == "ammo":
            continue
        name, had = out.get(kid, (cv.display_name(e, lang), ()))
        out[kid] = (name, tuple(dict.fromkeys(had + tuple(own))))
    return out


def way_name(session, row):
    """The style in brackets after the name of an attack; "" = none, or the thing is called as its style (package 87B: the
    line said "Dagger (Dagger)")."""
    name = group_name(session, mst.way_group(row["way"]) or row["way"]) if row.get("way") else ""
    return "" if name.casefold() == str(row.get("name") or "").casefold() else name


def item_group_entries(session, gids):
    """The catalog entries of the groups and of all their ancestors (the missing ones are skipped)."""
    seen, todo, out = set(), list(gids), []
    while todo:
        gid = todo.pop(0)
        if gid in seen:
            continue
        seen.add(gid)
        e = entry(session, gid)
        if e is not None:
            out.append(e)
            todo.extend(e.get("parents", ()))
    return out


def node_params(session, wid):
    ch = session.character
    out = {"wid": wid, "entry": None, "parents": []}
    if ch is None or not wid:
        return out
    if mst.way_group(wid):
        out["entry"] = {"id": wid, "name": way_title(session, wid)}
        out["parents"] = item_group_entries(session, (mst.way_group(wid),))
        return out
    if mst.is_named(wid):
        it = mst.item_of(ch, wid)
        out["parents"] = item_group_entries(session, it.groups) if it is not None else []
        return out
    e = entry(session, wid)
    if e is not None:
        out["entry"] = e
        out["parents"] = item_group_entries(session, e.get("parents", ()))
    return out


def targets(session):
    ch = session.character
    on_sheet = [e.weapon.name for e in ch.weapons if e.weapon.name != mst.UNARMED_NODE or mst.own_level(ch, e.weapon.name)]
    from wp.app import module_view as mv                  # package 86 F4: the groups of this module
    catalog = [e["id"] for e in mv.listed(session, [e for e, _l in cs.merged(session.catalog(GROUPS))], GROUPS)
               if not e.get("basic")]
    named = [mst.way_id(mst.FIST, g) for g in fist_ways(session)]        # package 102, A12: a new purchase names its one group
    named += [mst.way_id(mst.named_id(it.iid), g) for it in ch.items if mst.can_be_named(it) for g in mst.groups(ch, it) if g != mst.BASIC_GROUP]
    out = list(on_sheet)
    for wid in catalog + named:
        if wid not in out:
            out.append(wid)
    return tuple(out)


def label(session, wid, lang=""):
    lang = lang or lang_of(session)
    name = group_name(session, wid, lang)
    if mst.is_named(wid) and not mst.way_group(wid):
        name = i18n.t("mastery.named", lang, name=name)
    return name if mst.level(session.character, wid) else i18n.t("mastery.untrained", lang, name=name)


def choices(session):
    return tuple((wid, label(session, wid)) for wid in targets(session))


def level_text(level, lang):
    return i18n.t("mastery.level.%d" % level, lang)


def next_price(session, wid):
    """The training price of the next grade, or None (maximum, Basic/simple): said also when there is not enough."""
    from wp.app import purchases as pu
    return pu.price_of(session.character, "buy_weapon_grade", node_params(session, wid))


def rows(session):
    """((wid, name, level, level text, next price or None, free slots, open slots), ...) of the nodes on the sheet."""
    ch, lang = session.character, lang_of(session)
    if ch is None:
        return ()
    out = []
    for e in ch.weapons:
        wid = e.weapon.name
        name = group_name(session, wid, lang)
        if mst.is_named(wid) and not mst.way_group(wid):
            name = i18n.t("mastery.named", lang, name=name)
        elif e.style:                                          # package 79b: only the word shown
            name = i18n.t("mastery.style", lang, name=name)
        level = mst.level(ch, wid)
        out.append((wid, name, level, level_text(level, lang), next_price(session, wid),
                    len(mst.free_slots(ch, wid)), len(mst.slots(level))))
    return tuple(out)


def bonus_text(bonus, lang):
    return i18n.t("mastery.bonus." + bonus, lang)


def bonus_note(bonus, lang):
    """The hover of a bonus that changes no number (only a text or a charge), "" for the others."""
    key = "mastery.note." + bonus
    text = i18n.t(key, lang)
    return "" if text == key else text


def pick_rows(session, wid):
    """One line per open slot: (slot, the chosen bonus or "", the bonuses allowed there)."""
    ch = session.character
    n = mst.node(ch, wid)
    if n is None:
        return ()
    level = mst.level(ch, wid)
    chosen = {p.slot: p.bonus for p, base in mst.picks_of(ch, wid) if not base}
    return tuple((s, chosen.get(s, ""), mst.allowed_bonuses(ch, wid, s)) for s in mst.slots(level))


def taken_texts(session, wid):
    """{slot: "attack +1 - from the style X"} of the picks a named weapon takes from the group it continues."""
    ch, lang = session.character, lang_of(session)
    out = {}
    for p, base in mst.picks_of(ch, wid):
        if base:
            n = mst.node(ch, base)
            key = "mastery.from_style" if n is not None and n.style else "mastery.from_group"
            out[p.slot] = i18n.t(key, lang, bonus=bonus_text(p.bonus, lang), name=group_name(session, base, lang))
    return out


def node_state(session, wid):
    """(bought grades, combat basics, the highest level) of a node on the sheet (the sheet editor)."""
    from wp.core import weapons as wpn
    n = mst.node(session.character, wid)
    return n.weapon.grades, n.weapon.basics, wpn.MAX_LEVEL


USE_FIELD = "use_way"                  # the form field "use as" (not a field of Item: set_weapon_use)


def use_state(session, iid):
    """(the way kept in the record or "", the ways) of a weapon with two or more ways, else None."""
    ch = session.character
    it = next((x for x in ch.items if x.iid == iid), None) if ch is not None else None
    if it is None or not mst.can_be_named(it) and not itm.unarmed(it):
        return None
    ways = mst.ways(ch, it)
    if len(ways) <= 1:
        return None
    record = next((r for r in ch.attacks if r.item == iid), None) if itm.unarmed(it) else rec.main_record(ch, iid)
    kept = "" if record is None else mst.way_group(record.group) or record.group
    return (kept if kept in ways else ""), ways


CONTINUES_FIELD = "continues"          # the form field "continues" (command set_weapon_continues)


def continues_state(session, iid):
    """(the group kept at the thing or "", the groups) of a weapon trained by name with two or more groups, else None."""
    ch = session.character
    it = next((x for x in ch.items if x.iid == iid), None) if ch is not None else None
    if it is None or len(it.groups) <= 1 or mst.node(ch, mst.named_id(iid)) is None:
        return None
    return (it.continues if it.continues in it.groups else ""), tuple(it.groups)


def continues_texts(session, iid):
    state = continues_state(session, iid)
    if state is None:
        return {}
    lang = lang_of(session)
    out = {"": i18n.t("mastery.continues_auto", lang,
                      name=group_name(session, mst.continued(session.character, session.character.item(iid)), lang))}
    out.update({g: group_name(session, g, lang) for g in state[1]})
    return out


def use_texts(session, iid):
    """{value: shown text} of the choices of "use as"."""
    state = use_state(session, iid)
    if state is None:
        return {}
    lang = lang_of(session)
    out = {"": i18n.t("mastery.use_auto", lang)}
    ch = session.character
    it = next(x for x in ch.items if x.iid == iid)
    for w in state[1]:
        name, best = group_name(session, w, lang), mst.in_way(ch, it, w)
        if mst.is_named(w):
            out[w] = i18n.t("mastery.named", lang, name=name)
        else:                                            # package 102, A12: "Me liquescit (by name), Skilled" / "Contact, not learned"
            how = "" if best == w else i18n.t("mastery.way_kind" if best.startswith(mst.KIND) else "mastery.way_named", lang)
            n = mst.level(ch, best)
            out[w] = "%s%s \u00b7 %s" % (name, how, level_text(n, lang) if n else i18n.t("mastery.not_learned", lang))
    return out


def levels(tr):
    """((level, its name), ...) of the list "Level" of the editor mode."""
    return tuple((n, tr("mastery.level.%d" % n)) for n in range(wpn.MAX_LEVEL + 1))


def own_level(session, wid):
    """(the level of a group without the gifts of talents, the part of it that comes from the basics of its parents)."""
    n, level = mst.node(session.character, wid), mst.own_level(session.character, wid)
    return level, 0 if n is None else max(0, level - n.weapon.grades)
