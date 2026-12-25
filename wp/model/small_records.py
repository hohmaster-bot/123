"""Small records of the character that need no other record (package 87C: moved out of character.py, which stays under its
size): a language, a seed, an upgrade of a spell. Read them from wp.model.character as before."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    lid: str                           # stable id
    name: str
    native: bool = False


@dataclass(frozen=True)
class Seed:
    """A seed in the Quirks tab (training.md "Seeds"): bought for 200, sprouted for 200 (package 15)."""
    sid: str
    name: str
    sprouted: bool = False


@dataclass(frozen=True)
class SpellUpgrade:
    """One spell mastery upgrade (progression.md "Spell mastery"): slots it takes, metamagic circles (0 = none)."""
    name: str
    slots: int = 1
    metamagic: int = 0
