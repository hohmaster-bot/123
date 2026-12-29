"""The throws of a creature (package 89A A4), Qt-free: rows of the same shape as the throws of the character
(wp/app/throw_rows.py), so THE way of all rolls writes them (wp/app/roll_text.py): the name of the creature stands in the
label. The numbers come from the view "summons" (wp/model/summons.py), never from a second formula."""
import re
from typing import NamedTuple

from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_text as rt
from wp.app import throw_rows as tr_rows
from wp.model import attack_view as av

SAVES = ("fort", "ref", "will")
SIGNED = re.compile(r"([+-]?)\s*([^+-]+)")
IS_DICE = re.compile(r"^\d*\s*[dD\u0434\u043a\u041a\u0414]\s*\d+$")     # 1d6, also with the Russian letter
LETTER = re.compile(r"[D\u0434\u043a\u041a\u0414]")
HIT, HURT, SAVE, SKILL, CMB = "attack", "damage", "save", "skill", "cmb"


class Throw(NamedTuple):
    """One throw: what goes to the clipboard, the words of the message, the command that writes it into the log."""
    text: str
    what: str
    command: str
    params: dict


def parts(text):
    """"2d6+1d4+3" -> (("2d6", "1d4"), 3, ""): the dice, the number, the words that are neither."""
    dice, flat, words = [], 0, []
    for sign, body in SIGNED.findall(str(text or "")):
        body = body.strip()
        if IS_DICE.match(body):
            dice.append(("-" if sign == "-" else "") + LETTER.sub("d", body).replace(" ", ""))
        elif body.isdigit():
            flat += -int(body) if sign == "-" else int(body)
        elif body:
            words.append(body)
    return tuple(dice), flat, " ".join(words)


def attack_words(row):
    """The name of a row: its name, or the text the player wrote."""
    return row["name"] or row["text"]


def _made(tr, block, index, fmt, **more):
    """The row of an attack for the text: with labels the name of the creature stands before everything."""
    row = attack_row(tr, block, index, **more)
    return dict(row, name=attack_words(block["attack"]["attacks"][index])) if fmt in rt.NAMED else row


def attack_row(tr, block, index, maxed=False, free=False):
    """An attack of the creature as a throw row; free = out of turn: no penalty of the earlier ones."""
    a = block["attack"]["attacks"][index]
    dice, flat, words = parts(a["damage"])
    extra = tuple((d, 0, "", "", "") for d in dice[1:])
    pen = block["head"]["penalty"] if a["bonus"] is not None and not free else 0
    lines = [("flat", a["base"] or 0, ()), ("iterative", pen, ())]
    said = tuple(x for x in (tr("creature.touch") if a["touch"] else "",
                             tr_rows.save_words(tr, a["save"], a["dc"]) if a["save"] else "", a["note"], words) if x)
    return {"kind": "throw", "name": "%s: %s" % (block["head"]["name"], attack_words(a)), "type": a["kind"], "group": "",
            "wkind": "", "to_hit": (a["bonus"] or 0) + pen, "damage": flat + a["damage_more"], "dice": dice[0] if dice else "",
            "types": (a["dtype"],) if a["dtype"] else (), "parts": extra, "crit_range": int(a["crit_range"]),
            "crit_mult": int(a["crit_mult"]), "lucky": 0, "crit_hint": av.crit_hint(a["crit_mult"]),
            "hit_lines": tuple(x for x in lines if x[1]), "damage_lines": (("flat", flat, ()),) if flat else (),
            "iterative": pen, "creature": True, "maxed": maxed, "hit": "" if a["bonus"] is None else a["kind"], "said": said,
            "available": True}


def damage_label(block, index):
    """"1d8+2" of the button of the damage; "" = the attack has none."""
    a = block["attack"]["attacks"][index]
    if not a["damage"]:
        return ""
    more = a["damage_more"]
    dice, flat, words = parts(a["damage"])
    if words or not more:
        return a["damage"] + ("%+d" % more if more else "")
    return "+".join(dice).replace("+-", "-") + ("%+d" % (flat + more) if flat + more else "")


