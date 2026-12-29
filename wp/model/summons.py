"""The summons, computed on read (package 48 P3, RULES/summons.md [OWNER]; records: model/summon_types.py).

value(ch, text): a card number: a plain number or a formula of the OWNER's level (variables level and lvl); a broken
    formula reads 0 (a view never raises). The owner's class level bonuses are computed here and never stored.
bonuses(ch, cr): the typed bonuses of the card's sources: its special abilities (Feat effects), its ACTIVE statuses
    and, for a companion, its equipped inventory items (the armor bonus as an armor AC bonus, plus the item effects
    of the acting tab): barding gives AC through sources. Stacking as on the sheet (core/bonuses.py).
numbers(ch, cr): the card numbers: AC per cell (the cells of rules_data/ac_zones.json; a cell's own value or the
    base AC, + the AC bonuses), touch, flat-footed, saves, CMD, CMB, speeds, HP max, BAB, the attacks, the skills.
view(ch): the view "summons": one block per creature shaped for the Lite window (head + the tabs defence / attack /
    skills) and the statuses rows ("Prizyv X (N raundov)").
from_entry(entry, cid) / entry_of(cr): a template (catalog kind summon_templates, plain JSON) <-> a Creature.
tick(ch): the zero-initiative phase: an active creature with rounds loses 1; at 0 it becomes INACTIVE and a reminder
    (TriggerNote, tid summon_ended) is added; nothing is deleted.
"""
import json
import os
from dataclasses import fields, replace

from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.core import formula as fm
from wp.core import pain as pn
from wp.core.triggers import TriggerNote
from wp.model import body_view as body
from wp.model import creature_ac as cac
from wp.model import creature_bond as cb
from wp.model import creature_gear as cg
from wp.model import creature_live as cl
from wp.model import iterative as itv
from wp.model import size_view as sv
from wp.model import status_kinds
from wp.model import summon_types as stt
from wp.model.character import ABILITIES, Item
from wp.model.summon_types import Creature, CreatureAttack, CreatureLine, CreatureSkill
from wp.rules_data import rules as rd

KIND = "summon_templates"
ATTACK_MORE = {f.name: f.default for f in fields(CreatureAttack) if f.name in (
    "dtype", "actions", "touch", "save", "dc", "crit_range", "crit_mult", "note", "spends", "bursts", "when")}     # package 89A
OWNED = {f.name: f.default for f in fields(Creature) if f.name in (
    "keeps", "single", "shares", "weight_off", "size", "bigger", "gear_if", "apart", "every_turn", "most",
    "loses_dex", "cr")}          # package 89B
ENDED = "summon_ended"
TURN = "creature_turn"
PAY = "status_payment"
HELD = "creature_rounds"
SOURCE = "creature:"
_ZONES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "ac_zones.json")
with open(_ZONES, encoding="utf-8") as _f:
    CELLS = tuple(c for c in json.load(_f)["cells"] if c != "5")


def without(notes, *kinds):
    """The reminders without the open ones of these kinds: they spoke of a round that is over."""
    return [n for n in notes if n.tid not in kinds or n.handled]


def value(ctx, text):
    """A card number now ("" = None: not set)."""
    t = str(text if text is not None else "").strip()
    return cl.evaluate(ctx, t) if t else None


def valid(text):
    """A formula check for the commands: "" or a number / a formula (core/formula.py)."""
    t = str(text if text is not None else "").strip()
    if not t:
        return True
    try:
        fm.validate(t)
        return True
    except (fm.FormulaError, TypeError, ValueError, ZeroDivisionError):
        return False


def find(ch, cid):
    return next((c for c in ch.creatures if c.cid == cid), None)


# ------------------------------------------------------------------ sources
def _item_bonuses(it, ctx):
    out = [bo.Bonus(int(it.armor), bo.ARMOR, bo.AC, source=it.iid)] if it.armor else []
    tab = it.effects_on if it.activated else it.effects_off
    return out + [e.as_bonus(it.iid, ctx) for e in tab]


