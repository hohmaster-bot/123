"""The commands of a template of the catalog (package 87C S; RULES/creation.md "Templates").

take_template(entry, tier, grants): the template with its tier (the same one again = another tier: what was chosen and trained
    stays). It makes the scores ("becomes 18" = the base score, never down), the experience line, the abilities (taken like those of
    a class, source "template:<id>"), the advanced skills and the open choices.
drop_template(tid): everything it brought goes, the trained steps stay.
choose_template(tid, key, value, ...): one free choice ("" = open again). A weapon group comes to the sheet at level 0 when it is
    new; its level then is kept, the gift stands on it (model/group_gift.py). A skill the player names is made. A feat is taken for
    nothing: of the catalog (entry) or only a name (label).
Outside the creation only the editor mode runs the first two, and changes a choice that was made (needs_editor).
"""
from dataclasses import replace

from wp.catalog import skills_catalog as sc
from wp.catalog import store
from wp.commands.base import CommandError, command, commit
from wp.model import grades, races
from wp.model import template as tpl
from wp.model import template_build as tb
from wp.model.character import Feat
from wp.model.experience import XpEntry

EDITOR_ONLY = ("take_template", "drop_template")
XP_KIND = "template:"
SECOND = "template_second"


def needs_editor(ch, name, params):
    if ch is None or name != "choose_template":
        return False
    return any(a.value for t in ch.templates if t.tid == params.get("tid") for a in t.asks if a.key == params.get("key"))


def _find(ch, tid):
    t = next((x for x in ch.templates if x.tid == tid), None)
    if t is None:
        raise CommandError("no template %r" % (tid,), "not_found", values=("templates", tid))
    return t


def _with(ch, t):
    return replace(ch, templates=tuple(t if x.tid == t.tid else x for x in ch.templates))


def _with_skill(ch, value):
    """The sheet with the skill of an id "know_culture:Ankaliya" / "stealth"."""
    if any(s.name == value for s in ch.skills):
        return ch
    tid, _sep, sub = value.partition(":")
    try:
        skill = sc.make_skill(sc.from_entries(store.load_shipped("skills").entries), tid, sub)
    except (KeyError, ValueError):
        raise CommandError("no skill %r" % (value,), "not_found", values=("skills", value))
    return replace(ch, skills=ch.skills + (skill,))


def _dropped(ch, tid):
    from wp.commands import remove_cmds
    t, src, gone = _find(ch, tid), tpl.source_of(tid), []
    for f in [f for f in ch.feats if f.source == src]:
        ch = remove_cmds._remove(ch, "feats", f.fid, gone)
    abilities = dict(ch.abilities)
    for stat, was, made in t.scores:                   # what was trained on top stays
        abilities[stat] = replace(abilities[stat], base=abilities[stat].base - (made - was))
    return replace(ch, abilities=abilities, templates=tuple(x for x in ch.templates if x.tid != tid),
                   pools=tuple(p for p in ch.pools if p.source != src), statuses=tuple(s for s in ch.statuses if s.source != src),
                   maneuvers=tuple(m for m in ch.maneuvers if m.source != src),
                   xp_log=tuple(e for e in ch.xp_log if e.kind != XP_KIND + tid))


def _scored(ch, scores):
    abilities, made = dict(ch.abilities), []
    for stat, n in scores.items():
        a = abilities[stat]
        if a.base < n:
            abilities[stat] = replace(a, base=n)
            made.append((stat, a.base, n))
    return replace(ch, abilities=abilities), tuple(made)


def _priced(ch, entry, name, amount):
    if not amount:
        return ch
    n = ch.xp_counter + 1
    e = XpEntry("xp%d" % n, amount, "%s: %s" % (entry["name"], name), "", None, XP_KIND + entry["id"])
    return replace(ch, xp_counter=n, xp_log=ch.xp_log + (e,))


