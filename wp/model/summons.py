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
from dataclasses import replace

from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.core import formula as fm
from wp.core.triggers import TriggerNote
from wp.model import summon_types as stt
from wp.model.character import Item
from wp.model.summon_types import Creature, CreatureAttack, CreatureLine, CreatureSkill

KIND = "summon_templates"
ENDED = "summon_ended"
SOURCE = "creature:"
_ZONES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "ac_zones.json")
with open(_ZONES, encoding="utf-8") as _f:
    CELLS = tuple(c for c in json.load(_f)["cells"] if c != "5")


def variables(ch):
    return {"level": ch.level, "lvl": ch.level}


def value(ch, text):
    """A card number now ("" = None: not set)."""
    t = str(text if text is not None else "").strip()
    if not t:
        return None
    try:
        return fm.evaluate(t, variables(ch))
    except (fm.FormulaError, TypeError, ValueError, ZeroDivisionError):
        return 0


def valid(text):
    """A formula check for the commands: "" or a number / formula of level / lvl."""
    t = str(text if text is not None else "").strip()
    if not t:
        return True
    try:
        fm.evaluate(t, {"level": 1, "lvl": 1})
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


def bonuses(ch, cr):
    ctx = variables(ch)
    out = [e.as_bonus(f.title or f.fid, ctx) for f in cr.feats for e in f.effects]
    out += list(ef.bonuses_from(cr.statuses, ctx))
    if cr.tier == stt.COMPANION:
        for it in cr.inventory:
            if it.equipped or it.in_hands:
                out += _item_bonuses(it, ctx)
    return tuple(out)


def _plus(ch, text, bs, *targets):
    v = value(ch, text)
    if v is None:
        return None
    return v + sum(bo.total(bs, t) for t in targets)


def hp_max(ch, cr):
    return _plus(ch, cr.hp_max, bonuses(ch, cr), "hp_max") or 0


def down(ch, cr):
    """HP 0 or below: the card is highlighted red (never removed)."""
    return cr.hp_current <= 0


def numbers(ch, cr):
    bs = bonuses(ch, cr)
    ac_b = bo.total(bs, bo.AC)
    base = value(ch, cr.ac)
    cells = {c: (value(ch, cr.ac_cells[c]) if c in cr.ac_cells else base) for c in CELLS}
    cells = {c: (None if v is None else v + ac_b) for c, v in cells.items()}
    bab = value(ch, cr.bab) if cr.tier == stt.COMPANION else None
    attacks = []
    for a in cr.attacks:
        n = value(ch, a.bonus)
        if a.from_bab and bab is not None:
            n = (n or 0) + bab
        if n is not None:
            n += bo.total(bs, bo.ATTACK)
        attacks.append({"name": a.name, "text": a.text, "kind": a.kind, "bonus": n, "damage": a.damage})
    return {"ac_cells": cells, "touch": value(ch, cr.touch), "flat_footed": value(ch, cr.flat_footed),
            "saves": {k: _plus(ch, cr.saves.get(k, ""), bs, bo.SAVE, bo.SAVE_PREFIX + k) for k in stt.SAVES},
            "cmd": _plus(ch, cr.cmd, bs, bo.CMD), "cmb": _plus(ch, cr.cmb, bs, bo.CMB),
            "speeds": {k: _plus(ch, v, bs, bo.SPEED) for k, v in cr.speeds.items()},
            "hp_max": hp_max(ch, cr), "bab": bab, "attacks": tuple(attacks),
            "skills": tuple((s.name, (value(ch, s.bonus) or 0) + bo.total(bs, bo.SKILL, skill=s.name))
                            for s in cr.skills)}