def mind(ch, cr):
    """Package 95 [OWNER]: with their ticks the morale of the owner (as it acts on him now) and its own pain, both on every roll."""
    out = [bo.morale(body.morale_bonus(ch))] if cr.morale_on else []
    return out + ([pn.penalty_bonus(cr.pain)] if cr.pain_on else [])


def bonuses(ch, cr, ctx=None):
    ctx = cl.Context(ch, cr) if ctx is None else ctx
    out = [e.as_bonus(f.title or f.fid, ctx) for f in cr.feats for e in f.effects]
    out += list(ef.bonuses_from(cr.statuses, ctx))
    out += cg.bonuses(ch, cr, ctx)
    out += cb.bonuses(ch, cr) if cr.bond else ()
    hide = cg.natural_more(ch, cr, ctx)
    out += [bo.Bonus(hide, bo.FLAT, bo.AC, source=cg.HIDE)] if hide else []
    out += mind(ch, cr)
    if cr.tier == stt.COMPANION:
        for it in cr.inventory:
            if it.equipped or it.in_hands:
                out += _item_bonuses(it, ctx)
    return tuple(out)


def _plus(ctx, text, bs, *targets):
    return _with(value(ctx, text), bs, *targets)


def _with(v, bs, *targets, more=0):
    return None if v is None else v + more + sum(bo.total(bs, t) for t in targets)


def _max(ch, cr, text, target):
    """A maximum of the card as it is now (the effects aim at it as sheet targets, not as typed bonuses)."""
    ctx = cl.Context(ch, cr)
    more = [e.resolve(ctx) for f in cr.feats for e in f.effects if e.target == target]
    more += [e.resolve(ctx) for s in cr.statuses if ef.is_effective(s) for e in s.effects if e.target == target]
    more += [e.resolve(ctx) for _n, e in cg.shared(ch, cr) if e.target == target]
    return max(0, (value(ctx, text) or 0) + sum(more))


def hp_max(ch, cr):
    cr = cl.live(ch, cr)
    return cb.lifted(ch, cr, cb.HP, _max(ch, cr, cr.hp_max, "hp_max"))


def balance_max(ch, cr):
    """0 = the creature has no balance."""
    cr = cl.live(ch, cr)
    return _max(ch, cr, cr.balance, "balance_max") if str(cr.balance).strip() else 0


def down(ch, cr):
    """HP 0 or below: the card is highlighted red (never removed); a card without a number of HP is not down."""
    return cr.hp_current <= 0 and hp_max(ch, cr) > 0


def actions_max(ch, cr):
    """Its own actions a round (package 89A A4): of a player (package 93, Q611), or its own number; 0 = the owner spends his own."""
    cr = cl.live(ch, cr)
    base = int(rd.const("actions.base", ch)) if cr.actions is None else max(0, int(cr.actions))
    return base + sum(int(e.resolve()) for s in cr.statuses if ef.is_effective(s) for e in s.effects
                      if e.target == "actions_max") if base else 0


def actions_left(ch, cr):
    return max(0, actions_max(ch, cr) - cr.actions_used)


def reactions_max(ch, cr):
    """Its own reactions a round (package 93): 1 like a player, or its own number."""
    cr = cl.live(ch, cr)
    base = int(rd.default("new.reactions")) if cr.reactions is None else max(0, int(cr.reactions))
    return max(0, base + sum(int(e.resolve()) for s in cr.statuses if ef.is_effective(s) for e in s.effects if e.target == "reactions"))


def reactions_left(ch, cr):
    return max(0, reactions_max(ch, cr) - cr.reactions_used)


def acts(ch, cr):
    """Are its actions and reactions shown: always, but of a reference card only when it says a number or has an attack that costs."""
    live = cl.live(ch, cr)
    return live.card != stt.REFERENCE or bool(live.actions or live.reactions) or any(a.actions and a.bonus for a in live.attacks if live.actions is None)


def penalty(ch, cr, group=None):
    """The place of the next attack in the creature's OWN row of attacks (the step and the factors are the rule)."""
    if ef.ignores_iterative(cr.statuses):
        return 0
    return itv.factor(cr.attacks_made, ch) * min(0, int(ch.rules_settings.iterative_step))


