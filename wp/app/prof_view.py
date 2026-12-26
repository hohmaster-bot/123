"""What the card "Professionalism" shows and what its windows need (package 86 W): the parts of the class (data
wp/app/data/prof_card.json) and the wizard's tower. Qt-free: the window (wp/ui/prof_card.py) only lays it out."""
import io
import json
import os
from dataclasses import replace

from wp.app import ui_data
from wp.model import classes as klass
from wp.model import class_view
from wp.model import derived_view as dv
from wp.model import gear_view as gv
from wp.model import tower as tw
from wp.model.character import Item
from wp.rules_data import rules as rd

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "prof_card.json")
with io.open(DATA, encoding="utf-8") as _f:
    CLASSES = json.load(_f)["classes"]
FROM_PROFESSIONALISM = "professionalism"       # the source of a spell taken for free
BONUS_TAG = "tower"
LIBRARY = "volsh_tower_library"
KNOWLEDGE = "know_"


def parts_of(ch):
    """The parts of the character's class; () = no card."""
    if ch is None or ch.professionalism < 1 or not klass.own_professionalism(ch):
        return ()
    return tuple(CLASSES.get(ch.class_id, ()))


def _feat(ch, fid):
    return next((f for f in ch.feats if f.fid == fid or f.fid.startswith(fid + "_") and f.fid[len(fid) + 1:].isdigit()),
                None)


def entry_name(session, fid):
    e = ui_data.catalog_entry(session, "class_abilities", fid) or {}
    return str(e.get("name") or fid), str(e.get("text") or "")


def number(ch, nid):
    """The class number of this id, None = the character has none."""
    return next((v for _fid, got, _n, v, _f, _no in class_view.numbers(ch) if got == nid), None)


def active(ch, part):
    """(fid, aid, the text of the button) of the ability of a part, None = the character has none."""
    f = _feat(ch, part["feat"])
    a = None if f is None else next((a for a in f.actives if a.aid == part["active"]), None)
    return None if a is None else (f.fid, a.aid, a.text)


def modes(ch, part):
    """({"fid", "aid", "name", "text", "on", "numbers"}, ...): the modes of an ability = its buttons, each with its status."""
    from wp.model import actives as ac
    f = _feat(ch, part["feat"])
    return () if f is None else tuple({"fid": f.fid, "aid": a.aid, "name": a.name.split(": ", 1)[-1], "text": a.text,
                                       "on": bool(ac.running(ch, a.add_status)), "numbers": ac._numbers(ch, f, a)} for a in f.actives)


FACTORY = "factory"                    # the tag of the thing and the id of the bonus the factory made
BLUEPRINTS = ("weapons", "armor_shields", "items")


def factory_made(ch):
    return next((x.name for x in ch.items if FACTORY in x.tags), next((f.title for f in ch.feats if f.fid == FACTORY), ""))


def blueprints(session, most):
    """((kind, entry, name, item level or None), ...) of the catalog things up to this item level."""
    from wp.catalog import store as cs
    out = []
    for kind in BLUEPRINTS:
        for e, _layer in cs.merged(session.catalog(kind)):
            if BONUS_TAG not in (e.get("tags") or ()) and (e.get("ilvl") is None or int(e["ilvl"]) <= most):
                out.append((kind, dict(e), str(e.get("name") or e["id"]), e.get("ilvl")))

    def order(row):
        _kind, _entry, title, ilvl = row
        return ilvl is None, title.lower()
    return tuple(sorted(out, key=order))


def ruined(ch, pid):
    """The long rests until the buildings are back."""
    return next((int(p.current) for p in ch.pools if p.pid == pid), 0)


def taken_spells(ch):
    return sum(1 for sp in ch.spells if sp.source == FROM_PROFESSIONALISM)


def top_circle(session):
    return klass.max_circle(session.character)


def tower_next(ch):
    """The tower slots at the next professionalism."""
    return gv.tower_max(replace(ch, professionalism=ch.professionalism + 1))


def tower_slots(ch):
    return gv.tower_used(ch), gv.tower_max(ch)


def inside(ch):
    return tw.inside(ch)


def bonuses(session):
    """The bonuses of the character: id, short name, slots, mana missing and needed, the rule text, a library or not."""
    ch = session.character
    most = int(rd.const("tower.bonus_mana", ch))
    out = []
    for it in tw.bonuses(ch):
        entry = ui_data.catalog_entry(session, "items", it.iid) or {}
        out.append({"iid": it.iid, "name": it.name.split(": ", 1)[-1].rsplit(" (", 1)[0], "cost": it.base_slot_cost,
                    "missing": it.mana_missing, "all": most, "text": str(entry.get("text") or it.text or ""),
                    "library": it.iid.startswith(LIBRARY)})
    return tuple(out)


def mana_now(session):
    return dv.mana_pool(session.character).current


def missing_mana(session, iid):
    return next(x for x in session.character.items if x.iid == iid).mana_missing


def bonus_entries(session):
    """The bonuses of the catalog (the items with the tag "tower"), in the order of the file."""
    from wp.catalog import store as cs
    return [dict(e) for e, _layer in cs.merged(session.catalog("items")) if BONUS_TAG in (e.get("tags") or ())]


def bonus_name(entry):
    return "%s (%d)" % (str(entry["name"]).split(": ", 1)[-1].rsplit(" (", 1)[0], entry.get("base_slot_cost", 0))


def catalog_record(entry):
    from wp.catalog import convert
    return convert.item_from_entry(entry, entry["id"])


def own_record(name, cost, text):
    return Item(iid="", name=name, kind="misc", text=text, base_slot_cost=cost)


def knowledge(session, iid):
    """(the knowledge skills (id, name), the ids the library has now, how many are chosen)."""
    from wp.catalog import store as cs
    skills = [(e["id"], str(e.get("name") or e["id"])) for e, _l in cs.merged(session.catalog("skills"))
              if str(e["id"]).startswith(KNOWLEDGE)]
    it = next(x for x in session.character.items if x.iid == iid)
    have = [e.target.split(":", 1)[1] for e in it.effects_off]
    return skills, have, int(rd.const("tower.library_skills", session.character))
