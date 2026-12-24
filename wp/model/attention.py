"""The course of attention (RULES/training.md "Attention course"; owner 2026-12-24, package 87A: "the exchange (course)
improves each stat separately"). Six exchanges, each with a number of its own (Character.attention_courses). The one
common number of the versions before (Character.attention_course) still counts for every exchange until the player
shares it out."""

STAT = {"ot": "str", "heal": "str", "training": "dex", "ov": "con", "base": "int", "quests": "wis"}
EXCHANGES = tuple(STAT)


def own(ch, exchange):
    return int(ch.attention_courses.get(exchange, 0))


def course(ch, exchange):
    """What the course adds to one exchange: its own number and the common one that is not shared out."""
    return ch.attention_course + own(ch, exchange)
