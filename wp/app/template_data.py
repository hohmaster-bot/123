"""Templates for the window (package 87C S; RULES/creation.md "Templates"). Qt-free.

entries(session, group, mid) -> the templates the rule set shows; take_params / choice_params -> the parameters of the commands
(commands do not read catalogs); asks(session) -> the free choices of the character with their lists; preview(entry, tier) -> what
a tier counts by itself, what is a button, what is only a text.
"""
from wp.app import mastery_data as md
from wp.app import ui_data
from wp.catalog import skills_catalog as sc
from wp.catalog import store as cs
from wp.core import weapons as wpn
from wp.i18n import i18n
from wp.model import grades
from wp.model import group_gift as gg
from wp.model import mastery as mst
from wp.model import template as tpl
from wp.model import template_build as tb

KIND = "templates"
LISTS = (tpl.GROUP, tpl.GRADE, tpl.LISTED)
GROUP, FEAT = tpl.GROUP, tpl.FEAT         # for the window, which reads no model
tiers, texts = tb.tiers, tb.texts
GROUPS = ("family", "order")
NO_TEMPLATES = "creation_no_templates"
FEATS = "feats"


def any_entry(session, tid):
    """The entry of a template a character has, under any rule set (what stands on the sheet keeps its words)."""
    return ui_data.catalog_entry(session, KIND, tid)


def entries(session, group="", mid=None):
    """The entries of the rule set. A template belongs to a rule set always: the filter of the lists does not widen it."""
    from wp.app import module_view as mv
    mid = mv.mid_of(session) if mid is None else mid
    found = [e for e, _layer in cs.merged(session.catalog(KIND)) if e.get("module") == mid]
    return tuple(e for e in found if not group or e.get("group") == group)


def take_params(session, tid, tier, mid=None):
    e = next((x for x in entries(session, mid=mid) if x["id"] == tid), None)
    if e is None or tb.tier(e, tier) is None:
        return None
    wanted = [f for a in tb.parts(e, tier)["abilities"] for f in a.get("grants_feats", ())]
    grants = [ui_data.catalog_entry(session, FEATS, f) for f in wanted]
    return {"entry": e, "tier": tier, "grants": [g for g in grants if g]}


def _ask(ch, tid, key):
    return next((a for t in ch.templates if t.tid == tid for a in t.asks if a.key == key), None)


def choice_params(session, ch, tid, key, value, label=""):
    out = {"tid": tid, "key": key, "value": value, "label": label}
    ask = _ask(ch, tid, key)
    if ask is None or not value:
        return out
    if ask.kind == tpl.GROUP:
        e = md.entry(session, value)
        if e is not None:
            out["entry"], out["parents"] = e, md.item_group_entries(session, e.get("parents", ()))
    elif ask.kind == tpl.FEAT:
        out["feat"] = ui_data.catalog_entry(session, FEATS, value)
    return out


def own_feat(tid, key):
    """The id of a feat the player names himself."""
    return "%s_%s" % (tid, key)


# ------------------------------------------------------------------ the choices
def group_row(session, ask, gid):
    """(name, the level now without this gift, the level with it)."""
    ch, own = session.character, 0
    if mst.node(ch, gid) is not None:
        own = mst.own_level(ch, gid)
        if ask.value == gid:
            own -= ask.step or gg.steps(ask.was, ask.at, ask.upto, ask.raised)
    more = min(wpn.MAX_LEVEL, own + ask.step) - own if ask.step else gg.steps(own, ask.at, ask.upto, ask.raised)
    return md.group_name(session, gid), own, own + more


def _groups(session, ask):
    lang, out = md.lang_of(session), []
    fine = _finesse(session) if ask.finesse else ()
    for gid in md.targets(session):
        if mst.is_named(gid) or gid.startswith("own:"):
            continue
        if ask.hard and int((md.entry(session, gid) or {}).get("difficulty") or 1) > ask.hard:
            continue
        name, was, now = group_row(session, ask, gid)
        text = i18n.t("template.group_line", lang, name=name, a=md.level_text(was, lang) if was else i18n.t("template.none", lang),
                      b=md.level_text(now, lang))
        if ask.finesse and gid not in fine:
            text = i18n.t("template.no_finesse", lang, text=text)
        out.append((gid, text))
    return tuple(out)


