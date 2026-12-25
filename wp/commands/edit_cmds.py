"""Edit-mode commands (package 16 A3, owner: "all of them, no limits"): create, change, rename and delete ANY sheet
value or record by command, WITHOUT rule limits (prices, caps, refusals of the play commands do not apply here).
They stay the only mutation path (D5) and are journaled (kind "edit"). Ids never change (D7): a rename edits the
name field; a new record without an id gets one made by the program.

- edit_sheet(**fields): any Character field except the journal and the collections below (numbers, flags, Pools,
  PainProfile, RulesSettings, the slots / resources / save dicts...). The abilities dict must keep the six
  abilities (package 45: refused abilities_incomplete).
- edit_ability(name, **fields): base / race / bonuses / damage / permanent of one ability. Package 61 (owner
  2026-12-10, RULES/stats.md "Ability damage lowers the balance"): a RISE of damage lowers the current balance by
  2 x the points, a rise of permanent (the ability drain) by 3 x; package 63 (Q440 changed): the part below 0 of
  the balance becomes OT and gives +1 pain, like a hit (resources.md "Balance").
- edit_rules(**fields): fields of rules_settings.
- add_entry(collection, record) / edit_entry(collection, oid, **fields) / remove_entry(collection, oid): one record of
  a collection (COLLECTIONS). Effects given here are validated like everywhere (formulas, package 14 C).
The UI editors themselves (values, layout, view settings) are the UI phase.
"""
import dataclasses
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import formula as fm
from wp.model import formulas as fx
from wp.model import ids
from wp.rules_data import rules as rd

# collection -> id field ("weapon.name" = the id is inside the record)
COLLECTIONS = {
    "items": "iid", "feats": "fid", "statuses": "sid", "pools": "pid", "injuries": "jid", "attacks": "rid",
    "maneuvers": "mid", "skills": "name", "weapons": "weapon.name", "languages": "lid", "seeds": "sid",
    "spells": "spid", "quests": "qid", "stories": "stid", "courts": "cid", "quirks": "kid", "lenses": "lid",
    "drives": "did", "templates": "tid", "charges": "name", "trainings": "tid",
}
NOT_EDITABLE = ("log", "log_seq")
NAME_FIELDS = ("name", "title")


def _oid(rec, key):
    if key == "weapon.name":
        return rec.weapon.name
    return getattr(rec, key)


def _collection(name):
    if name not in COLLECTIONS:
        raise CommandError("unknown collection %r" % (name,), "unknown_collection", values=(name,))
    return COLLECTIONS[name]


def _check_effects(rec):
    for f in ("effects", "effects_on", "effects_off"):
        if hasattr(rec, f):
            try:
                fx.validate_effects(getattr(rec, f))
            except fm.FormulaError as e:
                raise CommandError("bad effect formula: %s" % e, "bad_effect_formula", values=(str(e),))
    check_dice(getattr(rec, "per_tick_dice", ""))
    from wp.core import triggers as tg
    for t in getattr(rec, "triggers", ()) or ():       # package 42 P1: a trigger must fit the vocabulary
        why = tg.check(t)
        if why:
            raise CommandError("bad trigger %s: %s" % (t.tid, why[0]), why[0], values=why[1])


def check_dice(text):
    """Package 44 P3: status damage dice text ("1d4", "2d6+1"); "" = none."""
    from wp.core import dice
    if str(text or "").strip() and not dice.valid(text):
        raise CommandError("bad dice text %r (use NdM, NdM+K or NdM-K)" % (text,), "bad_dice", values=(text,))


def _fields(rec, fields, protect=()):
    known = {f.name for f in dataclasses.fields(rec)}
    bad = sorted(set(fields) - known)
    if bad:
        raise CommandError("unknown fields: %s" % ", ".join(bad), "unknown_fields", values=(", ".join(bad),))
    fixed = sorted(set(fields) & set(protect))
    if fixed:
        raise CommandError("ids cannot be changed: %s" % ", ".join(fixed), "id_not_editable", values=(", ".join(fixed),))
    from wp.storage import typecheck
    h = typecheck.hints(type(rec))
    for name in sorted(fields):        # the value must fit the field type (review 5 F5): hp_current=None is refused
        why = typecheck.problem(fields[name], h[name], name)
        if why:
            raise CommandError("wrong value for %s: %s" % (name, why), "wrong_type", values=(name,), field=name,
                               parameter=name)
    return replace(rec, **fields)


