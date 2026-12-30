"""The lines of the step "Training" of the creation (package 102, A8 [OWNER]: "the page Training of the program with its own parts, not a second
one"): the lines of app/training_lines.py without the HP (the first die is the maximum), and what only a new hero buys: the professionalism of his
class, the traits of his race, the languages of the region, letters, new skills, every weapon group. Qt-free; the prices are dry runs."""
from dataclasses import replace

from wp.app import creation as cr
from wp.app import creation_offers as co
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import mastery_data as md
from wp.app import training_lines as tln
from wp.app import ui_data
from wp.core import weapons as wpn
from wp.model import mastery as mst

ORDER = ("class", "magic", tln.RACE, "stats", "feats", "skills", "gear", "other")          # the drawing ergo/creation.html
LEFT_OUT = ("buy_hp",)
OPEN = "open:"                         # a line that opens a list or a window: open:<what>
TREE, OWN_ABILITY = "tree", "own_ability"


def opening(what, name, change=""):
    return tln.Line(OPEN + what, name, change=change, command=OPEN + what, window=True)


def _made(session, tr, reason, key, name, command, params, change="", rule=""):
    """A line of a purchase that has its own words."""
    price, refusal = co.check(session, command, params)
    why = reason(refusal) if refusal is not None else tln.short(tr, session, price)
    return tln.Line(key, name, change=change, price=price, why=why, rule=rule, facts=tln.facts_of(tr, session, None, key, "", price), command=command,
                    params=params, refusal=refusal)


def _offered(session, tr, reason, kinds):
    """The paid traits of the race / abilities and professionalisms of the class that are not taken yet."""
    out = []
    for o in co._abilities(tr, session):
        if o.useful and not o.given and o.params() is not None and o.params().get("kind") in kinds:
            out.append(_made(session, tr, reason, "offer:" + o.name, o.name, o.command, o.params(), rule=o.short))
    return out


def _professionalism(session, tr, reason):
    """The next professionalism of a class that has its own: "0 -> 1"."""
    cid = session.draft["class"].get("id", "")
    packs = [e for e in cv.listed(session, "packs") if e.get("pack_kind") == "class_prof" and e.get("class") == cid]
    n = int(session.character.professionalism)
    for e in sorted(packs, key=lambda e: int(e.get("number") or e.get("level") or 0)):
        params = ui_data.take_params(session, "packs", e["id"])
        line = _made(session, tr, reason, "professionalism", tr("ns.train.name.buy_professionalism"), "pack_buy", params, "%d%s%d" % (n, tln.ARROW, n + 1),
                     str(e.get("text") or ""))
        if line.refusal is None:
            return [line]
    return []


def _languages(session, tr, reason, values):
    """The free languages of the region: "choose two languages"."""
    rid = session.draft["race"].get("id", "")
    left = int(cr.data().get("race_languages", {}).get(rid, 0)) - len(session.steps("add_race_language"))
    if left <= 0:
        return []
    title = values.get("race_language", "")
    return [tln.Line("race_language", tr("creation.region_language", n=left), tln.TEXT, (), title, price=0 if title else None,
                     why="" if title else tr("ns.train.type_name"), rule=tr("creation.region_language_tip"), command="add_race_language", params={"title": title})]


def _letters(session, tr, reason):
    if not rows.illiterate(session):
        return []
    params = ui_data.take_params(session, "feats", cr.data()["literacy_feat"])
    return [_made(session, tr, reason, "literacy", tr("creation.literacy"), "catalog_buy", params, "%s%s%s" % (
        tr("creation.illiterate"), tln.ARROW, tr("creation.literate")))] if params else []


def _groups(session, tr, reason):
    """Every weapon group and style as a row, the trained ones first (A8 [OWNER]: only shields and armour were seen)."""
    ch, lang = session.character, md.lang_of(session)
    found = [w for w in md.targets(session) if not mst.is_named(w) or mst.node(ch, w) is not None]
    level = lambda w: mst.level(ch, w) if mst.node(ch, w) is not None else 0      # noqa: E731
    out = []
    for wid in sorted(found, key=lambda w: -level(w)):
        n = level(wid)
        words = md.level_text(n, lang) if n else tr("mastery.not_learned")
        entry = md.entry(session, wid) or {}
        if entry.get("basic") or wid == mst.BASIC_GROUP:
            continue
        out.append(_made(session, tr, reason, "buy_weapon_grade:" + wid, md.group_name(session, wid), "buy_weapon_grade", md.node_params(session, wid),
                         words + tln.ARROW + md.level_text(n + 1, lang) if n < wpn.MAX_LEVEL else words, str(entry.get("text") or "")))
    return out


def lines(session, tr, values, reason, every=False):
    found = {g: [x for x in here if x.key not in LEFT_OUT] for g, here in tln.lines(session, tr, values, reason, every)}
    for here in found.values():
        for i, x in enumerate(here):
            if x.command == "buy_training":            # a choice of the draft names the entry of the catalog
                here[i] = replace(x, command="catalog_buy", params=ui_data.take_params(session, "trainings", x.tid))
    first = {k: [x for x in v if x.command != "learn_spell"] for k, v in found.items()}
    out = {
        "class": (_professionalism(session, tr, reason) or first.get("class", [])) + _offered(session, tr, reason, ("class_abilities",))
        + ([opening(OWN_ABILITY, tr("creation.own_ability"))] if session.draft["class"].get("id") else []),
        "magic": ([opening("magic", tr("creation.spells_row"), str(len(session.character.spells)))] if rows.is_caster(session.character) or session.character.spells
                  else []) + first.get("magic", []),
        tln.RACE: _languages(session, tr, reason, values) + first.get(tln.RACE, []) + _offered(session, tr, reason, ("race_abilities",)),
        "stats": first.get("stats", []),
        "feats": [opening(TREE, tr("creation.feats_row", n=len(cv.listed(session, "feats")))), opening("feats", tr("creation.feats_own"))],
        "skills": first.get("skills", []) + _letters(session, tr, reason) + [opening("skills", tr("creation.new_skill"))],
        "gear": first.get("gear", []) + _groups(session, tr, reason),
        "other": first.get("other", []) + [opening("history", tr("creation.own_training"))]}
    return tuple((g, tuple(out[g])) for g in ORDER if out[g])


def last_step(session, line):
    """The key of the last choice this line bought, or None."""
    want = {k: v for k, v in line.params.items() if k in ("wid", "name", "lid", "exchange", "spid", "seed_id")}
    take = line.params.get("take")
    if take is None and line.params.get("entry") and line.params.get("kind"):
        take = [line.params["kind"], line.params["entry"].get("id")]
    for s in reversed(session.draft["steps"]):
        r = session.result(s["key"])
        if s["cmd"] == line.command and r is not None and r.ok and all(s["params"].get(k) == v for k, v in want.items()) and (
                take is None or list(s["params"].get("take") or ()) == list(take)):
            return s["key"]
    return None
