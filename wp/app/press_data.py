"""Package 83: what the window asks the model about the new presses and the start of a combat (D25: wp/ui sees only
wp/app)."""
from wp.core import triggers as tg
from wp.model import records as rec
from wp.model import stance_price as stp
from wp.model import standard as std
from wp.model import start_strip as sst
from wp.model import twf
from wp.rules_data import rules as rd

AIMED, AGGRESSIVE, DOUBLE, ONE = std.AIMED, std.AGGRESSIVE, std.DOUBLE, std.ONE
aimed_number = std.aimed
stance_options = stp.options
offered, stances, abilities = sst.offered, sst.stances, sst.abilities
specials, notes = sst.specials, sst.notes


def double(session, rid):
    """Can the attack rid begin a double attack now (package 87B)?"""
    ch = session.character
    record = next((r for r in rec.records(ch) + tuple(rec.visible(ch)) if r.rid == rid), None)
    return record is not None and rec.attack_available(ch, record)[0] and twf.offered(ch, record)


def trigger_events():
    """The events a trigger of a style line may wait for, and "by hand"."""
    return tuple(tg.TABLE["events"]) + ("manual",)


def special_preset(ch, rid):
    """What a new special attack made from the attack rid starts with: its weapon and group."""
    record = next((r for r in rec.records(ch) + tuple(rec.visible(ch)) if r.rid == rid), None)
    if record is None:
        return {}
    if rec.is_unarmed(ch, record.item):
        way = "natural" if record.item != rec.UNARMED else "unarmed"
        return {"with": way, "required_tags": ("unarmed",) if record.item == rec.UNARMED else (),
                "special": {"with_what": way}}
    if any(e.gid == record.group for e in ch.weapons):
        return {"required_group": record.group, "required_tags": (record.group,)}
    item = next((x for x in ch.items if x.iid == record.item), None)
    return {"required_tags": ((item.wkind or record.group) if item is not None else record.group,)}


def least_lucky(ch):
    """A lucky attack never begins under this number."""
    with rd.using(ch):
        return int(rd.const("way.aimed.least", ch))


def aggressive_drop(ch):
    """How much AC the aggressive attack takes for its round."""
    with rd.using(ch):
        return -int(rd.const("way.aggressive.ac", ch))
