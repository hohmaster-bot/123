"""Summons commands (package 48 P3, RULES/summons.md [OWNER]; read side: wp/model/summons.py).

Every command is journaled and undoable (Session); the cards are saved with the character. No automation: spending
charges or mana for a summon stays manual (owner).
- summon_from_template(entry): a new ACTIVE creature from a template entry (catalog kind summon_templates; the catalog
  Add of that kind does the same): its id is made by the program, its HP = its HP max now, its rounds left = its
  lifetime, the template id and module are kept.
- create_creature(fields): an own creature from the card fields (the same field names as a template).
- edit_creature(cid, fields): the given card fields replaced (the id never changes; the current HP and the active
  flag only through their own commands).
- bond_creature(cid, fid): bound to an ability (package 88 C2); the two above take `bond` too.
- remove_creature(cid): removes the card; the Session runs it only in the editor mode (EDITOR_ONLY), like the other
  removals.
- creature_damage(cid, amount) / creature_heal(cid, amount) / set_creature_hp(cid, value): HP may go to 0 or below
  (the card is flagged red, never removed); a heal stops at the HP max.
- creature_toggle_active(cid, active=None): switch the card on / off; switched on again with no rounds left, a
  creature with a lifetime gets its full lifetime again (Q362).
The zero-initiative tick lowers the lifetime of the active creatures (combat_cmds.tick -> summons.tick).
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.model import creature_live as cl
from wp.model import summon_types as stt
from wp.model import summons as sm

EDITOR_ONLY = ("remove_creature",)
NUMBER_FIELDS = ("hp_max", "ac", "touch", "flat_footed", "cmd", "cmb", "bab", "balance")
STATE_FIELDS = ("cid", "id", "hp_current", "active", "rounds_left", "template", "link", "bond")
ASKED = "@asked"
GIVEN = "own:"                         # package 89B: a thing of the owner in the hands of a creature keeps its id after this
ENTRY_FIELD = {"abilities": "feats"}       # the word of a template -> the field of the card


def _formulas(fields):
    """Every card number must be a number or a formula of level / lvl (refused: bad_formula)."""
    texts = [fields.get(k, "") for k in NUMBER_FIELDS]
    texts += list(dict(fields.get("ac_cells", {})).values()) + list(dict(fields.get("saves", {})).values())
    texts += list(dict(fields.get("speeds", {})).values())
    texts += list(dict(fields.get("stats", {})).values()) + [a.get("dc", "") for a in fields.get("attacks", ())]
    texts += [a.get("bonus", "") for a in fields.get("attacks", ())] + [s.get("bonus", "") for s in fields.get("skills", ())]
    for t in texts:
        if not sm.valid(t):
            raise CommandError("not a number or a formula of the level: %r" % (t,), "bad_formula", values=(t,))
    for a in fields.get("attacks", ()):        # package 89A: "{level / 2}d6"
        if not cl.valid_dice(a.get("damage", "")):
            raise CommandError("not a dice text: %r" % (a["damage"],), "bad_formula", values=(a["damage"],))
    if str(fields.get("tier", stt.SIMPLE)) not in stt.TIERS:
        raise CommandError("tier is simple or companion", "bad_tier", values=(fields.get("tier"),))
    if str(fields.get("origin_kind", "own")) not in stt.ORIGINS:
        raise CommandError("origin is spell / item / race / class / own", "bad_origin",
                           values=(fields.get("origin_kind"),))
    if any(str(k) not in sm.CELLS for k in dict(fields.get("ac_cells", {}))):
        raise CommandError("an AC cell is 1-4 or 6-9", "bad_cell", values=(tuple(fields.get("ac_cells", {})),))


def _new(ch, fields, template="", bond=""):
    _formulas(fields)
    if not str(fields.get("name", "")).strip():
        raise CommandError("a creature needs a name", "creature_needs_name")
    n = ch.creature_counter + 1
    data = {k: v for k, v in dict(fields).items() if k not in STATE_FIELDS}
    cr = sm.from_entry(dict(data, template=template), "cr%d" % n)
    if bond:
        ch, cr = tied(ch, cr, bond)
    cr = _full(ch, cr)
    return replace(ch, creatures=ch.creatures + (cr,), creature_counter=n), cr


def tied(ch, cr, fid):
    """(the character, the card) bound to this ability; the animal bound before is free (package 88 C2: one at a time)."""
    if not any(f.fid == fid and f.bond for f in ch.feats):
        raise CommandError("no ability that binds an animal: %r" % (fid,), "not_found", values=("feats", fid))
    return replace(ch, creatures=tuple(replace(c, bond="") if c.bond == fid else c for c in ch.creatures)), replace(
        cr, bond=fid, tier=stt.COMPANION, rounds=0, rounds_left=0)       # no summoning: it does not run out and acts by itself


def _full(ch, cr):
    return replace(cr, hp_current=sm.hp_max(ch, cr), balance_current=sm.balance_max(ch, cr), rounds_left=cr.rounds, active=True)


def of_ability(ch, feat, key, label="", asked=None, thing=""):
    """The card an ability describes comes (package 89A A7): it keeps the link and follows the ability. A reference card
    that is there already gets one more piece (A5)."""
    src = next((c for c in feat.creatures if c.cid == key), None)
    if src is None:
        raise CommandError("no creature %r" % (key,), "not_found", values=("creatures", key))
    link = "%s/%s" % (feat.fid, key)
    same = next((c for c in ch.creatures if c.link == link and (not label or c.notes == label)), None)
    if same is not None and label and not src.apart:           # package 89B: two of one kind never guard the same one
        raise CommandError("%s is there already" % label, "creature_same_target", values=(src.name, label))
    if src.apart:
        same = None
    if same is not None and src.keeps:         # package 89B: it stays itself: its HP, its things; destroyed = after a long rest
        if sm.down(ch, same):
            raise CommandError("%s is destroyed" % same.name, "creature_destroyed", values=(same.name,))
        same = replace(same, active=True, lasted=0, rounds_left=same.rounds)
        return _put(ch, same), same
    if same is not None and src.single:
        return _put(ch, _full(ch, same)), same
    if same is not None and same.card == stt.REFERENCE:
        return _put(ch, replace(same, count=same.count + 1)), same
    if same is not None and src.tier == stt.COMPANION:             # a companion is one: it is back, not a second one
        return _put(ch, _full(ch, same)), same
    n = ch.creature_counter + 1
    cr = replace(src, cid="cr%d" % n, link=link, notes=label or src.notes)
    if asked is not None:                      # package 89B: the number of the press stands in the card ("2d8" of a healer)
        cr = replace(cr, changed=cr.changed + ("attacks",), attacks=tuple(
            replace(a, damage=a.damage.replace(ASKED, str(int(asked)))) for a in cr.attacks))
    ch = replace(ch, creatures=ch.creatures + (_full(ch, cr),), creature_counter=n)
    if thing:
        from wp.commands import creature_cmds
        ch = creature_cmds.given(ch, cr.cid, thing)
    return ch, sm.find(ch, cr.cid)


def given_back(ch, cr):
    """The things the owner gave to the creature lie with him again (package 89B)."""
    mine = tuple(it for it in cr.inventory if it.iid.startswith(GIVEN))
    return replace(ch, items=ch.items + tuple(own_again(it) for it in mine)) if mine else ch


def own_again(it):
    return replace(it, iid=it.iid[len(GIVEN):], equipped=False, in_hands=False, carried=True)


def _find(ch, cid):
    cr = sm.find(ch, cid)
    if cr is None:
        raise CommandError("no creature %r" % (cid,), "not_found", values=("creatures", cid))
    return cr


def _put(ch, cr):
    return replace(ch, creatures=tuple(cr if c.cid == cr.cid else c for c in ch.creatures))


def taken(ch, entry):
    """The catalog Add of a template (catalog_take_cmds): the same as summon_from_template."""
    return _new(ch, entry, str(entry.get("id", "")))[0]


@command
def summon_from_template(ch, entry=None, bond=""):
    if not entry:
        raise CommandError("no template given", "no_entry_given")
    new, cr = _new(ch, entry, str(entry.get("id", "")), bond)
    return commit(new, "summon_from_template", "%s from %s" % (cr.cid, entry.get("id", "")), {"id": cr.cid})


@command
def create_creature(ch, fields=None, bond=""):
    new, cr = _new(ch, dict(fields or {}), bond=bond)
    return commit(new, "create_creature", cr.cid, {"id": cr.cid})


@command
def edit_creature(ch, cid="", fields=None):
    cr = _find(ch, cid)
    fields = {k: v for k, v in dict(fields or {}).items() if k not in STATE_FIELDS}
    if "name" in fields and not str(fields["name"]).strip():
        raise CommandError("a creature needs a name", "creature_needs_name")
    live = cl.live(ch, cr)                     # package 89A A7: what is changed by hand lies over the ability
    old = sm.entry_of(live)
    merged = dict(old, **fields)
    _formulas(merged)
    new = sm.from_entry(merged, cid)
    new = replace(new, **{n: getattr(cr, n) for n in cl.STATE if n not in ("rounds_left", "cid")},
                  rounds_left=cr.rounds_left if new.rounds == live.rounds else new.rounds)
    old_max, now_max = sm.hp_max(ch, cr), sm.hp_max(ch, new)
    if now_max != old_max and cr.hp_current >= min(old_max, now_max):      # a whole one stays whole, never over the maximum
        new = replace(new, hp_current=now_max)
    if "abilities" not in fields:
        new = replace(new, feats=live.feats)   # their charges stay
    if cr.link:
        names = [ENTRY_FIELD.get(k, k) for k in fields if fields[k] != old.get(k)]
        new = replace(new, changed=cr.changed + tuple(n for n in names if n not in cr.changed and n in cl.field_names()))
    return commit(_put(ch, new), "edit_creature", "%s %s" % (cid, ",".join(sorted(fields)) or "-"))


@command
def bond_creature(ch, cid="", fid=""):
    """An animal is bound to the ability fid ("" = the bond ends). A whole animal stays whole: its maximum may grow."""
    cr, was = _find(ch, cid), sm.hp_max(ch, _find(ch, cid))
    ch, new = tied(ch, cr, fid) if fid else (ch, replace(cr, bond=""))
    top = sm.hp_max(ch, new)
    if cr.hp_current >= min(was, top):
        new = replace(new, hp_current=top)
    return commit(_put(ch, new), "bond_creature", "%s -> %s" % (cid, fid or "-"))


@command
def remove_creature(ch, cid=""):
    ch = given_back(ch, _find(ch, cid))
    return commit(replace(ch, creatures=tuple(c for c in ch.creatures if c.cid != cid)), "remove_creature", cid)


def _amount(amount):
    try:
        n = int(amount)
    except (TypeError, ValueError):
        raise CommandError("an amount is a whole number", "bad_amount", values=(amount,))
    if n < 0:
        raise CommandError("an amount is not negative", "bad_amount", values=(amount,))
    return n


@command
def creature_damage(ch, cid="", amount=0):
    """Package 89A: as the character's damage: the temporary HP and the resistances of its statuses first."""
    from wp.commands.creature_cmds import through
    cr = _find(ch, cid)
    n = _amount(amount)
    new = through(ch, cr, "take_damage", amount=n)[0] if n else cr
    return commit(_put(ch, new), "creature_damage", "%s -%d -> %d" % (cid, n, new.hp_current),
                  {"hp": new.hp_current, "down": new.hp_current <= 0})