@command
def edit_sheet(ch, **fields):
    blocked = sorted(set(fields) & (set(NOT_EDITABLE) | set(COLLECTIONS)))
    if blocked:
        raise CommandError("use the collection / journal commands for: %s" % ", ".join(blocked), "not_a_sheet_value",
                           values=(", ".join(blocked),))
    new = _fields(ch, fields)
    from wp.model.character import ABILITIES
    gone = [a for a in ABILITIES if a not in new.abilities]   # package 45 (fuzz): the six abilities always stay
    if gone:
        raise CommandError("the sheet must keep every ability: %s" % ", ".join(gone), "abilities_incomplete",
                           values=(", ".join(gone),))
    return commit(new, "edit_sheet", "edit: %s" % ", ".join(sorted(fields)))


@command
def edit_ability(ch, name="", note="", **fields):
    if name not in ch.abilities:
        raise CommandError("no ability %r" % (name,), "not_found", values=(name,))
    old = ch.abilities[name]
    ab = _fields(old, fields)
    if "drain_notes" not in fields:    # package 62: the drain entries follow `permanent` (the Injuries tab rows)
        ab = replace(ab, drain_notes=drain_notes(old, ab, note))
    abilities = dict(ch.abilities)
    abilities[name] = ab
    new = replace(ch, abilities=abilities)
    info = hit_info(name, old, ab, new)
    lost = balance_loss(ch, old, ab)
    if info.get("hit") in (DAMAGE_HIT, DRAIN_HIT) and guarded(ch):
        info["warnings"] = tuple(info.get("warnings", ())) + (STAT_GUARD,)
    if lost:                           # package 63 (Q440 changed): like a hit, the overflow -> OT and +1 pain
        new = ability_hit_balance(new, lost, info)
    return commit(new, "edit_ability", "edit %s" % name, info)


STAT_GUARD = "stat_guard"


def guarded(ch):
    """Package 91 (an effect with the target stat_guard): while HP and BP are above 0 only injuries lower a characteristic:
    said, never blocked (the player knows where the damage comes from)."""
    from wp.model import sheet_targets as stg
    return ch.hp_current > 0 and ch.bp_current > 0 and stg.value(ch, STAT_GUARD) > 0


def ability_hit_balance(ch, lost, info):
    """Package 63 (owner 2026-12-14, Q440: "istoshchenie i uron nanosit bol' i OT"): the balance loss of one ability
    damage / drain change goes through the balance hit of resources.md "Balance" (the damage_to_balance path): the
    balance floors at 0, the part below 0 becomes OT and gives +1 pain (one change = one hit, Q450); HP untouched;
    the balance cap of combat does not drop (Q450)."""
    from wp.core import damage as dm
    from wp.model import bridge
    v, rep = dm.balance_hit(bridge.to_vitals(ch), int(lost))
    new = bridge.from_vitals(ch, v, pain_source=ABILITY_PAIN_SOURCE)
    info["balance_lost"] = rep.balance_loss
    if rep.overflow:
        info["trauma_added"] = rep.overflow
        info["pain_added"] = rep.pain_added
    return new


ABILITY_PAIN_SOURCE = "ability damage overflow"   # the pain entry (named by source.pain_ability in the Sources)


HITS = ("damage", "restore", "drain", "undrain")      # package 62: what one ability change was (journal, message)
DAMAGE_HIT, RESTORE_HIT, DRAIN_HIT, UNDRAIN_HIT = HITS


def hit_info(name, old, ab, new):
    """Package 62 (owner 2026-12-14): {hit, ability, points, current, max} when only the damage or only the drain
    changed (the play buttons and the sheet editor alike); {} for any other edit. current / max = the shown score
    (with the effects, derived_view.ability_current) and that score without the damage."""
    from wp.model import derived_view as dv
    dd, dp = ab.damage - old.damage, ab.permanent - old.permanent
    if (dd and dp) or not (dd or dp):
        return {}
    hit = (DAMAGE_HIT if dd > 0 else RESTORE_HIT) if dd else (DRAIN_HIT if dp > 0 else UNDRAIN_HIT)
    cur = int(dv.ability_current(new, name))
    return {"hit": hit, "ability": name, "points": abs(dd or dp), "current": cur, "max": cur + ab.damage}


def drain_notes(old, ab, note=""):
    """Package 62: a rise of `permanent` adds (when, points, text); a fall drops the oldest points first."""
    from wp.commands import journal
    notes = [list(n) for n in old.drain_notes]
    gained = ab.permanent - old.permanent
    if gained > 0:
        notes.append([journal.current_stamp(), gained, str(note or "")])
    left = max(0, -gained)
    while left and notes:
        take = min(left, int(notes[0][1]))
        notes[0][1] = int(notes[0][1]) - take
        left -= take
        if notes[0][1] <= 0:
            notes.pop(0)
    if ab.permanent <= 0:
        notes = []
    return tuple((str(a), int(p), str(t)) for a, p, t in notes)


