"""How the abilities, the ready sets and the classes stand in the catalog (package 102, B3, B4, B6 [OWNER]): the abilities of the races by race; those
of the classes by "class > choice" with the level they come at; a ready set: for whom, the level, what is inside; one template for every class.
Qt-free. The data: data/ability_groups.json {id: [choice, from level]}, data/class_cards.json {class: what its text says}."""
import json
import os

from wp.app import race_words
from wp.app import ui_data

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CARD_KEYS = ("hit_die", "bab", "good_saves", "magic", "class_skills", "skill_points", "proficiencies")
SAVES = ("fort", "ref", "will")
_READ = {}


def _data(name):
    if name not in _READ:
        with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as f:
            _READ[name] = json.load(f)
    return _READ[name]


def race_of(ctx, e):
    rid = e.get("race", "")
    return ui_data.race_labels(ctx.s).get(rid, rid)


def class_of(ctx, e):
    cid = e.get("class", "")
    return ctx.names("classes").get(cid, cid)


def choice_of(ctx, e):
    """The choice an ability belongs to ("School of magic"), "" = common."""
    if e["id"] in _data("ability_groups"):
        return _data("ability_groups")[e["id"]][0]
    key = "creation.group." + str(e.get("group") or "")
    return "" if not e.get("group") else str(e["group"]) if ctx.tr(key) == key else ctx.tr(key)


def level_of(e):
    """The level it comes at, None = the text names none."""
    found = _data("ability_groups").get(e["id"])
    if found is not None:
        return found[1]
    return int(e.get("min_level") or e.get("level") or 0) or None


def group_of(ctx, row):
    """(the id, the words) of the heading a row stands under."""
    e = row.entry
    if row.kind == "race_abilities":
        name = race_of(ctx, e) or ctx.tr("ns.cat.common_group")
        return "race:" + str(e.get("race", "")), name
    choice = choice_of(ctx, e) or ctx.tr("ns.cat.common_group")
    return "class:%s/%s" % (e.get("class", ""), choice), "%s \u203a %s" % (class_of(ctx, e) or ctx.tr("ns.cat.common_group"), choice)


def pack(ctx, e):
    """(for whom, the level, the names of what is inside) of a ready set."""
    session, tr = ctx.s, ctx.tr
    kind, names, owner = str(e.get("pack_kind", "")), [], str(e.get("class", ""))
    for ref in e.get("entries") or ():
        head, _sep, eid = str(ref if isinstance(ref, str) else ref.get("entry", "")).partition(":")
        found = _entry(ctx, head, eid)
        if found is None:
            continue
        owner = owner or (eid if head == "classes" else str(found.get("class", "")))
        race = race_of(ctx, found) if head == "race_abilities" else ""
        names.append(race_words.short(found.get("name") or eid, race))
    who = str(e.get("name")) if kind == "race" else ctx.names("classes").get(owner, owner)
    level = tr("ns.cat.prof_level", n=e.get("number")) if kind == "class_prof" else ""
    if kind == "class_level":
        level = str(e.get("level") or str(e["id"]).rpartition("_")[2])
    inside = ", ".join(names) or (tr("ns.cat.only_reminder") if e.get("reminder") else tr("ns.cat.empty_pack"))
    return who, level, inside


def _entry(ctx, kind, eid):
    """The entries by their id, read once per redraw."""
    from wp.catalog import store as cs
    key = "*" + kind
    if key not in ctx.cache:
        try:
            ctx.cache[key] = {e["id"]: e for e, _l in cs.merged(ctx.s.catalog(kind))}
        except KeyError:
            ctx.cache[key] = {}
    return ctx.cache[key].get(eid)


def class_card(ctx, e):
    """((the word, the value), ...): the same lines for every class; what its text does not say = "no"."""
    tr, none = ctx.tr, ctx.tr("ns.cat.no")
    data = _data("class_cards").get(e["id"], {})
    good = [tr("creation.num." + k) for k in SAVES if (e.get("saves") or {}).get(k) == "good"]
    magic, skills, held = data.get("magic"), data.get("class_skills"), data.get("proficiencies") or {}
    said = {"hit_die": "d%s" % e["hit_die"] if e.get("hit_die") else "", "bab": tr("growth.bab." + e["bab_growth"]) if e.get("bab_growth") else "",
            "good_saves": ", ".join(good),
            "magic": tr("ns.cat.magic_words", kind=magic["type"], stat=magic["stat"], n=magic["highest_circle"]) if isinstance(magic, dict) else "",
            "class_skills": "; ".join("%s: %s" % (k, str(v).strip(" .,")) for k, v in skills.items()) if isinstance(skills, dict) else "",
            "skill_points": data.get("skill_points") if data.get("skill_points") != NONE else "",
            "proficiencies": "; ".join(str(held[k]) for k in ("weapons", "armor") if held.get(k) and held[k] != NONE)}
    return tuple((tr("ns.cat.class." + k), said[k] or none) for k in CARD_KEYS)


NONE = "\u043d\u0435\u0442"             # the word of the data for "the text says nothing"


def class_text(e):
    return str(_data("class_cards").get(e["id"], {}).get("description") or e.get("text") or "")
