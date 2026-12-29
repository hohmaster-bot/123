"""The actions of the downtime (package 86 T): the list of wp/app/data/downtime.json and what a press would give NOW
(a dry run of the command: no rule is counted a second time). Qt-free.

of(where) -> the actions a tab shows; params(action, ...) -> the parameters of its command; refusal() = why not now;
gain() = what one press gives; parts() = where that number comes from (the ability, its least, the course).
"""
import io
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "downtime.json")
with io.open(DATA, encoding="utf-8") as _f:
    ACTIONS = tuple(json.load(_f)["actions"])
DRY_TRAINING = PLENTY_OT = 10 ** 9     # a dry run that cannot fail on the money (to read a price), or on too little OT
PROBE = "probe"                        # the injury of a dry run


def of(where):
    return tuple(a for a in ACTIONS if where in a["where"])


def action(aid):
    return next(a for a in ACTIONS if a["id"] == aid)


def params(act, injury="", craft=False):
    """One press = 1 attention or 1 comfort."""
    out = {} if act["group"] == "cycle" else {"n": 1}
    if act.get("exchange") == "heal":
        out["injury_id"] = injury
    if craft:
        out["craft"] = True
    return out


def refusal(session, act, **choice):
    """Why the press cannot be made now; None = it can."""
    from wp.commands import CommandError, dispatch
    if session.character is None:
        return CommandError("no character", "no_character")
    try:
        dispatch(session.character, act["cmd"], **params(act, **choice))
    except CommandError as e:
        return e
    return None


def gain(session, act, craft=False):
    """What one press gives by the rule, also when it cannot be made now: a dry run of the command on a copy that has
    enough of everything (no rule is counted a second time)."""
    from dataclasses import replace

    from wp.commands import dispatch
    from wp.core.injuries import Injury
    ch = session.character
    if act["group"] == "cycle":
        return dict(dispatch(ch, act["cmd"]).info or {}).get("gain", 0) if act["cmd"] == "end_cycle" else 0
    ch = replace(ch, attention=1, comfort_current=1, trauma=PLENTY_OT, injuries=(Injury(PROBE, "light", 0, jid=PROBE),))
    r = dispatch(ch, act["cmd"], **params(act, PROBE, craft))
    if act["cmd"] == "attention_quests":
        return r.info["quests"]
    if act["cmd"] == "raise_heal_rating":
        return r.state.injuries[0].heal_rating - ch.injuries[0].heal_rating
    field = "ov_craft" if craft else act["field"]
    return abs(getattr(r.state, field) - getattr(ch, field))


def after(session, act, field, injury="", craft=False):
    """The field of the character after one press (it can be made: refusal() was None)."""
    from wp.commands import dispatch
    return getattr(dispatch(session.character, act["cmd"], **params(act, injury, craft)).state, field)


def parts(session, act):
    """Where the number comes from: {"stat", "mod", "course", "least" (the least of the rule, when the ability is under
    it), "inside" (the course is added to the ability before the least and the factor)}; None = not by an ability."""
    from wp.core import training as tr
    from wp.model import attention as att
    from wp.model import derived_view as dv
    from wp.rules_data import rules as rd
    ex = act.get("exchange")
    if ex is None:
        return None
    ch = session.character
    with rd.using(ch):
        mod, course = dv.ability_mod(ch, att.STAT[ex]), att.course(ch, ex)
        if ex == "training":
            comfort = tr.attention_comfort_equivalent(mod + course)
            low = comfort > (mod + course) / float(rd.const("training.attention_comfort_divisor", ch))
            return {"stat": att.STAT[ex], "mod": mod, "course": course, "comfort": comfort, "least": low, "inside": True,
                    "rate": tr.comfort_rate(dv.comfort_exchange_level(ch), dv.comfort_rate_bonus(ch)),
                    "divisor": int(rd.const("training.attention_comfort_divisor", ch))}
        if ex == "base":
            per = rd.const("training.base_point_tenths_per_int", ch)
            tenths = tr.attention_base_tenths(1, mod + course)
            return {"stat": att.STAT[ex], "mod": mod, "course": course, "least": tenths > per * (mod + course),
                    "inside": True, "per": per, "tenths": tenths}
        least = int(rd.const({"ov": "attention.ov_min", "quests": "attention.quests_min"}.get(ex, "injuries.attention_min"), ch))
        return {"stat": att.STAT[ex], "mod": mod, "course": course, "least": least if mod < least else 0,
                "inside": False}


def course_price(session):
    """(the price of a course, the training missing for it)."""
    from wp.rules_data import rules as rd
    price = int(rd.const("training.attention_course_cost", session.character))
    return price, max(0, price - session.character.training)


def qualify_price(session, iid, level):
    """(the price of the next level of an item qualification, the training missing): a dry run of the command."""
    from dataclasses import replace

    from wp.commands import CommandError, dispatch
    ch = replace(session.character, training=DRY_TRAINING)
    try:
        r = dispatch(ch, "buy_item_qualification", iid=iid, to_level=level + 1)
    except CommandError:
        return "", 0
    price = DRY_TRAINING - r.state.training
    return str(price), max(0, price - session.character.training)
