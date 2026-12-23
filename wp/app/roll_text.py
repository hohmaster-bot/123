"""The text of a roll for Roll20 (package 79b part E), without Qt. The program rolls NO dice: it only writes. Every number
comes from the existing views (the attack rows, the maneuver rows, the Sources of a skill or a save), never from a second
formula.

Roll20: "/r <formula> \\ <free text>"; "[[...]]" is a roll inside a line; "[label]" stands right after a number or a die;
"1d20cs>19" shows the die as a critical from 19 up. Two formats: "rolls" (a line a roll) and "labels" (one line, every
part with its name). Negative numbers are "-2", never "+-2"; parts of 0 are left out."""
import re

from wp.app import number_tips as nt
from wp.app.attack_words import line_label
from wp.rules_data import rules as rd

ROLLS, LABELS = FORMATS = ("rolls", "labels")
ATTACK, DAMAGE, LUCKY = PARTS = ("attack", "damage", "lucky")
FORBIDDEN = re.compile(r"[\[\]{}|\\@%&#?]")        # Roll20 reads these signs: never inside a label or a name
SPACES = re.compile(r"\s+")
NL = "\n"


def clean(text):
    """A name or a label without the signs Roll20 reads and without line breaks."""
    return SPACES.sub(" ", FORBIDDEN.sub(" ", str(text))).strip()


def die():
    return "1d%d" % rd.const("dice.d20_faces")


def _term(value, label=""):
    """"+3[Str]", "-2"; "" for a part of 0."""
    if not value:
        return ""
    return "%+d%s" % (int(value), "[%s]" % clean(label) if label and clean(label) else "")


def _labelled(total, parts):
    """The parts of a number with their names; what the parts do not add up to stays as a number without one."""
    out = "".join(_term(v, label) for label, v in parts)
    return out + _term(int(total) - sum(int(v) for _label, v in parts))


def _join(terms):
    """"2d6+3+1d6": terms as written after a sign; the first one loses its "+"; nothing at all = "0"."""
    text = "".join(terms)
    return (text[1:] if text.startswith("+") else text) or "0"


def _plus(dice, label=""):
    """A dice term with its sign: "1d6" -> "+1d6[fire]"."""
    if not dice:
        return ""
    body = str(dice).strip()
    signed = body if body.startswith("-") else "+" + body
    return signed + ("[%s]" % clean(label) if label and clean(label) else "")


def threat(value):
    """"19-20" or "20": the range of the die that threatens."""
    top = rd.const("dice.d20_faces")
    return "%d-%d" % (value, top) if value < top else str(top)


def type_word(tr, dtype):
    return tr("damage_type." + dtype) if dtype else ""


def _types(row):
    out = []
    for t in tuple(row["types"]) + tuple(dtype for _dice, _flat, dtype, _note, _source in row["parts"]):
        if t and t not in out:
            out.append(t)
    return out


def hit_formula(row, lines=None):
    """lines: [(label, value)] for the format with names; None = the total only."""
    head = "%scs>%d" % (die(), row["crit_range"])
    return head + (_term(row["to_hit"]) if lines is None else _labelled(row["to_hit"], lines))


def damage_formula(tr, row, lines=None):
    """The dice of the weapon, the flat bonus, then every extra part (package 73)."""
    named = lines is not None
    terms = [_plus(row["dice"])]
    terms.append(_labelled(row["damage"], lines) if named else _term(row["damage"]))
    for dice, flat, dtype, note, _source in row["parts"]:
        label = (type_word(tr, dtype) or note) if named else ""
        if dice:
            terms += [_plus(dice, label), _term(flat, label)]
        else:
            terms.append(_term(flat, label))
    return _join(terms)


def _roll(formula, name, what):
    return "/r %s \\ %s" % (formula, "%s: %s" % (name, what) if what else name)


def lines_of(tr, rows):
    """[(label, value)] of hit_lines / damage_lines, in the words of the hover."""
    return [(line_label(tr, label), value) for label, value, _sources in rows]


def _rolls(tr, row, parts):
    name = clean(row["name"])
    out = []
    if ATTACK in parts:
        out.append(_roll(hit_formula(row), name, tr("roll.attack", crit=threat(row["crit_range"]), mult=row["crit_mult"])))
    if DAMAGE in parts:
        types = " + ".join(clean(type_word(tr, t)) for t in _types(row))
        out.append(_roll(damage_formula(tr, row), name, tr("roll.damage_types", types=types) if types else tr("roll.damage")))
    if LUCKY in parts:
        out.append(_roll("%scs>%d" % (die(), row["lucky"]), name, tr("roll.lucky", value=row["lucky"])))
    return out