@command
def creature_heal(ch, cid="", amount=0):
    cr = _find(ch, cid)
    n = _amount(amount)
    top = sm.hp_max(ch, cr)
    new = replace(cr, hp_current=max(cr.hp_current, min(top, cr.hp_current + n)))
    return commit(_put(ch, new), "creature_heal", "%s +%d -> %d" % (cid, new.hp_current - cr.hp_current,
                                                                     new.hp_current), {"hp": new.hp_current})


@command
def set_creature_hp(ch, cid="", value=0):
    cr = _find(ch, cid)
    try:
        v = int(value)
    except (TypeError, ValueError):
        raise CommandError("HP is a whole number", "bad_amount", values=(value,))
    return commit(_put(ch, replace(cr, hp_current=v)), "set_creature_hp", "%s = %d" % (cid, v),
                  {"hp": v, "down": v <= 0})


@command
def creature_toggle_active(ch, cid="", active=None):
    cr = _find(ch, cid)
    on = (not cr.active) if active is None else bool(active)
    left = cr.rounds if on and cr.rounds and cr.rounds_left <= 0 else cr.rounds_left
    return commit(_put(ch, replace(cr, active=on, rounds_left=left)), "creature_toggle_active",
                  "%s %s" % (cid, "on" if on else "off"))