def _damage(ch, cr, ctx, a):
    """The dice of a blow of its card for the size of now (queue task 40)."""
    return cg.sized(ch, cr, ctx, cl.dice(ctx, a.damage), sv.NATURAL if a.kind == stt.MELEE else a.kind)


def attack_rows(ch, cr, bs, ctx, bab, raised=0):
    out = []
    lines = [(a, None) for a in cr.attacks if there(ctx, a)] + [(a, n) for a, n in cg.weapon_rows(ch, cr, ctx, bab)]
    for a, ready in lines:
        n = value(ctx, a.bonus) if ready is None else ready
        if a.from_bab and bab is not None:
            n = (n or 0) + bab
        elif n is not None and ready is None:
            n += raised                        # package 88: the BAB inside its number grows with the bond
        base, more = n, bo.total(bo.for_kind(bs, a.kind), bo.ATTACK)
        burst = a.bursts or a.spends and n is None and bool(a.damage)      # no roll to hit: the damage itself uses it up
        out.append({"name": a.name, "text": a.text, "kind": a.kind, "bonus": None if n is None else n + more,
                    "damage": _damage(ch, cr, ctx, a) if ready is None and n is not None else cl.dice(ctx, a.damage), "base": base, "more": more if n is not None else 0,
                    "damage_more": bo.total(bs, bo.DAMAGE), "dtype": a.dtype, "actions": int(a.actions), "touch": a.touch,
                    "save": a.save, "dc": value(ctx, a.dc), "note": cl.dice(ctx, a.note), "spends": a.spends and not burst, "bursts": burst,
                    "crit_range": a.crit_range or rd.const("dice.d20_faces", ch),
                    "crit_mult": a.crit_mult or rd.const("attack.default_crit_mult", ch)})
    return tuple(out)


def numbers(ch, cr):
    cr = cl.live(ch, cr)
    ctx = cl.Context(ch, cr)
    bs = bonuses(ch, cr, ctx)
    own = value(ctx, cr.bab)
    bab = cb.lifted(ch, cr, cb.BAB, own)
    raised = bab - own if own is not None else 0
    return {**cac.numbers(ch, cr, ctx, bs, value, CELLS),
            "saves": {k: _with(cb.lifted(ch, cr, k, value(ctx, cr.saves.get(k, ""))), bs, bo.SAVE, bo.SAVE_PREFIX + k) for k in stt.SAVES},
            "cmd": _with(value(ctx, cr.cmd), bs, bo.CMD, more=raised), "cmb": _with(value(ctx, cr.cmb), bs, bo.CMB, more=raised),
            "speeds": {k: _plus(ctx, v, bs, bo.SPEED) for k, v in cr.speeds.items() if value(ctx, v) or not str(v).strip()},
            "hp_max": hp_max(ch, cr), "bab": bab, "attacks": attack_rows(ch, cr, bs, ctx, bab, raised),
            "skills": tuple((s.name, (value(ctx, s.bonus) or 0) + bo.total(bs, bo.SKILL, skill=s.name))
                            for s in cr.skills)}


