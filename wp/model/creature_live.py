"""A creature as it is NOW (package 89A; RULES/summons.md "Playing a creature"), read only.

Context(ch, cr): what a formula of the card reads: every number of the owner (formula_vars.Context) and the creature's own
    scores: own:<ability>_mod (Creature.stats + the bonuses of its statuses on that ability).
dice(ch, cr, text): a dice text with the formulas in braces counted: "{level / 2}d6+{own:str_mod}" -> "2d6+1".
live(ch, cr): the card with the fields of the ability it is linked to (Feat.creatures), under what the player changed by
    hand (Creature.changed); without a link, or when the ability is gone, the stored card.
stand(ch, cr): a Character that stands for the creature in the machinery of statuses, damage and ticks; back(cr, stand).
"""
import re
from dataclasses import fields, replace

from wp.core import derived as cdv
from wp.core import effects as ef
from wp.core import formula as fm
from wp.core import statuses as nst
from wp.model.character import ABILITIES, Ability, Character
from wp.model.template import Template

OWN = fm.OWN + ":"
BRACES = re.compile(r"\{([^{}]*)\}")
SIGNS = (("+-", "-"), ("--", "+"), ("-+", "-"))
DICE = re.compile(r"^\s*(\d*)\s*[dD]\s*(\d+)")
STATE = ("cid", "hp_current", "rounds_left", "active", "statuses", "actions_used", "reactions_used", "attacks_made", "throws_made", "count",
         "balance_current", "link", "bond", "changed", "template", "lasted", "inventory", "notes",
         "morale_on", "pain_on", "pain", "temp_hp", "temp_hp_spent")      # what a card holds itself, whatever its ability says
STAND = "stand"
SPEED, LAND = "speed", "land"
CHOICE = "@choice"


class Context(dict):
    """The numbers of the owner, read when they are asked for, and own:<ability>_mod of the creature."""

    def __init__(self, ch, cr):
        super().__init__()
        from wp.model import derived_view as dv
        self.ch, self.cr, self.owner = ch, cr, dv.context(ch)

    def __bool__(self):
        return True                            # "values or {}" of the formulas: an empty cache is no missing context

    def get(self, key, default=None):
        if key == "lvl":
            key = "level"
        if key == SPEED and key not in self and str(self.cr.speeds.get(LAND, "")).strip():
            self[key] = 0                          # package 89B: "swims as fast as it walks" means its own feet
            self[key] = _land(self)
        if key != SPEED and not key.startswith(OWN) or key not in self and not key.startswith(OWN):
            return self.owner.get(key, default)
        if key not in self:
            self[key] = 0                          # a score that reads itself is 0, never a loop
            self[key] = own_mod(self, key[len(OWN):])
        return self[key]


def _land(ctx):
    from wp.core import bonuses as bo
    from wp.model import creature_gear as cg
    more = [e.as_bonus(n, ctx) for n, e in cg.shared(ctx.ch, ctx.cr) if e.target == bo.SPEED]
    return evaluate(ctx, ctx.cr.speeds[LAND]) + bo.total(more, bo.SPEED)


def own_mod(ctx, name):
    """The modifier of a score of the creature now; 0 when the card has no such score."""
    stat = name[:-len("_mod")] if name.endswith("_mod") else ""
    text = str(ctx.cr.stats.get(stat, "")).strip()
    if not text:
        return 0
    more = sum(int(e.resolve(ctx)) for s in ctx.cr.statuses if ef.is_effective(s) for e in ef.effects_of(s)
               if e.target == "stat:" + stat) if ctx.cr.statuses else 0
    if ctx.cr.shares:                          # package 89B: the mode of the owner makes it stronger too
        from wp.model import creature_gear as cg
        more += sum(int(e.resolve(ctx)) for _n, e in cg.shared(ctx.ch, ctx.cr) if e.target == "stat:" + stat)
    return cdv.ability_mod(evaluate(ctx, text) + more)


def evaluate(ctx, text):
    try:
        return fm.evaluate(str(text), ctx)
    except (fm.FormulaError, TypeError, ValueError, ZeroDivisionError):
        return 0


def dice(ctx, text):
    """The text with every {formula} counted; "0d6" = no dice: the empty text."""
    out = BRACES.sub(lambda m: str(evaluate(ctx, m.group(1))), str(text or ""))
    for bad, good in SIGNS:
        out = out.replace(bad, good)
    m = DICE.match(out)
    if m and m.group(1) and not int(m.group(1)):
        out = out[m.end():].lstrip("+ ")
    return out


