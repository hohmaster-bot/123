"""The actions of the downtime (package 86 T): the list of wp/app/data/downtime.json and what a press would give NOW
(a dry run of the command: no rule is counted a second time). Qt-free.

of(where) -> the actions a tab shows; params(action, values) -> the parameters of its command;
preview(session, action, values) -> (((field, change), ...), the info of the command, refusal or None).
"""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "downtime.json")
with io.open(DATA, encoding="utf-8") as _f:
    ACTIONS = tuple(json.load(_f)["actions"])
FIELDS = ("training", "attention", "comfort_current", "ov", "ov_craft", "trauma", "base_points_tenths")


def of(where):
    return tuple(a for a in ACTIONS if where in a["where"])


def action(aid):
    return next(a for a in ACTIONS if a["id"] == aid)


def params(act, values):
    out = {}
    for name in act["fields"]:
        if name == "n":
            out["n"] = int(values.get("n") or 1)
        elif name == "injury":
            out["injury_id"] = values.get("injury") or ""
        elif name == "craft":
            out["craft"] = bool(values.get("craft"))
    return out


def preview(session, act, values):
    from wp.commands import CommandError, dispatch
    ch = session.character
    if ch is None:
        return (), {}, CommandError("no character", "no_character")
    try:
        r = dispatch(ch, act["cmd"], **params(act, values))
    except CommandError as e:
        return (), {}, e
    got = tuple((f, getattr(r.state, f) - getattr(ch, f)) for f in FIELDS
                if getattr(r.state, f) != getattr(ch, f))
    return got, dict(r.info or {}), None
