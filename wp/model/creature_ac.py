"""The AC of a creature from every side (package 91, point 3; RULES/summons.md "The AC of a creature"), pure.

The card has its AC, its touch and its flat-footed number and the tick "loses Dexterity". On: from the sides where a hero
loses Dex and dodge (the rule constant ac_zones.dex_loss_cells and the statuses with cells, "Flanked") the number is the
flat-footed one. Off: the full AC on every side and in every state. A side written by hand wins."""
from wp.core import ac as acm
from wp.core import ac_zones as acz
from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.rules_data import rules as rd

LOSS = "dex_loss_cells"
OWN_DEX = "own:dex"
KEYS = ("ac_cells", "touch", "flat_footed", "flat_known", "loses_dex", "ladders", "flat_parts", "touch_parts")


def loss_cells(ch, cr, ctx):
    """The cells where this creature loses Dex and dodge now."""
    if not cr.loses_dex:
        return frozenset()
    add, remove = set(), set()
    said = [e for f in cr.feats for e in f.effects] + [e for s in cr.statuses if ef.is_effective(s) for e in s.effects]
    for e in said:
        if e.target == LOSS and e.cells and e.applies(ctx):
            (remove if e.resolve(ctx) < 0 else add).update(str(c) for c in e.cells)
    return frozenset((acz.cellset(rd.const("ac_zones.dex_loss_cells", ch)) | add) - remove)


def _total(bs, cell=None, drop=()):
    """The AC bonuses of one cell: a bonus with its own cells counts only there."""
    return bo.total([b for b in bs if b.btype not in drop and (not b.cells or cell is not None and str(cell) in b.cells)], bo.AC)


def _dex(cr, ctx):
    """The Dexterity in the number of the card: its modifier when it is above 0; None = the card does not know it."""
    if not str(cr.stats.get("dex", "")).strip():
        return None
    return max(0, ctx.get(OWN_DEX + "_mod", 0))


def _parts(total, dodge, bs, cell, drop=()):
    """The layers of a number for the ladder of the enemy's rolls: the dodge, the typed bonuses, the rest of the card."""
    out = [(bo.DODGE, dodge)]
    for t in acm.TYPED_LAYERS:
        if t != bo.DODGE and t not in drop:
            n = _total([b for b in bs if b.btype == t], cell)
            out += [(t, n)] if n > 0 else []
    rest = total - int(acm.BASE_AC) - sum(n for _t, n in out)
    return tuple(out) + (((bo.FLAT, rest),) if rest >= 0 else ((acm.PENALTY, rest),))


def numbers(ch, cr, ctx, bs, value, cells):
    """{"ac_cells", "touch", "flat_footed", "flat_known", "loses_dex", "ladders", "flat_parts", "touch_parts"}."""
    full, touch, written = value(ctx, cr.ac), value(ctx, cr.touch), value(ctx, cr.flat_footed)
    out = {"ac_cells": {c: None for c in cells}, "touch": None, "flat_footed": None, "flat_known": True, "loses_dex": cr.loses_dex,
           "ladders": {}, "flat_parts": None, "touch_parts": None}
    dex = _dex(cr, ctx)
    flat, lost = full, (bo.DODGE,) if cr.loses_dex else ()
    if cr.loses_dex and written is not None:
        flat = written
    elif cr.loses_dex and full is not None and dex is not None:
        flat = full - dex
    out["flat_known"] = not cr.loses_dex or written is not None or dex is not None
    inside = max(0, full - flat) if full is not None and flat is not None else 0       # Dex and dodge inside the number
    if not cr.loses_dex:
        inside = dex or 0
    behind = loss_cells(ch, cr, ctx)
    for c in cells:
        hand = value(ctx, cr.ac_cells[c]) if c in cr.ac_cells else None
        loses = c in behind and hand is None
        base = hand if hand is not None else flat if loses else full
        if base is None:
            continue
        n = out["ac_cells"][c] = base + _total(bs, c, lost if loses else ())
        dodge = 0 if c in behind else inside + _total([b for b in bs if b.btype == bo.DODGE], c)
        out["ladders"][c] = _parts(n, max(0, dodge), bs, c)
    if flat is not None:
        n = out["flat_footed"] = flat + _total(bs, drop=lost)
        out["flat_parts"] = _parts(n, 0 if lost else max(0, inside + _total([b for b in bs if b.btype == bo.DODGE])), bs, None)
    if touch is not None:
        n = out["touch"] = touch + _total(bs, drop=acm.TOUCH_DROP)
        out["touch_parts"] = _parts(n, max(0, inside + _total([b for b in bs if b.btype == bo.DODGE])), bs, None, acm.TOUCH_DROP)
    return out
