"""The beast of the eldrimancer (package 94B, owner 2026-12-28; the data: rules_data/beasts.json, read side model/beast.py).

- turn(ch): the start of the round in a fight (called by combat_cmds.tick): the tokens come, and when they are more than the level and
  the pressure is below 0 the beast comes by itself: he cannot refuse. What was done is a reminder; one undo with the tick.
- call_beast(entry): one by hand (the GM's word): the card with its dice thrown here (the first one is at its maximum), the pressure,
  the tokens, the status on the hero: one command.
- choose_beast(entry): the template of the next ones; it is remembered with the hero (char_settings screen_beast)."""
import json
from dataclasses import replace

from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import dice as dc
from wp.core import effects as ef
from wp.core.frozen import FrozenDict
from wp.core.triggers import TriggerNote
from wp.model import beast as bs

CHOSEN = "screen_beast"
SCORE_BASE, SCORE_STEP = 10, 2         # the modifier of an ability score: (score - 10) / 2
NAME, SAID, TURN = "beast.name", "beast.said", "beast.turn"


def chosen(ch):
    """The template the player chose: an entry, or {}."""
    text = ch.char_settings.get(CHOSEN, "")
    return json.loads(text) if text else {}


def con_mod(entry):
    con = str(dict(entry.get("stats") or {}).get("con", ""))
    return (int(con) - SCORE_BASE) // SCORE_STEP if con.lstrip("-").isdigit() else 0


def hit_points(entry):
    """(HP, the words "8+5+3+6"): the first die at its maximum, the others thrown, the constitution for every die. A template without
    dice keeps its own HP."""
    text = str(entry.get("hit_dice") or "")
    if not dc.valid(text):
        return entry.get("hp_max", "0"), str(entry.get("hp_max", "0"))
    d = dc.parse(text)
    rolled = [d.size] + ([x for x in dc.roll("%dd%d" % (d.count - 1, d.size)).dice] if d.count > 1 else [])
    more = con_mod(entry) * d.count + d.bonus
    return max(1, sum(rolled) + more), "+".join(str(x) for x in rolled) + ("%+d" % more if more else "")


def _named(ch, word):
    there = {c.name for c in ch.creatures}
    n = 1
    while (word if n == 1 else "%s %d" % (word, n)) in there:
        n += 1
    return word if n == 1 else "%s %d" % (word, n)


def _call(ch, r, entry):
    from wp.i18n import i18n
    entry = dict(entry or chosen(ch))
    hp, words = hit_points(entry)
    fields = {k: v for k, v in entry.items() if k not in ("id", "name_en", "sample", "module", "made", "abilities")}
    fields.update(name=_named(ch, i18n.t(NAME, i18n.BASE)), hp_max=str(hp), rounds=r["rounds"], tier="simple")
    new = REGISTRY["create_creature"](ch, fields=fields).state
    if new.in_combat:
        new = REGISTRY["set_morale"](new, delta=r["pressure"]).state
    new = replace(new, pools=tuple(replace(p, current=0) if p.pid == r["pool"] else p for p in new.pools))
    circle = bs.circle(ch, r)
    old = next((s for s in new.statuses if s.sid == r["status"]), None)
    if old is not None:                    # the bonus never adds up with itself: the same status, the larger circle
        was = max([int(e.value) for e in old.effects if ef.is_effective(old) and e.target in r["targets"] and str(e.value).isdigit()], default=0)
        mine = tuple(e for e in old.effects if e.target not in r["targets"])
        mine += tuple(ef.Effect(t, max(circle, was), btype=r["btype"]) for t in r["targets"])
        on = replace(ef.deactivate(old), effects=mine)
        new = replace(new, statuses=tuple(on if s.sid == old.sid else s for s in new.statuses))
        new = REGISTRY["activate_status"](new, sid=old.sid).state
    return new, {"name": new.creatures[-1].name, "hp": int(hp) if str(hp).isdigit() else hp, "dice": words, "pressure": r["pressure"],
                 "cid": new.creatures[-1].cid}


def _need(ch):
    r = bs.rule(ch)
    if r is None:
        raise CommandError("no beast", "not_found", values=("feats", "beast"))
    return r


@command
def call_beast(ch, entry=None):
    new, info = _call(ch, _need(ch), entry)
    return commit(new, "call_beast", "%s: %s" % (info["name"], info["dice"]), info)


@command
def choose_beast(ch, entry=None):
    _need(ch)
    return commit(replace(ch, char_settings=FrozenDict(dict(ch.char_settings, **{CHOSEN: json.dumps(dict(entry or {}), ensure_ascii=False)}))),
                  "choose_beast", "chosen", {"name": dict(entry or {}).get("name", "")})


def _note(ch, r, text, **params):
    n = ch.trigger_counter + 1
    from wp.i18n import i18n
    words = i18n.t(text, i18n.BASE, **params)
    return replace(ch, trigger_counter=n, trigger_notes=ch.trigger_notes + (
        TriggerNote("tn%d" % n, "feat:" + r["ability"], "beast", "zero_initiative", words),))


def turn(ch):
    """The start of the round of a fight."""
    r = bs.rule(ch)
    if r is None or not ch.in_combat or not any(p.pid == r["pool"] for p in ch.pools):
        return ch
    n = r["turn_low"] if bs.low(ch) else r["turn"]
    new = replace(ch, pools=tuple(replace(p, current=p.current + n) if p.pid == r["pool"] else p for p in ch.pools))
    have, need, low = bs.near(new)
    new = _note(new, r, TURN, n=have)
    if have < need or not low:
        return new
    new, info = _call(new, r, None)
    return _note(new, r, SAID, **{k: info[k] for k in ("name", "hp", "dice", "pressure")})
