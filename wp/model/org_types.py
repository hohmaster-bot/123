"""Records of an organisation (a brand) on a character (package 84 A; RULES/modules.md "Organisations"). Plain data;
the count is wp/model/organisations.py. Every field has a default: files of before open with the same numbers."""
from dataclasses import dataclass
from typing import Tuple

from wp.core.effects import Effect
from wp.core.triggers import Trigger

FORMS = ("triangle", "square", "circle", "rhombus", "star")
COLORS = ("yellow", "orange", "red", "pink", "violet", "blue", "turquoise", "green", "white")
BUTTONS = ("", "mana", "xp", "oath")  # +N mana / +N experience / the oath keeper: HP, or BP when HP are full


@dataclass(frozen=True)
class OrgLine:
    lid: str
    condition: str = ""                # "Monsters 1+": text only, the player ticks the line himself
    text: str = ""
    effects: Tuple[Effect, ...] = ()
    triggers: Tuple[Trigger, ...] = () # a reminder at the end of a fight
    button: str = ""                   # one of BUTTONS
    amount: int = 0
    chance: int = 0                    # per cent: a thing loses no HP at the end of a mission (Part B)


@dataclass(frozen=True)
class Organisation:
    oid: str                           # made by the program
    name: str
    link: str = ""                     # the shop
    text: str = ""                     # the text of the base bonus
    effects: Tuple[Effect, ...] = ()   # the base bonus: always
    lines: Tuple[OrgLine, ...] = ()
    form: str = "circle"               # the stamp: one of FORMS
    color: str = "yellow"              # one of COLORS
    ticked: Tuple[str, ...] = ()       # the lids the player ticked
    source: str = ""                   # "catalog:<id>"