def valid_dice(text):
    """The formulas in the braces are right (the text around them is the player's)."""
    try:
        for part in BRACES.findall(str(text or "")):
            fm.validate(part)
        return True
    except fm.FormulaError:
        return False


# ------------------------------------------------------------------ the ability behind the card
def source(ch, cr):
    """The card as the ability describes it now; None = no link, or the ability is not on the sheet."""
    fid, _sep, key = cr.link.partition("/")
    f = next((x for x in ch.feats if x.fid == fid), None) if fid else None
    return next((c for c in f.creatures if c.cid == key), None) if f is not None else None


def _charges(new, old):
    """The abilities of the new card with the charges the old one has left."""
    have = {f.fid: f.usage for f in old if f.usage is not None}
    return tuple(replace(f, usage=replace(f.usage, charges_current=min(f.usage.charges_max, have[f.fid].charges_current)))
                 if f.usage is not None and f.fid in have else f for f in new)


def live(ch, cr):
    src = source(ch, cr) if cr.link else None
    if src is None:
        return cr
    keep = STATE + tuple(cr.changed)
    out = replace(src, **{n: getattr(cr, n) for n in keep})
    if any(a.dtype == CHOICE for a in out.attacks):            # package 89B: the type the player chose for the ability
        fid = cr.link.partition("/")[0]
        word = next((f.choice for f in ch.feats if f.fid == fid), "")
        out = replace(out, attacks=tuple(replace(a, dtype=word) if a.dtype == CHOICE else a for a in out.attacks))
    return out if "feats" in keep else replace(out, feats=_charges(out.feats, cr.feats))


def differs(ch, cr):
    """The fields of a linked card the player changed by hand and that differ from the ability now."""
    src = source(ch, cr) if cr.link else None
    return () if src is None else tuple(n for n in cr.changed if getattr(cr, n) != getattr(src, n))


def field_names():
    """What a player may change on a card (every field but the state)."""
    from wp.model.summon_types import Creature
    return tuple(f.name for f in fields(Creature) if f.name not in STATE)


# ------------------------------------------------------------------ the stand-in
def stand(ch, cr, hp_max, balance_max):
    """The creature as a character: its statuses, abilities, HP and balance; the level is the owner's (a status of his)."""
    from wp.model import derived_view as dv
    ctx = Context(ch, cr)
    base = Character()
    scores = {a: Ability(evaluate(ctx, cr.stats[a])) if str(cr.stats.get(a, "")).strip() else base.abilities[a]
              for a in ABILITIES}
    out = replace(base, level=ch.level, abilities=scores, statuses=cr.statuses, feats=cr.feats,
                  rules_settings=ch.rules_settings)
    lift = tuple(ef.Effect(target, want - have) for target, want, have in (
        ("hp_max", hp_max, dv.hp_max(out)), ("balance_max", balance_max, dv.balance_max(out))) if want != have)
    from wp.model import creature_gear as cg
    lift += cg.guards(ch, cr, ctx) if cr.shares else ()
    out = replace(out, templates=(Template(tid=STAND, name=STAND, effects=lift),) if lift else ())
    return replace(out, hp_current=cr.hp_current, temp_hp=cr.temp_hp, temp_hp_spent=cr.temp_hp_spent, balance_current=max(0, cr.balance_current),
                   negative_state=nst.STABILIZED if cr.hp_current < 0 else None)


def temp_hp(ch, cr):
    """All its temporary HP: typed, held by its statuses, given by an effect with a plain number."""
    from wp.model import derived_view as dv
    return dv.temp_hp_total(stand(ch, cr, 0, 0))


def rested(ch, cr):
    """The short rest clears all of them (RULES/resources.md)."""
    from wp.model import derived_view as dv
    if not (cr.temp_hp or cr.statuses or cr.feats):
        return cr
    cr = replace(cr, temp_hp=0, statuses=tuple(replace(s, temp_hp_left=0) if s.temp_hp_left else s for s in cr.statuses))
    return replace(cr, temp_hp_spent=sum(dv.temp_hp_own_max(stand(ch, cr, 0, 0))))


def back(cr, st):
    """The creature after what happened to its stand-in."""
    return replace(cr, hp_current=st.hp_current, temp_hp=st.temp_hp, temp_hp_spent=st.temp_hp_spent, statuses=st.statuses, feats=st.feats,
                   balance_current=st.balance_current if cr.balance else cr.balance_current)

