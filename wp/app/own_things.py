"""The player's own things (package 99, ergo/ux3_prompt.txt stage 2): the rows of the page "Mine", what the hero has of them, and the copies
that follow. Qt-free.

rows(session, tr) -> [Row(kind, id, name, group, says, on_hero, stale, friend)]: the entries of the user layer; GROUPS = the kinds as the
buttons of the page name them. follow(session, kind, eid, layers) = called after every change of an entry. stale(session) = the own
entries whose copy on this hero is not what the entry says (another hero had the entry changed)."""
import json
import zlib
from collections import namedtuple

from wp.app import create as cr
from wp.app import effect_editor as ee
from wp.app import effect_text as et
from wp.app import sharing
from wp.app import ui_data
from wp.catalog import schema
from wp.catalog import store as cs
from wp.commands import CommandError
from wp.commands import entry_follow as ef

ALL, HERO, FRIENDS = "all", "hero", "friends"
GROUPS = ("weapon", "worn", "consumable", "spell", "attack", "group", "feat", "ability", "status", "creature", "other")
FRIEND = sharing.FRIEND                # the mark of an entry that came by a code
Row = namedtuple("Row", "kind id name group says on_hero stale friend")
_BY_KIND = {"weapons": "weapon", "armor_shields": "worn", "spells": "spell", "weapon_groups": "group", "statuses": "status",
            "summon_templates": "creature", "race_abilities": "ability", "class_abilities": "ability"}


def group_of(kind, e):
    if kind == "items":
        return "consumable" if e.get("consumable") else "worn"
    if kind == "feats":
        if cr.view_of(kind, e) == "attack":
            return "attack"
        return "ability" if e.get("use_cost") or e.get("use_status") or e.get("actives") else "feat"
    return _BY_KIND.get(kind, "other")


def own(session, kind):
    return [(e, layer) for e, layer in cs.merged(session.catalog(kind)) if layer != cs.SHIPPED]


def takes(kind):
    return kind in schema.TAKE


def is_own(session, kind, eid):
    return kind in schema.KINDS and any(e["id"] == eid for e, _layer in own(session, kind))


def is_sheet_attack(session, mid):
    """A special attack made for this hero: no group, thing, feat or class brings it."""
    m = next((x for x in session.character.maneuvers if x.mid == mid), None)
    return m is not None and ":" not in m.source


def _effects(session, tr, e):
    out = []
    for field in ("effects", "effects_off", "effects_on"):
        out += [et.effect(tr, session.character, x) for x in ee.draft_effects(e.get(field) or ())]
    return out


def says(session, tr, kind, e):
    """What the entry gives, in a few words."""
    out = []
    if kind == "weapons" and e.get("damage_medium"):
        out.append(str(e["damage_medium"]))
    if e.get("enchant"):
        out.append("+%s" % e["enchant"])
    if kind == "armor_shields" and e.get("ac_bonus"):
        out.append(tr("own.ac", n=e["ac_bonus"]))
    if kind == "spells":
        out.append(tr("own.circle", n=e.get("circle", 0)))
    out += _effects(session, tr, e)
    out += [str(p.get("name")) for f in ("statuses", "maneuvers", "actives", "pools") for p in e.get(f) or () if isinstance(p, dict) and p.get("name")
            and p.get("name") != e.get("name")]
    press = e.get("use_status") or {}
    if press.get("name"):                      # package 99: what its button puts on
        inside = ", ".join(et.effect(tr, session.character, x) for x in ee.draft_effects(press.get("effects") or ()))
        out.append(tr("own.press", name=press["name"], what=": " + inside if inside else ""))
    n = (e.get("usage") or {}).get("charges") if isinstance(e.get("usage"), dict) else 0
    if n:
        out.append(tr("own.charges", n=n))
    if not out:
        text = str(e.get("text") or e.get("desc") or e.get("description") or "").strip().split("\n")[0]
        out = [text] if text else []
    return ", ".join(out)