def _labels(tr, row, parts):
    out = []
    if ATTACK in parts:
        out.append("%s [[%s]]" % (tr("roll.word.attack"), hit_formula(row, lines_of(tr, row["hit_lines"]))))
    if DAMAGE in parts:
        out.append("%s [[%s]]" % (tr("roll.word.damage"), damage_formula(tr, row, lines_of(tr, row["damage_lines"]))))
    if LUCKY in parts:
        out.append("%s [[%scs>%d]]" % (tr("roll.word.lucky"), die(), row["lucky"]))
    return ["%s: %s" % (clean(row["name"]), ", ".join(out))] if out else []


def attack(tr, rows, fmt=ROLLS, parts=(ATTACK, DAMAGE)):
    """rows: the attack rows of one press (two weapons = both hands in one text), each with "name" already in words."""
    if fmt == LABELS:
        return "; ".join(x for row in rows for x in _labels(tr, row, parts))
    return NL.join(x for row in rows for x in _rolls(tr, row, parts))


def maneuver(tr, name, rows, fmt=ROLLS, parts=(ATTACK, DAMAGE)):
    """rows: one attack-like row per matching weapon (their numbers are the ones the maneuver row shows)."""
    shown = [dict(r, name="%s (%s)" % (name, r["name"])) for r in rows]
    return attack(tr, shown, fmt, tuple(p for p in parts if p != LUCKY))


def combat_maneuver(tr, name, rows):
    """The check of the combat maneuver (trip and so on): the number of the maneuver row."""
    return NL.join(_roll(die() + _term(cmb), "%s (%s)" % (clean(name), clean(weapon)), tr("roll.cmb")) for weapon, cmb in rows)


def check(tr, session, number, name, fmt=ROLLS):
    """A skill ("skill:<id>") or a save ("fort" ...): the total of its Sources view."""
    view = session.view("sources", number=number)
    total = int(view["total"])
    if fmt != LABELS:
        return _roll(die() + _term(total), clean(name), "")
    parts = [(nt.row_name(tr, session, r), r["value"]) for r in view["rows"] if r["counted"] and r["value"]]
    return "%s: [[%s%s]]" % (clean(name), die(), _labelled(total, parts))


def _strike(tr, row, name, fmt, parts, with_damage, extra_hit=0):
    """One strike of a special attack: the roll to hit and the damage; extra_hit = the own number of an extra strike."""
    shown = dict(row, name=name)
    if extra_hit:
        shown["to_hit"] = row["to_hit"] + extra_hit
        shown["hit_lines"] = tuple(row["hit_lines"]) + (("special_extra", extra_hit, ()),)
    wanted = tuple(p for p in parts if p == ATTACK or p == DAMAGE and with_damage)
    return attack(tr, [shown], fmt, wanted)


def special(tr, row, index, fmt=ROLLS, parts=(ATTACK, DAMAGE)):
    """The whole text of one press of a special attack or a maneuver (package 83 C2): the strikes, the extra strikes
    "if it hit", the save and the texts. row: a maneuver row with its names in words ("weapon_names" per entry);
    index = the entry (the weapon) pressed."""
    from wp.app import special_rows as sr
    name = clean(row["name"])
    out = []
    entries = row["rows"]
    every = range(len(entries)) if row["per_natural"] else (index,)
    for i in every:
        entry = entries[i]
        weapon = "%s (%s)" % (name, clean(row["weapon_names"][i]))
        damage = row["damage_mode"] != "none"
        if row["roll"] == "none":
            if damage:
                out.append(_roll(damage_formula(tr, entry), weapon, tr("roll.damage")))
            continue
        n = row["strikes"][i]
        for k in range(n):
            label = "%s %d/%d" % (weapon, k + 1, n) if n > 1 else weapon
            if row["roll"] == "cmb":
                _name, _hit, _damage, check = row["weapons"][i]
                out.append(_roll(die() + _term(check), label, tr("roll.cmb")))
            else:
                out.append(_strike(tr, entry, label, fmt, parts, damage))
        for k in range(row["extra"]):
            label = tr("special.roll.extra", name=weapon)
            if row["extra"] > 1:
                label = "%s %d/%d" % (label, k + 1, row["extra"])
            out.append(_strike(tr, entry, label, fmt, parts, damage, row["extra_hit"]))
    if row["save"]:
        out.append("%s: %s" % (name, clean(sr.save_text(tr, row))))
    if row["text"]:
        out.append("%s: %s" % (name, clean(row["text"])))
    if row["text_hit"]:
        out.append("%s: %s: %s" % (name, tr("special.roll.if_hit"), clean(row["text_hit"])))
    return NL.join(x for x in out if x)