def _finesse(session):
    """The groups with a finesse weapon: of the catalog and of what the character carries."""
    out = {g for e, _l in cs.merged(session.catalog("weapons")) if e.get("finesse") for g in e.get("groups") or ()}
    return out | {g for it in session.character.items if it.finesse for g in it.groups}


def _feats(session, ask):
    from wp.app import module_view as mv
    have = {f.fid for f in session.character.feats} - {ask.value}
    rows = mv.listed(session, [e for e, _l in cs.merged(session.catalog(FEATS))], FEATS)
    return tuple(sorted(((e["id"], str(e.get("name") or e["id"])) for e in rows if e["id"] not in have), key=lambda x: x[1]))


def _listed(session, ask):
    """The skills of the list, each made advanced, and the points instead (package 88)."""
    lang, names = md.lang_of(session), dict(families(session, ask))
    points = ((tpl.POINTS, i18n.t("template.points", lang, n=ask.points)),) if ask.points else ()
    return points + tuple((f, i18n.t("template.listed", lang, name=names[f], tier=i18n.t("tier." + ask.tier, lang).lower())) for f in ask.families)


def families(session, ask):
    """((id, name), ...) of the kinds of a named skill ("Craft I")."""
    have = {t.tid: t.name for t in sc.load_default(session.user_dir).templates}
    return tuple((f, have.get(f, f)) for f in ask.families)


def asks(session):
    """({"tid", "template", "key", "kind", "name", "value", "label", "options", "families", "family", "sub", "text"}, ...): every
    free choice of the templates; text = what stands chosen, in words."""
    ch, out = session.character, []
    for t in ch.templates:
        for a in t.asks:
            if a.kind == tpl.FIXED:
                continue
            row = {"tid": t.tid, "template": t.name, "key": a.key, "kind": a.kind, "name": a.name, "value": a.value, "label": a.label,
                   "options": (), "families": (), "family": "", "sub": "", "text": a.label or a.value, "tier": a.tier}
            if a.kind == tpl.GROUP:
                row["options"] = _groups(session, a)
                row["text"] = dict(row["options"]).get(a.value, "")
            elif a.kind == tpl.FEAT:
                row["options"] = _feats(session, a)
                row["text"] = a.label or dict(row["options"]).get(a.value, a.value)
                row["needs"] = str((ui_data.catalog_entry(session, FEATS, a.value) or {}).get("requirements") or "") if a.value else ""
            elif a.kind == tpl.GRADE:
                row["options"] = tuple((g, i18n.t("template.grade." + g, md.lang_of(session))) for g in (grades.ARMOR, grades.SHIELD))
                row["text"] = dict(row["options"]).get(a.value, "")
            elif a.kind == tpl.LISTED:
                row["options"] = _listed(session, a)
                row["text"] = dict(row["options"]).get(a.value, "")
            else:
                row["families"] = families(session, a)
                row["family"], _sep, row["sub"] = a.value.partition(":")
                row["text"] = skill_text(row)
            out.append(row)
    return tuple(out)


def skill_text(row):
    name = dict(row["families"]).get(row["family"], "")
    return "%s: %s" % (name, row["sub"]) if row["sub"] else ""


def missing(session):
    """The names of the choices still open."""
    return tuple("%s: %s" % (t.name, a.name) for t, a in tpl.missing(session.character))


# ------------------------------------------------------------------ what a tier gives
def experience(session):
    from wp.model import experience as xp
    return xp.total(session.character)


def preview(entry, tier):
    """{"experience", "scores", "counts": names, "buttons": names, "texts": names, "asks": names} of a tier."""
    got, out = tb.parts(entry, tier), {"counts": [], "buttons": [], "texts": []}
    for a in got["abilities"]:
        where = "buttons" if a.get("actives") or a.get("maneuvers") else "texts" if a.get("text_only") else "counts"
        out[where].append(str(a.get("name") or a["id"]))
    return dict(out, experience=tb.experience(entry, tier), scores=got["scores"],
                asks=[a.name for a in got["asks"] if a.kind != tpl.FIXED],
                skills=[(a.value, a.tier) for a in got["asks"] if a.kind == tpl.FIXED])
