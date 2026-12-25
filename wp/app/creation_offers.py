"""The full list of a tile of the creation window (package 82 B4c): what can be added, with its price. Qt-free.

An offer = Offer(name, short, command, params()) - the parameters are read only for the offers shown; price and
refusal are dry runs of the command."""
from dataclasses import dataclass

from wp.app import creation as cr
from wp.app import creation_gifts
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import mastery_data
from wp.app import purchases as pu
from wp.app import ui_data
from wp.commands import CommandError, dispatch
from wp.model import mastery as mst
from wp.rules_data import rules as rd


@dataclass
class Offer:
    name: str
    short: str
    command: str
    params: object                     # () -> the parameters of the command
    free: bool = False                 # it is added for nothing, its price is paid later (a skill: by ranks)
    useful: bool = False               # shown first
    ask: str = ""                      # the parameter the player names (a skill family: "sub")
    given: bool = False                # only the GM gives it: not of this race or class, or without a price


def check(session, command, params):
    """(price or None, the refusal or None) of a command on the draft now."""
    ch = session.character
    try:
        dispatch(ch, command, **params)
        refusal = None
    except CommandError as e:
        refusal = e
    return pu.price_of(ch, command, params), refusal


def gift_refusal(session, command, params):
    """Why it cannot be a gift of the GM, or None (package 87B)."""
    return creation_gifts.refusal(session.character, command, params)


def _take(session, kind, eid, key="buy"):
    return lambda: ui_data.take_params(session, kind, eid)


def _weapons(tr, s):
    ch, out = s.character, []
    with rd.using(ch):
        for wid in mastery_data.targets(s):
            if mst.level(ch, wid):
                continue
            name = mastery_data.group_name(s, wid)
            out.append(Offer(name, tr("creation.short_grade"), "buy_weapon_grade",
                             lambda w=wid: mastery_data.node_params(s, w)))
            out.append(Offer(name, tr("creation.short_basics"), "buy_combat_basics",
                             lambda w=wid: mastery_data.node_params(s, w)))
    return out


def _skills(tr, s):
    have, out = {x.name for x in s.character.skills}, []
    for e in cv.entries(s, "skills"):
        if e["id"] in have:
            continue
        out.append(Offer(rows.skill_name(tr, e["id"]) if not e.get("param") else str(e.get("name") or e["id"]),
                         tr("creation.short_skill", stat=tr("stat." + e.get("stat", "int"))), "catalog_add",
                         _take(s, "skills", e["id"]), free=True, ask="sub" if e.get("param") else ""))
    return out


def _feats(tr, s):
    have, out = {f.fid for f in s.character.feats}, []
    for e in cv.listed(s, "feats"):
        if e["id"] not in have and e["id"] != cr.data()["literacy_feat"]:
            out.append(Offer(str(e.get("name") or e["id"]), rows.short(e.get("text") or e.get("description")),
                             "catalog_buy", _take(s, "feats", e["id"])))
    return out


def _abilities(tr, s):
    """The paid traits of the race, the paid abilities of the class and its professionalism."""
    out, have = [], {f.fid for f in s.character.feats}
    race, cid = s.draft["race"].get("id", ""), s.draft["class"].get("id", "")
    for kind, head, owner in (("race_abilities", "race", race), ("class_abilities", "class", cid)):
        for e in cv.listed(s, kind):
            mine = bool(owner) and e.get(head) == owner
            if e["id"] in have:
                continue
            out.append(Offer(str(e.get("name") or e["id"]), rows.short(e.get("text")), "catalog_buy", _take(s, kind, e["id"]),
                             useful=mine and bool(e.get("price")), given=not (mine and e.get("price"))))
    for e in cv.listed(s, "packs"):
        if e.get("pack_kind") == "class_prof" and e.get("class") == cid:
            out.append(Offer(str(e.get("name") or e["id"]), tr("creation.short_prof"), "pack_buy",
                             _take(s, "packs", e["id"]), useful=True))
    return out


def _magic(tr, s):
    have, out = {sp.source for sp in s.character.spells}, []
    cid = s.draft["class"].get("id", "")
    entry = ui_data.catalog_entry(s, "classes", cid) if cid else None
    words = {str(entry.get("name", "")).casefold(), str(entry.get("name_en", "")).casefold()} - {""} if entry else set()
    for e in cv.listed(s, "spells"):
        if "catalog:" + e["id"] in have:
            continue
        mine = any(w in str(c).casefold() for c in e.get("classes", ()) for w in words)
        out.append(Offer(str(e.get("name") or e["id"]), tr("creation.circle", n=e.get("circle", 0)) + " " +
                         rows.short(e.get("description"), 60), "catalog_buy", _take(s, "spells", e["id"]), useful=mine))
    out.sort(key=lambda o: (not o.useful, o.short.split(" ")[:2], o.name))
    return out


def _body(tr, s):
    from wp.model.character import ABILITIES
    out = [Offer(tr("stat." + a), tr("creation.short_ability"), "buy_ability", lambda x=a: {"name": x})
           for a in ABILITIES]
    out.append(Offer(tr("creation.hp"), tr("creation.short_hp"), "buy_hp", dict))
    out.append(Offer(tr("creation.reaction"), tr("creation.short_reaction"), "buy_reaction", dict))
    return out + _trainings(tr, s, "body")


def _trainings(tr, s, tile):
    """The catalog trainings of a tile that have no purchase command of their own."""
    out = []
    for e in cv.listed(s, "trainings"):
        if not e.get("purchase") and rows.tile_of_training(s, e["id"]) == tile:
            out.append(Offer(str(e.get("name") or e["id"]), rows.short(e.get("text")), "catalog_buy",
                             _take(s, "trainings", e["id"])))
    return out


def _history(tr, s):
    from wp.model import attention
    from wp.model import items as itm
    out = [Offer(tr("creation.base_slot"), tr("creation.short_base"), "buy_base_slot", dict)] + [
        Offer("%s: %s" % (tr("creation.attention_course"), tr("exchange." + x)), tr("creation.short_attention"),
              "buy_attention_course", lambda e=x: {"exchange": e}) for x in attention.EXCHANGES]
    for it in s.character.items:
        top = itm.top_level(it)
        if top > 0:
            out.append(Offer(tr("creation.qualification", name=it.name), "", "buy_item_qualification",
                             lambda i=it.iid, n=getattr(it, "qualification_level", 0): {"iid": i, "to_level": n + 1}))
    return out + _trainings(tr, s, "history")


BUILDERS = {"weapons": _weapons, "skills": _skills, "languages": lambda tr, s: [], "feats": _feats,
            "abilities": _abilities, "magic": _magic, "body": _body, "history": _history}
# what the player names himself: tile -> ((title key, button key, command, the parameter of the name), ...)
NAMED = {"languages": (("creation.new_language", "creation.learn", "buy_language", "title"),),
         "feats": (("creation.new_maneuver", "creation.learn", "buy_maneuver", "name"),),
         "magic": (("creation.new_spell", "creation.learn", "learn_spell", "name"),),
         "history": (("creation.new_seed", "creation.learn", "buy_seed", "name"),)}
OWN_KINDS = {"weapons": "weapon_groups", "skills": "skills", "feats": "feats", "magic": "spells",
             "history": "trainings"}


def offers(tr, session, tile):
    found = BUILDERS[tile](tr, session)
    return sorted(found, key=lambda o: not o.useful) if tile != "magic" else found