# ------------------------------------------------------------------ view
def block(ch, cr):
    n = numbers(ch, cr)
    hp_top = n["hp_max"]
    head = {"id": cr.cid, "name": cr.name, "picture": cr.picture, "hp": cr.hp_current, "hp_max": hp_top,
            "hp_fraction": (max(0, min(cr.hp_current, hp_top)) / hp_top) if hp_top > 0 else 0.0,
            "down": down(ch, cr), "active": cr.active, "rounds": cr.rounds, "rounds_left": cr.rounds_left,
            "tier": cr.tier, "origin_kind": cr.origin_kind, "origin": cr.origin, "template": cr.template,
            "module": cr.module}
    defence = {"ac_cells": n["ac_cells"], "touch": n["touch"], "flat_footed": n["flat_footed"], "saves": n["saves"],
               "cmd": n["cmd"], "other": tuple((d.name, d.value) for d in cr.defences)}
    attack = {"cmb": n["cmb"], "bab": n["bab"], "melee": tuple(a for a in n["attacks"] if a["kind"] == stt.MELEE),
              "ranged": tuple(a for a in n["attacks"] if a["kind"] == stt.RANGED),
              "other": tuple((o.name, o.value) for o in cr.offences), "speeds": n["speeds"]}
    abilities = tuple({"id": f.fid, "name": f.title, "text": f.text,
                       "charges": None if f.usage is None else (f.usage.charges_current, f.usage.charges_max)}
                      for f in cr.feats)
    statuses = tuple({"id": s.sid, "name": s.name, "active": ef.is_effective(s)} for s in cr.statuses)
    companion = None
    if cr.tier == stt.COMPANION:
        companion = {"inventory": tuple((it.iid, it.name, bool(it.equipped or it.in_hands)) for it in cr.inventory),
                     "gear": cr.gear, "proficiency": cr.proficiency}
    return {"head": head, "defence": defence, "attack": attack, "skills": n["skills"], "abilities": abilities,
            "statuses": statuses, "companion": companion, "notes": cr.notes}


def status_rows(ch):
    """The statuses block rows: (id, name, rounds left or None, active, down); a creature with rounds shows
    "Prizyv X (N raundov)", one without rounds shows while it is active."""
    return tuple((c.cid, c.name, c.rounds_left if c.rounds else None, c.active, down(ch, c)) for c in ch.creatures
                 if c.active or c.rounds)


def view(ch):
    return {"creatures": tuple(block(ch, c) for c in ch.creatures), "status_rows": status_rows(ch),
            "reminders": tuple((n.nid, n.text) for n in ch.trigger_notes if n.tid == ENDED and not n.handled)}


# ------------------------------------------------------------------ template <-> creature
def _lines(rows):
    return tuple(CreatureLine(str(r.get("name", "")), str(r.get("value", ""))) for r in rows or ())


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
                                     str(a.get("bonus", "")), str(a.get("damage", "")), bool(a.get("from_bab", False)))
                      for a in e.get("attacks", ())),
        skills=tuple(CreatureSkill(str(s.get("name", "")), str(s.get("bonus", "0"))) for s in e.get("skills", ())),
        defences=_lines(e.get("defences")), offences=_lines(e.get("offences")),
        feats=tuple(_ability(i, a) for i, a in enumerate(e.get("abilities", ()))),
        statuses=tuple(_status(s) for s in e.get("statuses", ())),
        rounds=rounds, rounds_left=int(e.get("rounds_left", rounds) or 0), active=bool(e.get("active", True)),
        bab=str(e.get("bab", "")), inventory=tuple(_item(i, d) for i, d in enumerate(e.get("inventory", ()))),
        gear=bool(e.get("gear", False)), proficiency=str(e.get("proficiency", "")), notes=str(e.get("notes", "")))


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
                        "from_bab": a.from_bab} for a in cr.attacks],
           "skills": [{"name": s.name, "bonus": s.bonus} for s in cr.skills],
           "defences": [{"name": d.name, "value": d.value} for d in cr.defences],
           "offences": [{"name": d.name, "value": d.value} for d in cr.offences],
           "abilities": [dict({"id": f.fid, "name": f.title, "text": f.text,
                               "effects": [effect_form.to_data(x) for x in f.effects]},
                              **({"usage": _usage(f.usage)} if f.usage else {})) for f in cr.feats]}
    if cr.module:
        out["module"] = cr.module
    if cr.tier == stt.COMPANION:
        out.update(bab=cr.bab, gear=cr.gear, proficiency=cr.proficiency,
                   inventory=[{"id": it.iid, "name": it.name, "armor": it.armor, "equipped": it.equipped}
                              for it in cr.inventory])
    return out


# ------------------------------------------------------------------ zero initiative
def tick(ch):
    """Active creatures with rounds lose 1; at 0: inactive + a reminder (nothing deleted)."""
    out, notes, counter, ended = [], list(ch.trigger_notes), ch.trigger_counter, []
    from wp.model import trigger_view as tv
    for c in ch.creatures:
        if c.active and c.rounds and c.rounds_left > 0:
            left = c.rounds_left - 1
            if left <= 0:
                counter += 1
                notes.append(TriggerNote("%s%d" % (tv.NOTE_PREFIX, counter), SOURCE + c.cid, ENDED, "zero_initiative",
                                         c.name))
                ended.append(c.cid)
                c = replace(c, rounds_left=0, active=False)
            else:
                c = replace(c, rounds_left=left)
        out.append(c)
    if not ch.creatures:
        return ch, ()
    return replace(ch, creatures=tuple(out), trigger_notes=tuple(notes), trigger_counter=counter), tuple(ended)