def balance_loss(ch, old, ab):
    """Package 61 (stats.md): 2 x the damage points gained + 3 x the drain (permanent) points gained; a fall gives
    nothing back."""
    return (int(rd.const("balance.per_ability_damage", ch)) * max(0, ab.damage - old.damage)
            + int(rd.const("balance.per_ability_drain", ch)) * max(0, ab.permanent - old.permanent))


@command
def edit_rules(ch, **fields):
    return commit(replace(ch, rules_settings=_fields(ch.rules_settings, fields)), "edit_rules",
                  "rules: %s" % ", ".join(sorted(fields)))


def _with_id(ch, coll, key, rec):
    if key == "weapon.name":
        if not rec.weapon.name:
            raise CommandError("a weapon node needs its id (weapon.name)", "id_needed")
        return rec
    if getattr(rec, key):
        return rec
    title = next((getattr(rec, f) for f in NAME_FIELDS if getattr(rec, f, "")), coll)
    return replace(rec, **{key: ids.make_id(title, (_oid(r, key) for r in getattr(ch, coll)))})


@command
def add_entry(ch, collection="", record=None):
    key = _collection(collection)
    if record is None:
        raise CommandError("no record given", "no_record")
    if collection == "injuries" and not record.jid:     # injury ids come from the counter (Q75)
        injuries, counter = ids.with_injury_ids(ch.injuries + (record,), ch.injury_counter)
        _check_effects(injuries[-1])
        return commit(replace(ch, injuries=injuries, injury_counter=counter), "add_entry",
                      "injuries + %s" % injuries[-1].jid, {"id": injuries[-1].jid})
    rec = _with_id(ch, collection, key, record)
    if any(_oid(r, key) == _oid(rec, key) for r in getattr(ch, collection)):
        raise CommandError("%s already has %r" % (collection, _oid(rec, key)), "id_taken", values=(collection, _oid(rec, key)))
    _check_effects(rec)
    new = replace(ch, **{collection: getattr(ch, collection) + (rec,)})
    return commit(new, "add_entry", "%s + %s" % (collection, _oid(rec, key)), {"id": _oid(rec, key)})


def _find(ch, collection, oid):
    key = _collection(collection)
    rec = next((r for r in getattr(ch, collection) if _oid(r, key) == oid), None)
    if rec is None:
        raise CommandError("no %s %r" % (collection, oid), "not_found", values=(collection, oid))
    return key, rec


def _status_end(st):
    """Package 72 D: another end for a RUNNING status: a number of rounds counts from now, any other end has none."""
    from wp.core import effects as ef
    if st.duration != ef.TICKS:
        return replace(st, remaining=0, full_ticks=0, nominal_rounds=0)
    return replace(st, remaining=st.full_ticks, nominal_rounds=0) if st.active and st.full_ticks > 0 else st


def with_group(it):
    """Package 80: a weapon without a group is a simple one (RULES/weapons.md): it gets the group, else no attack."""
    from wp.catalog.weapons_catalog import BASIC
    from wp.model.character import WEAPON
    return replace(it, groups=(BASIC,)) if it.kind == WEAPON and not it.groups else it


@command
def edit_entry(ch, collection="", oid="", **fields):
    key, rec = _find(ch, collection, oid)
    new_rec = _fields(rec, fields, protect=(key,) if "." not in key else ())
    if key == "weapon.name" and new_rec.weapon.name != oid:
        raise CommandError("ids cannot be changed: weapon.name", "id_not_editable", values=("weapon.name",))
    _check_effects(new_rec)
    if collection == "items" and ("groups" in fields or "kind" in fields):
        new_rec = with_group(new_rec)
    if collection == "statuses" and ("duration" in fields or "full_ticks" in fields):
        new_rec = _status_end(new_rec)
    rows = tuple(new_rec if _oid(r, key) == oid else r for r in getattr(ch, collection))
    return commit(replace(ch, **{collection: rows}), "edit_entry", "%s %s: %s" % (collection, oid, ", ".join(sorted(fields))))


@command
def remove_entry(ch, collection="", oid=""):
    key, _ = _find(ch, collection, oid)
    rows = tuple(r for r in getattr(ch, collection) if _oid(r, key) != oid)
    new = replace(ch, **{collection: rows})
    if collection == "items":          # the item's attack records and links go with it, like remove_item
        from wp.commands.item_cmds import remove_item
        return remove_item(ch, iid=oid)
    if collection == "feats" and ch.active_stance == oid:
        new = replace(new, active_stance=None)
    return commit(new, "remove_entry", "%s - %s" % (collection, oid))


EDIT_COMMANDS = ("edit_sheet", "edit_ability", "edit_rules", "add_entry", "edit_entry", "remove_entry")