def _more(session, kind, entry):
    p = ui_data.take_params(session, kind, entry["id"]) or {}
    return {k: p[k] for k in ("levels", "statuses") if p.get(k)}


def is_stale(session, kind, entry):
    """The copy on this hero is not what the entry says now."""
    ch = session.character
    if ch is None or not ef.copies(ch, kind, entry["id"]):
        return False
    try:
        return ef.followed(ch, kind, entry, None, **_more(session, kind, entry)) != ch
    except (CommandError, KeyError, ValueError, TypeError, AttributeError):
        return False


def on_hero(session, kind, eid):
    ch = session.character
    if ch is None:
        return False
    if kind == "weapon_groups":
        return any(w.weapon.name == eid for w in ch.weapons)
    if kind == "summon_templates":
        return any(getattr(c, "source", "") == "catalog:" + eid for c in ch.creatures)
    if kind == "classes":
        return ch.class_id == eid
    if kind == "skills":
        return any(s.name == eid for s in ch.skills)
    if kind == "organizations":
        return any(o.source == "catalog:" + eid for o in ch.organisations)
    return bool(ef.copies(ch, kind, eid))


def rows(session, tr):
    out = []
    for kind in schema.KINDS:
        for e, _layer in own(session, kind):
            here = on_hero(session, kind, e["id"])
            out.append(Row(kind, e["id"], str(e.get("name") or e["id"]), group_of(kind, e), says(session, tr, kind, e), here,
                           here and is_stale(session, kind, e), bool(e.get(FRIEND))))
    return tuple(sorted(out, key=lambda r: (GROUPS.index(r.group), r.name.casefold())))


def stale(session):
    """((kind, entry), ...) of this hero: what the page offers to bring up to date."""
    if session.character is None:
        return ()
    return tuple((k, e) for k in ef.COLLECTION for e, _l in own(session, k) if is_stale(session, k, e))


LEFT = "own_left"                      # hero_memory: the copies the player leaves as they are, with the entry they were left for


def _mark(kind, e):
    text = json.dumps(sharing.plain(e), sort_keys=True, ensure_ascii=True)
    return "%s:%s:%08x" % (kind, e["id"], zlib.crc32(text.encode("ascii")))


def offered(session):
    """What the line over the board offers when a hero is opened: his stale copies, not the ones he was told to leave."""
    left = session.character.char_settings.get(LEFT, ()) if session.character is not None else ()
    return tuple((k, e) for k, e in stale(session) if _mark(k, e) not in left)


def bring_all(session):
    """Every offered copy, one undo step."""
    out = []
    for k, e in offered(session):
        session.join_next(LEFT)
        out.append(bring(session, k, e["id"]))
    return out


def leave(session):
    return session.dispatch("set_char_setting", key=LEFT, value=[_mark(k, e) for k, e in stale(session)])


def bring(session, kind, eid):
    """The copy of the hero takes everything the entry says (its state stays)."""
    e = cr._entry(session, kind, eid)
    return session.dispatch("follow_entry", kind=kind, entry=e, **_more(session, kind, e))


def follow(session, kind, eid, layers):
    """After a change of an entry (every way of editing goes through Session.catalog_command): the copy on the open hero follows it, one
    undo step. layers = the catalog before the change."""
    if not eid or kind not in ef.COLLECTION or session.character is None or not ef.copies(session.character, kind, eid):
        return None
    now = cr._entry(session, kind, eid)
    was = next((e for e, _l in cs.merged(layers) if e["id"] == eid), None)
    if now is None or was is None or now == was:
        return None
    more = _more(session, kind, now)
    try:
        if ef.followed(session.character, kind, now, was, **more) == session.character:
            return None
    except (CommandError, KeyError, ValueError, TypeError, AttributeError):
        pass                                   # the command says why
    return session.dispatch("follow_entry", kind=kind, entry=now, before=was, **more)
