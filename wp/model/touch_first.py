"""The first natural attack of a round against the touch AC (package 94B, volshebnik.txt "Inhuman power"): a status of the data
(rules_data/beasts.json touch_first) is on, the attack is a natural one (the blow without a weapon is one: RULES/combat.md) and none was
made in this round (use_attack counts them: MADE)."""
from wp.model import movement
from wp.model import records as rec
from wp.model.beast import TOUCH_FIRST

MADE = "natural_attack"


def is_natural(ch, rid):
    r = next((x for x in rec.visible(ch) if x.rid == rid), None)
    return r is not None and rec.is_unarmed(ch, r.item)


def now(ch, rid):
    return any(s.active and s.sid in TOUCH_FIRST for s in ch.statuses) and not movement.uses(ch, MADE) and is_natural(ch, rid)


def struck(ch, record):
    """After an attack: a natural one is counted, only while something asks for the count."""
    if any(s.active and s.sid in TOUCH_FIRST for s in ch.statuses) and rec.is_unarmed(ch, record.item):
        return movement.used(ch, MADE)
    return ch