@command
def take_template(ch, entry=None, tier="", grants=()):
    from wp.commands.race_cmds import _granted, with_granted
    got = tb.parts(entry, tier) if entry and entry.get("id") else None
    if got is None:
        raise CommandError("no template or tier %r" % (tier,), "template_unknown")
    tid, old = entry["id"], next((t for t in ch.templates if t.tid == entry["id"]), None)
    kept = {a.key: a for a in old.asks if a.value} if old else {}
    feats = {f.fid: f for f in ch.feats if old and f.source == tpl.source_of(tid)}
    if old:
        ch = _dropped(ch, tid)
    warn = [t.name for t in ch.templates if t.group and t.group == entry.get("group")]
    ch, scores = _scored(ch, got["scores"])
    asks = tuple(replace(a, value=kept[a.key].value, label=kept[a.key].label, was=kept[a.key].was)
                 if a.key in kept and a.kind != tpl.FIXED else a for a in got["asks"])
    ch = replace(ch, templates=ch.templates + (tpl.Template(
        tid, str(entry["name"]), text=str(entry.get("text", "")), tier=tier, tier_name=got["name"], group=str(entry.get("group", "")),
        scores=scores, asks=asks),))
    src = tpl.source_of(tid)
    for a in got["abilities"]:
        granted = _granted(ch, a, grants, source=src)
        ch = with_granted(races.take_ability(ch, tid, a, 0, source=src), granted)
    for a in asks:
        if a.kind == tpl.FEAT and a.value in feats and not any(f.fid == a.value for f in ch.feats):
            ch = replace(ch, feats=ch.feats + (feats[a.value],))
        elif a.kind in (tpl.FIXED, tpl.SKILL) and a.value:
            ch = _with_skill(ch, a.value)
    for key, value in got["defaults"].items():
        if key not in kept:
            ch = _chosen(ch, tid, key, value)
    ch = _priced(ch, entry, got["name"], tb.experience(entry, tier))
    info = {"warnings": ((SECOND, ", ".join(warn)),)} if warn else {}
    return commit(ch, "take_template", "template %s %s" % (tid, tier), dict(info, id=tid, name=entry["name"], tier=got["name"]))


@command
def drop_template(ch, tid=""):
    name = _find(ch, tid).name
    return commit(_dropped(ch, tid), "drop_template", "template %s removed" % tid, {"name": name})


def _chosen(ch, tid, key, value, label="", entry=None, parents=(), feat=None):
    t = _find(ch, tid)
    ask = next((a for a in t.asks if a.key == key and a.kind != tpl.FIXED), None)
    if ask is None:
        raise CommandError("the template %s asks no %r" % (tid, key), "template_no_ask", values=(key,))
    value, label = str(value or ""), str(label or "").strip()
    if value and not ask.step and any(a.value == value for a in t.asks if a.kind == ask.kind and a.key != key):
        raise CommandError("%s is chosen already" % (value,), "template_choice_twice", values=(label or value,))
    was = ask.was
    if ask.kind == tpl.FEAT and ask.value:                      # the feat of the old choice goes
        ch = replace(ch, feats=tuple(f for f in ch.feats if not (f.fid == ask.value and f.source == tpl.source_of(tid))))
    ch = _with(ch, replace(t, asks=tuple(replace(a, value="", label="") if a.key == key else a for a in t.asks)))
    if value and ask.kind == tpl.GROUP:
        from wp.commands.mastery_cmds import ensure_node
        from wp.model import mastery as mst
        ch = ensure_node(ch, value, entry, parents)
        was = was if value == ask.value else mst.own_level(ch, value)
    elif value and ask.kind == tpl.SKILL:
        if ask.families and value.partition(":")[0] not in ask.families:
            raise CommandError("the skill %s is not of this choice" % value, "template_no_ask", values=(value,))
        ch = _with_skill(ch, value)
    elif value and ask.kind == tpl.LISTED and value != tpl.POINTS:
        if value not in ask.families:
            raise CommandError("the skill %s is not of this choice" % value, "template_no_ask", values=(value,))
        ch = _with_skill(ch, value)
    elif value and ask.kind == tpl.GRADE and value not in (grades.ARMOR, grades.SHIELD):
        raise CommandError("no choice %r" % (value,), "template_no_ask", values=(value,))
    elif value and ask.kind == tpl.FEAT:
        ch = _with_feat(ch, tid, value, label, feat)
    t = _find(ch, tid)
    return _with(ch, replace(t, asks=tuple(replace(a, value=value, label=label if value else "", was=was)
                                           if a.key == key else a for a in t.asks)))


def _with_feat(ch, tid, value, label, entry):
    from wp.commands.catalog_take_cmds import _feat
    if entry:
        new = _feat(ch, entry, 0)
        return replace(new, feats=new.feats[:-1] + (replace(new.feats[-1], source=tpl.source_of(tid)),))
    if not label:
        raise CommandError("a feat needs a name", "template_no_name", values=())
    if any(f.fid == value for f in ch.feats):
        raise CommandError("feat already on the sheet: %s" % value, "feat_already_sheet", values=(label,))
    return replace(ch, feats=ch.feats + (Feat(value, label, source=tpl.source_of(tid)),))


@command
def choose_template(ch, tid="", key="", value="", label="", entry=None, parents=(), feat=None):
    new = _chosen(ch, tid, key, value, label, entry, parents, feat)
    return commit(new, "choose_template", "template %s: %s = %s" % (tid, key, value or "-"), {"name": _find(ch, tid).name})
