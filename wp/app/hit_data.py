"""The damage window without Qt (package 73, UI/DESIGN_SYSTEM.md 10.3): the tags of a row, the result BEFORE the hit.

Window rows: (text of the number, tag, tag, tag); a tag is "" / a damage type / a stat / a kind of the stat loss
("damage", "drain", "other"), chosen one by one like the owner writes them: 3 | Sila | istoshchenie.
rows_of(raws) -> the rows of the command take_hit, or TagError (an i18n key): a kind without a stat, two stats.
filled(raws) -> the places of the rows that count.
offer(session, tr, rows, skip, note) -> Offer: the same command on the open character, nothing stored: what it will do.
hit_text(tr, rows, report) -> "Poluchen uron: 2 (ogon', drobyashchiy) + 1; KhP -3, balans -3" (message, journal).
"""
from dataclasses import dataclass
from typing import Optional, Tuple

from wp.i18n import numbers as num
from wp.model import defense_view as dfv
from wp.model import hit_parts as hp
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

COMMAND = "take_hit"
KINDS = hp.KINDS
TAGS_IN_ROW = 3                        # DESIGN_SYSTEM 10.3: a number and up to three tags
RESIST, PERCENT = "resist:", dfv.PERCENT


class TagError(ValueError):
    def __init__(self, key):
        super().__init__(key)
        self.key = key


@dataclass(frozen=True)
class Offer:
    rows: Tuple[str, ...] = ()         # per row: what worked in it ("" = nothing)
    totals: Tuple[Tuple[str, str], ...] = ()      # (id, text): hp, balance, temp, ot, pain, stats ...
    reductions: Tuple[Tuple[str, int], ...] = ()  # (key, value) the gear offers for this hit
    refusal: Optional[Exception] = None


def tag_groups():
    """(("type", ids), ("stat", ids), ("kind", ids)): the choices of a tag, in this order."""
    return ("type", dfv.TYPES), ("stat", ABILITIES), ("kind", KINDS)


def tag_name(tr, tag):
    if tag in ABILITIES:
        return tr("stat." + tag)
    return tr("hit.kind." + tag) if tag in KINDS else tr("damage_type." + tag)


def number(text):
    """The typed number of a row: "" = 0."""
    text = str(text).strip()
    return int(text) if text else 0


def filled(raws):
    """The places of the rows that have a number (rows_of keeps only them)."""
    return tuple(i for i, raw in enumerate(raws) if number(raw[0]))


def rows_of(raws):
    """Rows without a number are left out."""
    out = []
    for raw in raws:
        n = number(raw[0])
        tags = [t for t in raw[1:] if t]
        stats, kinds = [t for t in tags if t in ABILITIES], [t for t in tags if t in KINDS]
        if len(set(stats)) > 1 or len(set(kinds)) > 1:
            raise TagError("hit.two_stats")
        if kinds and not stats:
            raise TagError("hit.kind_needs_stat")
        if not n:
            continue
        row = [n]
        for t in tags:
            if t not in KINDS and t not in ABILITIES and t not in row:
                row.append(t)
        if stats:
            row.append(hp.stat_tag(stats[0], kinds[0] if kinds else hp.DAMAGE))
        out.append(tuple(row))
    return tuple(out)


def reduction_name(tr, key):
    if key == dfv.DR:
        return tr("hit.reduction.dr")
    if key.startswith(RESIST):
        return tr("hit.reduction.resist", type=tr("damage_type." + key[len(RESIST):]))
    return tr("hit.reduction.percent", type=tr("damage_type." + key[len(PERCENT):]))


def reduction_text(tr, key, value):
    return reduction_name(tr, key) + (" %s%%" % num.signed(value) if key.startswith(PERCENT) else " %d" % value)


def reduction_tip(session, key):
    """The sources of one reduction: "name: value" lines."""
    from wp.app import number_tips as nt
    from wp.model import sheet_targets as stg
    ch = session.character
    with rd.using(ch):
        entries = dfv.dr_entries(ch) if key == dfv.DR else stg.entries(ch, key)
    return "\n".join("%s: %d" % (nt.record_name(session, e[0]), e[1]) for e in entries)


def dr_name(tr, value, note):
    """One DR entry as the player wrote it: "SU 5/drobyashchee"."""
    return "%s %d%s" % (tr("hit.reduction.dr"), value, "/" + note if note else "")


