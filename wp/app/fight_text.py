"""What a step of the combat log changed, in short words (package 84 L). The same words name what a press did and what
"cancel" gives back: both are the difference of two characters. Most important first. `tr(key, **params)`."""
from wp.app import injury_words, journal_text
from wp.commands import action_cmds, reaction_cmds
from wp.commands.strike_cmds import DAMAGE
from wp.core import effects as ef
from wp.i18n import numbers as num
from wp.model import derived_view as dv
from wp.rules_data import rules as rd

SHOWN = 4                             # changes on a row; the rest is in its hover
POOLS = (("temp_hp", "temp_hp"), ("balance_current", "balance"), ("spirit_current", "spirit"), ("bp_current", "bp"))
NUMBERS = (("ov", "ov"), ("overload", "overload"), ("trauma", "ot"), ("morale_scale", "pressure"),
           ("comfort_current", "comfort"), ("attention", "attention"), ("coins", "money"), ("food_count", "food"))
SILENT = ("log", "log_seq", "combat_morale_peak", "combat_ot_start", "combat_ot_gained", "fight_morale", "fight_ot", "start_strip", "start_used", "trigger_notes", "trigger_counter",
          "round_uses", "target_counts", "moves_last_round", "injury_counter", "creature_counter", "xp_counter", "journal_notes", "hidden_techniques")


def _delta(tr, out, key, old, new, **params):
    if old != new:
        out.append(tr("fight.change." + key, n=num.signed(int(round(new - old))), **params))


def _named(old, new, key):
    was, now = {key(x): x for x in old}, {key(x): x for x in new}
    return [was[k] for k in was if k not in now], [now[k] for k in now if k not in was], \
        [(was[k], now[k]) for k in now if k in was and was[k] != now[k]]


def _statuses(tr, out, a, b):
    gone, came, changed = _named(a.statuses, b.statuses, lambda s: s.sid)
    out += [tr("fight.change.status_off", name=ef.shown_name(s)) for s in gone if s.active]
    out += [tr("fight.change.status_on", name=ef.shown_name(s)) for s in came if s.active]
    for old, new in changed:
        if old.active != new.active:
            out.append(tr("fight.change.status_on" if new.active else "fight.change.status_off",
                          name=ef.shown_name(new if new.active else old)))
        elif ef.mark_of(old) != ef.mark_of(new):
            out.append(tr("fight.change.status_count", name=old.name, old=ef.mark_of(old).strip() or "\u00d71",
                          new=ef.mark_of(new).strip() or "\u00d71"))
        elif old.remaining != new.remaining:
            out.append(tr("fight.change.status_rounds", name=new.name, old=old.remaining, new=new.remaining))


def _things(tr, out, a, b):
    gone, came, changed = _named(a.items, b.items, lambda i: i.iid)
    out += [tr("fight.change.thing_off", name=i.name) for i in gone]
    out += [tr("fight.change.thing_on", name=i.name) for i in came]
    for old, new in changed:
        rows = []
        _delta(tr, rows, "count", old.quantity, new.quantity, name=new.name)
        if old.usage is not None and new.usage is not None:
            _delta(tr, rows, "charges", old.usage.charges_current, new.usage.charges_current, name=new.name)
        if old.hp_current is not None and new.hp_current is not None:
            _delta(tr, rows, "thing_hp", old.hp_current, new.hp_current, name=new.name)
        out += rows or [tr("fight.change.thing", name=new.name)]
    for old, new in _named(a.pools, b.pools, lambda p: p.pid)[2]:
        _delta(tr, out, "pool", old.current, new.current, name=new.name)


def _creatures(tr, out, a, b):
    """Package 89A: what happened to a creature, under its name."""
    gone, came, changed = _named(a.creatures, b.creatures, lambda c: c.cid)
    out += [tr("fight.change.creature_off", name=c.name) for c in gone]
    out += [tr("fight.change.creature_on", name=c.name) for c in came]
    for old, new in changed:
        rows = []
        _delta(tr, rows, "hp", old.hp_current, new.hp_current)
        _delta(tr, rows, "balance", old.balance_current, new.balance_current)
        _delta(tr, rows, "actions", -old.actions_used, -new.actions_used)
        _delta(tr, rows, "reactions", -old.reactions_used, -new.reactions_used)
        _statuses(tr, rows, old, new)
        _delta(tr, rows, "rounds_left", old.rounds_left, new.rounds_left)
        if old.active != new.active:
            rows.append(tr("fight.change.creature_live" if new.active else "fight.change.creature_ended"))
        if old.attacks_made != new.attacks_made:
            rows.append(tr("fight.change.series", old=old.attacks_made, new=new.attacks_made))
        _delta(tr, rows, "pieces", old.count, new.count)
        if not rows and old.throws_made == new.throws_made:
            rows.append(tr("fight.change.creature_card"))
        out += [tr("fight.change.creature", name=new.name, what=x) for x in rows]