# ------------------------------------------------------------------ view
def block(ch, cr):
    n = numbers(ch, cr)
    cr, ctx = cl.live(ch, cr), cl.Context(ch, cr)
    hp_top = n["hp_max"]
    head = {"id": cr.cid, "name": cr.name, "picture": cr.picture, "hp": cr.hp_current, "hp_max": hp_top,
            "hp_fraction": (max(0, min(cr.hp_current, hp_top)) / hp_top) if hp_top > 0 else 0.0,
            "down": down(ch, cr), "active": cr.active, "rounds": cr.rounds, "rounds_left": cr.rounds_left,
            "tier": cr.tier, "origin_kind": cr.origin_kind, "origin": cr.origin, "template": cr.template,
            "module": cr.module, "actions": actions_left(ch, cr), "actions_max": actions_max(ch, cr),
            "reactions": reactions_left(ch, cr), "reactions_max": reactions_max(ch, cr), "acts": acts(ch, cr),
            "attacks_made": cr.attacks_made, "penalty": penalty(ch, cr), "card": cr.card, "keeps": bool(cr.keeps), "count": cr.count, "most": value(ctx, cr.most),
            "balance": cr.balance_current, "balance_max": balance_max(ch, cr), "link": cr.link, "cr": cr.cr,
            "bond": getattr(cb.carrier(ch, cr), "title", ""), "morale_on": cr.morale_on, "pain_on": cr.pain_on, "pain": cr.pain,
            "morale": body.morale_bonus(ch),
            "changed": cl.differs(ch, cr), "temp_hp": cl.temp_hp(ch, cr),
            "stats": {k: v for k, v in ((a, value(ctx, cr.stats.get(a, ""))) for a in ABILITIES) if v is not None}}
    defence = {**{k: n[k] for k in cac.KEYS}, "saves": n["saves"], "cmd": n["cmd"], "other": tuple((d.name, cl.dice(ctx, d.value)) for d in cr.defences if there(ctx, d)),
               "held": tuple(sorted(cg.held(ch, cr, ctx).items())) if cr.shares else ()}
    attack = {"cmb": n["cmb"], "bab": n["bab"], "attacks": n["attacks"],
              "melee": tuple(a for a in n["attacks"] if a["kind"] == stt.MELEE),
              "ranged": tuple(a for a in n["attacks"] if a["kind"] == stt.RANGED),
              "other": tuple((o.name, cl.dice(ctx, o.value)) for o in cr.offences if there(ctx, o)), "speeds": n["speeds"]}
    abilities = tuple({"id": f.fid, "name": f.title, "text": cl.dice(ctx, f.text),
                       "charges": None if f.usage is None else (f.usage.charges_current, f.usage.charges_max)}
                      for f in cr.feats)
    statuses = tuple({"id": s.sid, "name": s.name, "active": ef.is_effective(s), "mark": ef.mark_of(s),
                      "rounds": s.remaining if s.active and s.duration == ef.TICKS else None, "note": s.note, "stacks": s.stacks,
                      "tone": status_kinds.tone_of(ch, s)}
                     for s in cr.statuses)
    companion = None
    if cr.tier == stt.COMPANION:
        companion = {"inventory": tuple((it.iid, it.name, bool(it.equipped or it.in_hands)) for it in cr.inventory),
                     "gear": cr.gear, "proficiency": cr.proficiency}
    head["things"] = tuple((it.iid, it.name) for it in cr.inventory)
    head["gear"] = geared(ch, cr)
    head["presses"] = tuple(cg.press_row(ch, cr, f, a, n) for f, a in cg.mode_buttons(ch, cr))
    return {"head": head, "defence": defence, "attack": attack, "skills": n["skills"], "abilities": abilities,
            "statuses": statuses, "companion": companion, "notes": cr.notes}


def status_rows(ch):
    """The statuses block rows: (id, name, rounds left or None, active, down); a creature with rounds shows
    "Prizyv X (N raundov)", one without rounds shows while it is active."""
    return tuple((c.cid, c.name, c.rounds_left if c.rounds else None, c.active, down(ch, c)) for c in ch.creatures
                 if (c.active or c.rounds) and c.card != stt.REFERENCE)


def view(ch):
    return {"creatures": tuple(block(ch, c) for c in ch.creatures), "status_rows": status_rows(ch),
            "reminders": tuple((n.nid, n.text) for n in ch.trigger_notes if n.tid == ENDED and not n.handled)}


# ------------------------------------------------------------------ template <-> creature
def _lines(rows):
    return tuple(CreatureLine(str(r.get("name", "")), str(r.get("value", "")), str(r.get("when", ""))) for r in rows or ())


def _line_data(rows):
    return [dict({"name": r.name, "value": r.value}, **({"when": r.when} if r.when else {})) for r in rows]


def there(ctx, x):
    """Is this line of the card there now (package 89B: a talent brings it)?"""
    return not x.when or (value(ctx, x.when) or 0) > 0


def geared(ch, cr):
    """May it use the things of the owner?"""
    cr = cl.live(ch, cr)
    return bool(cr.gear or cr.gear_if and (value(cl.Context(ch, cr), cr.gear_if) or 0) > 0)