def _row_text(tr, r):
    """What worked in a row; then every DR of the sheet that did not, and why (package 74, Q504)."""
    parts, works = [], [dr_name(tr, v, note) for v, note, fate, _type in r.dr if fate == dfv.WORKS]
    if r.percent:
        parts.append(reduction_text(tr, r.percent_key, r.percent))
    if r.value:
        text = reduction_text(tr, r.key, r.value)
        if works:                              # a DR entry by its own name, with its bypass
            text = " + ".join(works)
        parts.append(text)
    lines = [tr("hit.row_result", left=r.after, how=", ".join(parts))] if parts else []
    idle = {}
    for v, note, fate, dtype in r.dr if not r.row.stat or r.row.types else ():
        if fate != dfv.WORKS:
            idle.setdefault((fate, dtype), []).append(dr_name(tr, v, note))
    for (fate, dtype), names in idle.items():
        lines.append(tr("hit.dr." + fate, names=", ".join(names), type=tr("damage_type." + dtype) if dtype else ""))
    return "\n".join(lines)


def _totals(tr, before, after, rep, results):
    """The lines of the result before the hit: only what changes."""
    out = []
    added = sum(r.added for r in results)
    if added:                                   # package 81: what the "damage taken" effects joined to this hit
        out.append(("added", tr("hit.total.added", n=added)))
    if rep.hp_loss:
        out.append(("hp", tr("hit.total.hp", n=rep.hp_loss, was=before.hp_current, now=after.hp_current)))
    need = rep.balance_loss + rep.overflow
    if need:
        out.append(("balance", tr("hit.total.balance", n=need, was=max(0, before.balance_current),
                                  now=after.balance_current)))
    if rep.temp_hp_loss:
        out.append(("temp", tr("hit.total.temp", n=rep.temp_hp_loss)))
    if rep.taken:
        out.append(("absorbed", tr("hit.total.absorbed", n=rep.taken)))
    if rep.overflow:
        out.append(("ot", tr("hit.total.ot", n=rep.overflow)))
    if rep.pain_added:
        out.append(("pain", tr("hit.total.pain", n=rep.pain_added)))
    from wp.model import derived_view as dv
    for a in dict.fromkeys(r.row.stat for r in results if r.row.stat and r.after):
        out.append(("stat:" + a, tr("hit.total.stat", stat=tr("stat." + a), was=int(dv.ability_current(before, a)),
                                    now=int(dv.ability_current(after, a)))))
    return tuple(out) or (("none", tr("hit.total.none")),)


def halves(session):
    """The words of the abilities that let the character take half of a damage (package 87C); () = none."""
    from wp.model import sheet_targets as stg
    ch = session.character
    if ch is None:
        return ()
    with rd.using(ch):
        return tuple(dict.fromkeys(note for _src, v, note in stg.entries(ch, "half_damage") if v > 0))


def offer(session, tr, rows, skip=(), note="", half=False):
    from wp.commands import CommandError, dispatch, hit_cmds
    ch = session.character
    if ch is None or not rows:
        return Offer()
    try:
        r = dispatch(ch, COMMAND, rows=tuple(rows), skip=tuple(skip), note=note, **({"half": True} if half else {}))
    except CommandError as e:
        return Offer(refusal=e)
    with rd.using(ch):
        parsed = hp.parse(hit_cmds.halved(rows) if half else rows)
        results = hp.reduced(ch, parsed, skip)
        usable = hp.relevant(ch, parsed)
    with rd.using(r.state):
        totals = _totals(tr, ch, r.state, r.info["report"], results)
    return Offer(tuple(_row_text(tr, x) for x in results), totals, usable)


def has_reductions(session):
    """Does the sheet have any reduction at all (the simple form says where they work)?"""
    ch = session.character
    if ch is None:
        return False
    with rd.using(ch):
        d = dfv.defense_view(ch)
    return bool(d.dr or d.resist or d.percent)


def _row_words(tr, raw):
    names = []
    for tag in raw[1:]:
        stat, _, kind = str(tag).partition(hp.SEP)
        names += [tag_name(tr, stat), tag_name(tr, kind or hp.DAMAGE)] if stat in ABILITIES else [tag_name(tr, tag)]
    return "%d%s" % (int(raw[0]), " (%s)" % ", ".join(names) if names else "")


def journal_text(tr, entry):
    rows = dict(entry.params).get("rows")
    return hit_text(tr, rows if isinstance(rows, (tuple, list)) else (), dict(entry.result).get("report"))


def hit_text(tr, rows, report):
    """One line for the message and the journal; report: the fields of a DamageReport as a dict."""
    rep = dict(report or {})
    out = tr("hit.done", rows=" + ".join(_row_words(tr, r) for r in rows if int(r[0])))
    for key, name in (("temp_hp_loss", "temp"), ("taken", "absorbed"), ("hp_loss", "hp"), ("balance_loss", "balance"),
                      ("overflow", "ot"), ("pain_added", "pain")):
        n = int(rep.get(key, 0) or 0)
        if n:
            out += tr("hit.done." + name, n=n)
    return out