def changes(tr, a, b):
    """The differences from the character a to the character b as short texts."""
    out = []
    with rd.using(b):
        _delta(tr, out, "actions", action_cmds.actions_current(a), action_cmds.actions_current(b))
        _delta(tr, out, "hp", a.hp_current, b.hp_current)
        for field, key in POOLS[:2]:
            _delta(tr, out, key, getattr(a, field), getattr(b, field))
        _delta(tr, out, "mana", a.mana.current, b.mana.current)
        _statuses(tr, out, a, b)
        _delta(tr, out, "reactions", reaction_cmds.reactions_current(a), reaction_cmds.reactions_current(b))
        for field, key in POOLS[2:]:
            _delta(tr, out, key, getattr(a, field), getattr(b, field))
        _delta(tr, out, "pain", dv.pain_total(a), dv.pain_total(b))
        _delta(tr, out, "morale", dv.morale_bonus(a), dv.morale_bonus(b))
        gone, came, _changed = _named(a.injuries, b.injuries, lambda j: j.jid)
        out += [tr("fight.change.injury_off", name=injury_words.shown(tr, j.name)) for j in gone]
        out += [tr("fight.change.injury_on", name=injury_words.shown(tr, j.name)) for j in came]
        if a.combat_round != b.combat_round and a.in_combat and b.in_combat:
            out.append(tr("fight.change.round", old=a.combat_round, new=b.combat_round))
        if a.in_combat != b.in_combat:
            out.append(tr("fight.change.fight_on" if b.in_combat else "fight.change.fight_off"))
        for level, pool in sorted(b.slots.items()):
            if level in a.slots:
                _delta(tr, out, "slot", a.slots[level].current, pool.current, name=level)
        for name, pool in sorted(b.resources.items()):
            if name in a.resources:
                _delta(tr, out, "pool", a.resources[name].current, pool.current, name=name)
        _things(tr, out, a, b)
        _creatures(tr, out, a, b)
        for field, key in NUMBERS:
            _delta(tr, out, key, getattr(a, field), getattr(b, field))
        _delta(tr, out, "moves", a.moves_round, b.moves_round)
        if a.iterative_count != b.iterative_count:
            out.append(tr("fight.change.series", old=a.iterative_count, new=b.iterative_count))
        if not out and a.round_uses.get(DAMAGE, 0) != b.round_uses.get(DAMAGE, 0):
            out.append(tr("fight.change.damage"))         # package 87A: a throw of a damage changes nothing else
        if not out and any(getattr(a, f) != getattr(b, f) for f in a.__dataclass_fields__ if f not in SILENT + ("creatures",)):
            out.append(tr("fight.change.sheet"))
    return tuple(out)


def brief(tr, line, lang, ch):
    """The same in the few words that fit into the column at the left; the result that was read says it all by itself."""
    return line.note or (journal_text.brief(line.entries[0], lang, ch) if line.entries else "") or title(tr, line, lang, ch)


def title(tr, line, lang, ch):
    """What was done, by the player's names: the journal line of the step."""
    text = journal_text.text(line.entries[0], lang, ch) if line.entries else journal_text.command_name(line.command, lang)
    return "%s \u00b7 %s" % (text, line.note) if line.note else text             # package 95R: what the throw gave


def view(session, tr):
    """The rows of the window, newest first: {"lid", "round", "what", "changes", "short", "cancelled", "back", "lost"}."""
    lang, ch = session.setting("language"), session.character
    rows = []
    for line in reversed(session.fight_lines()):
        did = changes(tr, line.before, line.after)
        now, then = session.fight_preview(line.lid)
        back = changes(tr, now, then)
        lost = []
        if not line.cancelled and line.after.combat_round != now.combat_round:
            if line.before.actions_current != line.after.actions_current \
                    or line.before.reactions_current != line.after.reactions_current:
                lost.append(tr("fight.lost.actions"))
            if line.before.iterative_count != line.after.iterative_count and line.command != "tick":
                lost.append(tr("fight.lost.series"))
        short = ", ".join(did[:SHOWN]) + (tr("fight.more", n=len(did) - SHOWN) if len(did) > SHOWN else "")
        rows.append({"lid": line.lid, "round": line.round, "what": title(tr, line, lang, ch), "changes": did,
                     "short": short, "cancelled": line.cancelled, "back": back, "lost": tuple(lost)})
    return tuple(rows)