def _ability(i, a):
    from wp.model import races
    feat = races.ability_feat("", dict(a, id=a.get("id") or "ab%d" % (i + 1)), source="summon")
    return feat


def _status(s):
    from wp.model import races
    return races._status("", s, source="summon")


def _item(i, d):
    return Item(iid=d.get("id") or "it%d" % (i + 1), name=str(d.get("name", "")), armor=int(d.get("armor", 0)),
                equipped=bool(d.get("equipped", False)))


def from_entry(entry, cid=""):
    """A Creature from a template entry (or the fields of create_creature)."""
    e = dict(entry or {})
    rounds = int(e.get("rounds", 0) or 0)
    return Creature(
        cid=cid, name=str(e.get("name", "")), picture=str(e.get("picture", "")),
        tier=str(e.get("tier", stt.SIMPLE)), origin_kind=str(e.get("origin_kind", "own")),
        origin=str(e.get("origin", "")), template=str(e.get("template", "")), module=str(e.get("module", "")),
        hp_max=str(e.get("hp_max", "0")), hp_current=int(e.get("hp_current", 0) or 0), ac=str(e.get("ac", "10")),
        ac_cells={str(k): str(v) for k, v in dict(e.get("ac_cells", {})).items()},
        touch=str(e.get("touch", "")), flat_footed=str(e.get("flat_footed", "")),
        saves={k: str(v) for k, v in dict(e.get("saves", {})).items()}, cmd=str(e.get("cmd", "")),
        cmb=str(e.get("cmb", "")), speeds={str(k): str(v) for k, v in dict(e.get("speeds", {})).items()},
        attacks=tuple(CreatureAttack(str(a.get("name", "")), str(a.get("text", "")), str(a.get("kind", stt.MELEE)),
                                     str(a.get("bonus", "")), str(a.get("damage", "")), bool(a.get("from_bab", False)),
                                     **{k: type(d)(a[k]) for k, d in ATTACK_MORE.items() if k in a})
                      for a in e.get("attacks", ())),
        skills=tuple(CreatureSkill(str(s.get("name", "")), str(s.get("bonus", "0"))) for s in e.get("skills", ())),
        defences=_lines(e.get("defences")), offences=_lines(e.get("offences")),
        feats=tuple(_ability(i, a) for i, a in enumerate(e.get("abilities", ()))),
        statuses=tuple(_status(s) for s in e.get("statuses", ())),
        rounds=rounds, rounds_left=int(e.get("rounds_left", rounds) or 0), active=bool(e.get("active", True)),
        bab=str(e.get("bab", "")), inventory=tuple(_item(i, d) for i, d in enumerate(e.get("inventory", ()))),
        gear=bool(e.get("gear", False)), proficiency=str(e.get("proficiency", "")), notes=str(e.get("notes", "")),
        actions=None if e.get("actions") in (None, "") else int(e["actions"]), balance=str(e.get("balance", "")),
        reactions=None if e.get("reactions") in (None, "") else int(e["reactions"]),
        stats={str(k): str(v) for k, v in dict(e.get("stats", {})).items() if str(v).strip()},
        card=str(e.get("card", "")), link=str(e.get("link", "")),
        pay={str(k): str(v) for k, v in dict(e.get("pay", {})).items()},
        **{k: type(d)(e[k]) for k, d in OWNED.items() if k in e})


def _usage(u):
    return None if u is None else {"charges": u.charges_max, "recharge": u.recharge}