def _say(row, fmt=rt.ROLLS):
    if fmt == rt.LINES:
        return "".join(rt.NL + rls.said(x) for x in row["said"])
    return "".join(" (%s)" % rt.clean(x) for x in row["said"])


def strike(tr, block, index, fmt=rt.ROLLS, pieces=1, free=False):
    """The attack; pieces = an attack of all pieces of a reference card: a roll each."""
    row = attack_row(tr, block, index, free=free)
    said = _made(tr, block, index, fmt, free=free)
    text = _its(block, rt.NL.join(rt.attack(tr, [x], fmt, (rt.ATTACK,)) + _say(row, fmt) for x in _pieces(said, pieces, fmt)), fmt)
    return Throw(text, "%s %s%+d" % (row["name"], rt.die(), row["to_hit"]) + (" x%d" % pieces if pieces > 1 else ""),
                 "creature_attack", dict({"cid": block["head"]["id"], "attack": index}, **({"free": True} if free else {})))


def _pieces(row, n, fmt):
    """The same row for every piece; in the look with lines each has its number."""
    n = max(1, int(n))
    return [row] * n if n == 1 or fmt != rt.LINES else [dict(row, name="%s %d/%d" % (row["name"], i + 1, n)) for i in range(n)]


def hurt(tr, block, index, fmt=rt.ROLLS, mods=rt.PLAIN, pieces=1):
    row = _made(tr, block, index, fmt)
    text = _its(block, rt.NL.join(rt.damage(tr, x, mods, row["said"], fmt) for x in _pieces(row, pieces, fmt)), fmt)
    name = "%s: %s" % (attack_words(block["attack"]["attacks"][index]), damage_label(block, index))
    return _other(block, HURT, name, text, attack=index)


def press(tr, session, block, fid, aid, asked=None, fmt=rt.ROLLS):
    """A button of the owner's mode pressed by the creature (package 89B): the hit and the damage in one text."""
    from wp.model import actives as ac
    from wp.model import creature_gear as cg
    from wp.model import summons as sm
    ch = session.character
    cr_ = sm.find(ch, block["head"]["id"])
    f, a = ac.find(ch, fid, aid)
    row = cg.press_row(ch, cr_, f, a, sm.numbers(ch, cr_), asked)
    one = dict(block, attack=dict(block["attack"], attacks=(row,)))
    made, whole = _made(tr, one, 0, fmt), attack_row(tr, one, 0)
    out = []
    if row["bonus"] is not None:
        out.append(rt.attack(tr, [made], fmt, (rt.ATTACK,)) + _say(made, fmt))
    if row["damage"]:
        out.append(rt.damage(tr, made, rt.PLAIN, made["said"], fmt))
    return Throw(_its(block, rt.NL.join(out), fmt) if out else "", whole["name"], "creature_press",
                 {"cid": block["head"]["id"], "fid": fid, "aid": aid, "asked": asked})


def _other(block, what, name, text, **more):
    return Throw(text, "%s: %s" % (block["head"]["name"], name), "creature_throw",
                 dict({"cid": block["head"]["id"], "what": what, "name": name}, **more))


def _check(block, what, name, total, fmt=rt.ROLLS):
    full = rt.clean(name) if fmt in rt.NAMED else "%s: %s" % (rt.clean(block["head"]["name"]), rt.clean(name))
    return _other(block, what, "%s %s" % (name, "%+d" % total if total else "0"), _its(block, rt.d20(full, total, fmt=fmt), fmt))


def _its(block, text, fmt):
    """In the look with labels the throw is the creature's: its own name in bold, not the hero's. (The lines: Throw.who.)"""
    return rl.whose(rt.clean(block["head"]["name"]), text) if fmt == rt.LABELS else text


def save(tr, block, key, fmt=rt.ROLLS):
    return _check(block, SAVE, tr("number." + key), block["defence"]["saves"][key] or 0, fmt)


def skill(tr, block, index, fmt=rt.ROLLS):
    name, total = block["skills"][index]
    return _check(block, SKILL, name, total, fmt)


def cmb(tr, block, fmt=rt.ROLLS):
    return _check(block, CMB, tr("creature.cmb"), block["attack"]["cmb"] or 0, fmt)
