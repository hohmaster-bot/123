"""The first natural attack of a round against the touch AC (package 94B, volshebnik.txt "Inhuman power"): a status with this tag of the
data is on, the attack is a natural one (the unarmed strike is one: RULES/combat.md) and none was made in this round."""
from wp.model import natural
from wp.model import records as rec
from wp.model.beast import TOUCH_FIRST


def is_natural(rid):
    return rid == rec.UNARMED or natural.is_ref(rid)


def now(ch, rid):
    return is_natural(rid) and any(s.active and s.sid in TOUCH_FIRST for s in ch.statuses) and not ch.iterative_count
