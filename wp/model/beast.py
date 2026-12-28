"""A creature that comes by itself (package 94B, owner 2026-12-28; the data: rules_data/beasts.json): the tokens of hatred of the
eldrimancer. rule(ch) = the row of the data the hero has, or None. near(ch) = (the tokens, how many it needs, is the pressure low)."""
import json
import os

from wp.model import class_view as cv

with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "beasts.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
RULES, TOUCH_FIRST = _DATA["beasts"], tuple(_DATA["touch_first"])


def rule(ch):
    bases = {cv.base_id(f) for f in ch.feats}
    return next((r for r in RULES if r["ability"] in bases), None)


def tokens(ch, r):
    return next((p.current for p in ch.pools if p.pid == r["pool"]), 0)


def low(ch):
    return ch.morale_scale < 0


def near(ch):
    r = rule(ch)
    return (0, 0, False) if r is None else (int(tokens(ch, r)), ch.level + 1, low(ch))


def circle(ch, r):
    from wp.model import classes
    return int(classes.max_circle(ch) or 0) + r["circle"]
