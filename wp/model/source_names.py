"""The record behind a source id (package 59, GP43; D-SRC / D-SRC2: every number names the record it came from).

record(ch, src) -> (name, kind) or None. `src` is what an effect bonus carries as its source: a status sid or name, a
feat fid or title, an item iid or name, an injury jid or name, a quirk kid or name, a template tid or name,
"training:<id>", "mechanics:<id>", "source:<manual row id>". kind is one of KINDS (the Sources dialog and the hovers
show it in words: sources.record.<kind>):
- status, item, injury, quirk, template, training, mechanics (the rule set), manual (a hand-made row);
- a feat by where it came from (Feat.source): "race:<id>" -> race (a race ability), "class:<id>" -> class (a class
  ability), "template:<id>" -> template (an ability of a family or an order), anything else -> feat.
finesse_feats(ch) -> the names of the feats carrying the Finesse flag (GP42: CMB with Dex names the feat).
No Qt here; nothing is computed, only named.
"""
from wp.core import effects as ef

RACE, CLASS, FEAT, TEMPLATE = "race", "class", "feat", "template"
KINDS = ("status", RACE, CLASS, FEAT, "item", "injury", "quirk", TEMPLATE, "training", "mechanics", "manual", "group",
         "organisation")
GROUP = "group"                            # package 79b: a stance or a resource of a weapon group / style
TRAINING, MECHANICS, MANUAL = "training:", "mechanics:", "source:"


def feat_kind(f):
    src = str(f.source or "")
    if src.startswith(RACE + ":"):
        return RACE
    if src.startswith(CLASS + ":"):
        return CLASS
    if src.startswith(GROUP + ":"):
        return GROUP
    if src.startswith(TEMPLATE + ":"):
        return TEMPLATE
    return FEAT


def record(ch, src):
    """(name, kind) of the record a source id names, or None (a rule: morale, pain, a formula row)."""
    src = str(src or "")
    if not src:
        return None
    if src.startswith(MANUAL):
        sid = src[len(MANUAL):]
        r = next((x for x in ch.source_rows if x.sid == sid), None)
        return (r.name or sid, "manual") if r is not None else None
    if src.startswith(TRAINING):
        tid = src[len(TRAINING):]
        t = next((x for x in ch.trainings if x.tid == tid), None)
        return ((t.name if t is not None and t.name else tid), "training")
    if src.startswith(GROUP + ":"):            # the node of a group carries its resources ("group:<gid>:<pool>")
        gid = src.split(":")[1]
        e = next((x for x in ch.weapons if x.gid == gid), None)
        return ((e.title or gid) if e is not None else gid), GROUP
    if src.startswith(MECHANICS):
        return (ch.mechanics.name or src[len(MECHANICS):], "mechanics")
    for s in ch.statuses:
        if src in (s.sid, s.name):
            return ef.shown_name(s) if s.name else s.sid, "status"
    for f in ch.feats:
        if src in (f.fid, f.title):
            return f.title or f.fid, feat_kind(f)
    for it in ch.items:
        if src in (it.iid, it.name):
            return it.name or it.iid, "item"
    for j in ch.injuries:
        if src in (j.jid, j.name):
            return j.name or j.jid, "injury"
    for q in ch.quirks:
        if src in (q.kid, q.name):
            return q.name or q.kid, "quirk"
    for t in ch.templates:
        if src in (t.tid, t.name):
            return t.name or t.tid, "template"
    for o in ch.organisations:
        if src == o.oid:
            return o.name, "organisation"
    return None


def name_of(ch, src):
    """The record name, or "" when the source is no record."""
    got = record(ch, src)
    return got[0] if got else ""


def finesse_feats(ch):
    from wp.catalog.feats_catalog import FINESSE
    from wp.model import stance_view as stv
    return tuple(f.title or f.fid for f in ch.feats if FINESSE in f.flags and stv.reached(ch, f))
