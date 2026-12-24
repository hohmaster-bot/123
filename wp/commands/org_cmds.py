"""Organisations (brands) on the character (package 84 A; RULES/modules.md "Organisations"): take (free), change the
card, tick a line, remove (things keep the name as a plain word), give a thing its organisation, press the button of a
ticked line of the active one. Undone like every record."""
from dataclasses import replace

from wp.catalog.item_fields import effect
from wp.commands.base import CommandError, command, commit
from wp.commands import reaction_cmds, resource_cmds, xp_cmds
from wp.core.triggers import Trigger
from wp.model import derived_view as dv
from wp.model import ids, organisations
from wp.model.org_types import BUTTONS, COLORS, FORMS, OrgLine, Organisation

PREFIX = "org"
EDITED = ("name", "link", "text", "form", "color")


def _line(row):
    row = dict(row)
    button = str(row.get("button", ""))
    return OrgLine(str(row["lid"]), str(row.get("condition", "")), str(row.get("text", "")),
                   tuple(effect(e) for e in row.get("effects", ())),
                   tuple(Trigger(**dict(t)) for t in row.get("triggers", ())), button if button in BUTTONS else "",
                   int(row.get("amount", 0)), int(row.get("chance", 0)))


def _free_stamp(ch, form, color):
    """The wanted pair, else the first pair no other organisation of the character has."""
    used = {(o.form, o.color) for o in ch.organisations}
    form, color = form if form in FORMS else FORMS[0], color if color in COLORS else COLORS[0]
    if (form, color) not in used:
        return form, color
    return next(((f, c) for c in COLORS for f in FORMS if (f, c) not in used), (form, color))


def from_entry(ch, entry, oid):
    form, color = _free_stamp(ch, entry.get("stamp_form", ""), entry.get("stamp_color", ""))
    return Organisation(oid, str(entry["name"]), str(entry.get("link", "")), str(entry.get("text", "")),
                        tuple(effect(e) for e in entry.get("effects", ())),
                        tuple(_line(r) for r in entry.get("lines", ())), form, color,
                        source="catalog:" + entry["id"] if entry.get("id") else "")


def _org(ch, oid):
    o = next((x for x in ch.organisations if x.oid == oid), None)
    if o is None:
        raise CommandError("no organisation %r" % (oid,), "not_found", values=("organisations", oid))
    return o


def _put(ch, org):
    return replace(ch, organisations=tuple(org if x.oid == org.oid else x for x in ch.organisations))


def taken(ch, entry):
    """(character, organisation) of a catalog entry: the one already taken from it, else a new card."""
    source = "catalog:" + str(entry.get("id", ""))
    have = next((o for o in ch.organisations if entry.get("id") and o.source == source), None)
    if have is not None:
        return ch, have
    org = from_entry(ch, entry, ids.make_id(PREFIX, [o.oid for o in ch.organisations]))
    return replace(ch, organisations=ch.organisations + (org,)), org


@command
def take_org(ch, entry=None):
    new, org = taken(ch, dict(entry or {}))
    return commit(new, "take_org", org.name, {"oid": org.oid})


@command
def edit_org(ch, oid="", fields=None):
    org = _org(ch, oid)
    fields = {k: str(v) for k, v in dict(fields or {}).items() if k in EDITED}
    if fields.get("form", org.form) not in FORMS or fields.get("color", org.color) not in COLORS:
        raise CommandError("no such stamp", "invalid_value", values=("stamp",))
    return commit(_put(ch, replace(org, **fields)), "edit_org", org.name, {"oid": oid})


@command
def tick_org_line(ch, oid="", lid="", on=True):
    org = _org(ch, oid)
    if lid not in [x.lid for x in org.lines]:
        raise CommandError("no line %r" % (lid,), "not_found", values=("lines", lid))
    ticked = tuple(x for x in org.ticked if x != lid) + ((lid,) if on else ())
    return commit(_put(ch, replace(org, ticked=ticked)), "tick_org_line", "%s %s %s" % (org.name, lid, bool(on)),
                  {"oid": oid})


@command
def remove_org(ch, oid=""):
    org = _org(ch, oid)
    items = tuple(replace(i, org="", brand=i.brand or org.name) if i.org == oid else i for i in ch.items)
    new = replace(ch, items=items, organisations=tuple(o for o in ch.organisations if o.oid != oid))
    return commit(new, "remove_org", org.name, {"oid": oid})


@command
def set_item_org(ch, iid="", oid="", entry=None, brand=""):
    """The brand line of a thing: an organisation of the character (oid), one of the catalog (entry: its card comes
    with it), a plain word (brand) or none."""
    ch.item(iid)
    new = ch
    if entry:
        new, org = taken(ch, dict(entry))
        oid = org.oid
    elif oid:
        _org(ch, oid)
    items = tuple(replace(i, org=oid, brand="" if oid else str(brand).strip()) if i.iid == iid else i for i in new.items)
    return commit(replace(new, items=items), "set_item_org", "%s %s" % (iid, oid or brand), {"iid": iid, "oid": oid})


@command
def org_press(ch, lid="", oid=""):
    """The button of a ticked line: only while its organisation is active. 'The oath keeper': restore HP, or 1 BP
    when the HP are full."""
    org = organisations.active(ch)
    line = None
    if org is not None and (not oid or org.oid == oid):
        line = next((x for x in organisations.lines(org) if x.lid == lid and x.button), None)
    if line is None:
        raise CommandError("the button works only with its organisation active", "org_not_active")
    if line.button == "mana":
        done = reaction_cmds.restore_mana(ch, amount=line.amount)
    elif line.button == "xp":
        done = xp_cmds.add_experience(ch, amount=line.amount, note=org.name)
    elif ch.hp_current < dv.hp_max(ch):
        done = resource_cmds.restore(ch, resource="hp", amount=line.amount)
    else:
        done = resource_cmds.restore(ch, resource="bp", amount=1)
    return commit(done.state, "org_press", "%s %s" % (org.name, lid), dict(done.info, oid=org.oid))