def entry_of(cr, name=""):
    """The template entry of a card (save_as_template): the card fields, not its current state."""
    from wp.model import effect_form
    out = {"name": name or cr.name, "picture": cr.picture, "tier": cr.tier, "origin_kind": cr.origin_kind,
           "origin": cr.origin, "hp_max": cr.hp_max, "ac": cr.ac, "ac_cells": dict(cr.ac_cells), "touch": cr.touch,
           "flat_footed": cr.flat_footed, "saves": dict(cr.saves), "cmd": cr.cmd, "cmb": cr.cmb,
           "speeds": dict(cr.speeds), "rounds": cr.rounds, "notes": cr.notes,
           "attacks": [{"name": a.name, "text": a.text, "kind": a.kind, "bonus": a.bonus, "damage": a.damage,
                        "from_bab": a.from_bab, **{k: getattr(a, k) for k, d in ATTACK_MORE.items() if getattr(a, k) != d}}
                       for a in cr.attacks],
           "skills": [{"name": s.name, "bonus": s.bonus} for s in cr.skills],
           "defences": _line_data(cr.defences),
           "offences": _line_data(cr.offences),
           "abilities": [dict({"id": f.fid, "name": f.title, "text": f.text,
                               "effects": [effect_form.to_data(x) for x in f.effects]},
                              **({"usage": _usage(f.usage)} if f.usage else {})) for f in cr.feats]}
    out.update({k: v for k, v in (("module", cr.module), ("balance", cr.balance), ("stats", dict(cr.stats)),
                                  ("card", cr.card), ("pay", dict(cr.pay))) if v})
    out.update({k: getattr(cr, k) for k, d in OWNED.items() if getattr(cr, k) != d})
    if cr.actions is not None:
        out["actions"] = cr.actions
    if cr.reactions is not None:
        out["reactions"] = cr.reactions
    if cr.tier == stt.COMPANION:
        out.update(bab=cr.bab, gear=cr.gear, proficiency=cr.proficiency,
                   inventory=[{"id": it.iid, "name": it.name, "armor": it.armor, "equipped": it.equipped}
                              for it in cr.inventory])
    return out


# ------------------------------------------------------------------ zero initiative
def _rounds_held(ch):
    """Package 91: something the owner has keeps the rounds of his creatures from running out (effect target creature_rounds)."""
    from wp.model import blocks as blk
    from wp.model import derived_view as dv
    rows = [e for _x, e in blk.active_effects(ch) if e.target == HELD] if ch.creatures else ()
    return bool(rows) and any(e.applies(dv.context(ch)) for e in rows)


def tick(ch):
    """Active creatures with rounds lose 1; at 0: inactive + a reminder (nothing deleted)."""
    out, notes, counter, ended = [], list(ch.trigger_notes), ch.trigger_counter, []
    from wp.model import trigger_view as tv
    held = _rounds_held(ch)
    for c in ch.creatures:
        if c.active and ch.in_combat and cl.live(ch, c).every_turn:        # package 89B: "at the start of his turn"
            counter += 1
            notes = [n for n in notes if (n.tid, n.source) != (TURN, SOURCE + c.cid) or n.handled]
            notes.append(TriggerNote("%s%d" % (tv.NOTE_PREFIX, counter), SOURCE + c.cid, TURN, "zero_initiative",
                                     "trigger.creature_turn", target="%s x%d" % (c.name, c.count)))
        if c.active and c.rounds and c.rounds_left > 0:
            left = c.rounds_left - (0 if held else 1)
            if left <= 0:
                counter += 1
                notes.append(TriggerNote("%s%d" % (tv.NOTE_PREFIX, counter), SOURCE + c.cid, ENDED, "zero_initiative",
                                         "trigger.summon_ended", target=c.name))
                ended.append(c.cid)
                c = replace(c, rounds_left=0, active=False)
            else:
                c = replace(c, rounds_left=left)
        out.append(c)
    notes = without(notes, PAY)
    for s in ch.statuses:                      # package 89B: a status paid in rounds says it one round before
        if ch.in_combat and ef.is_effective(s) and s.pay_every and s.charge_per_round:
            pool = next((p.name for p in ch.pools if p.pid == s.charge_source), "")
            if ef.rounds_to_pay(s) == 1:
                counter += 1
                notes.append(TriggerNote("%s%d" % (tv.NOTE_PREFIX, counter), "status:" + s.sid, PAY, "zero_initiative",
                                         "combat.pay_soon", target="%s: %s %d" % (s.name, pool, s.charge_per_round)))
    if not ch.creatures and len(notes) == len(ch.trigger_notes) and counter == ch.trigger_counter:
        return ch, ()
    return replace(ch, creatures=tuple(out), trigger_notes=tuple(notes), trigger_counter=counter), tuple(ended)

