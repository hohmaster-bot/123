"""Package 83 B (RULES/combat.md "Actions"): how many actions a press spends. The number of the record (actions; None
= usual) wins, else its old cost_actions when above 0, else the usual one of the kind of press."""
from wp.rules_data import rules as rd


def attack(ch):
    """The usual attack: one action (a two-weapon combination is one press)."""
    return int(rd.const("actions.attack", ch))


def of(record, usual):
    own = getattr(record, "actions", None)
    if own is not None:
        return max(0, int(own))
    old = int(getattr(record, "cost_actions", 0) or 0)
    return old if old > 0 else int(usual)
