"""The one-time changes in words (package 73, L2; wp/commands/changes.py). Qt-free.

name(tr, ch, target) -> "HP", "Arcane points", "Slots, circle 2", "Damage: Strength" in the language of the window;
names(tr, ch) -> {target: name} of every target (the lists of the forms); target_names: + statuses and commands;
line(tr, ch, record) -> "HP +1d8 +2" of a OneShot; lines(tr, ch, records);
done(tr, result) -> "HP +6, OT +3": what a command really changed (the "changes" of its result), for the journal.
"""
from wp.app import effect_text as et
from wp.commands import changes
from wp.model import defense_view as dfv

TYPED = changes.TYPED                  # the action whose number the player types


def name(tr, ch, target):
    target = str(target)
    head, sep, tail = target.partition(":")
    if sep and head + sep == changes.POOL:
        return next((p.name for p in (ch.pools if ch is not None else ()) if p.pid == tail), tail)
    if sep and head + sep == changes.SLOTS:
        return tr("change.slots", n=tail)
    if sep and head + sep in changes.STAT_FIELD:
        return tr("change." + head, stat=tr("stat." + tail))
    key = "resource." + target
    return tr(key) if tr(key) != key else target


def names(tr, ch):
    from wp.model.character import Character
    return {t: name(tr, ch, t) for t in changes.targets(ch if ch is not None else Character())}


def damage_types(tr):
    return {t: tr("damage_type." + t) for t in dfv.TYPES}


def target_names(tr, ch, lang):
    """The list of what a trigger action may name: the counters, the statuses of the sheet, the commands."""
    from wp.app import journal_text
    from wp.core import triggers
    out = {c: journal_text.command_name(c, lang) for c in triggers.RUN_COMMANDS}
    out.update((s.sid, tr("change.status", name=s.name)) for s in (ch.statuses if ch is not None else ()))
    return dict(out, **names(tr, ch))


def line(tr, ch, rec):
    dice = str(rec.dice).strip()
    words = [name(tr, ch, rec.resource)] + ([et.value(dice)] if dice else [])
    return " ".join(words + ([et.value("%+d" % rec.amount)] if rec.amount or not dice else []))


def lines(tr, ch, records):
    return [line(tr, ch, r) for r in records]


def done(tr, result, ch=None):
    got = dict(result or {}).get("changes")
    if not isinstance(got, dict):
        return ""
    return ", ".join("%s %s" % (name(tr, ch, t), et.value("%+g" % n)) for t, n in got.items())


def question(tr, ch, note):
    """The question of a typed row: "Potion: how many on 1d8? It changes: HP"."""
    from wp.model import source_names as sn
    who = sn.record(ch, note.source.split(":", 1)[-1])
    dice = str(note.params.get("dice", "")).lstrip("-")
    return tr("change.ask", who=who[0] if who else note.source, dice=dice or tr("change.any_dice"),
              what=name(tr, ch, note.target))
