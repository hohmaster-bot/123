"""The text of a roll for Roll20 (package 79b part E), without Qt. The program rolls NO dice: it only writes. Every number
comes from the existing views (the attack rows, the maneuver rows, the Sources of a skill or a save), never from a second
formula.

Roll20: "/r <formula> \\ <free text>"; "[[...]]" is a roll inside a line; "[label]" stands right after a number or a die;
"1d20cs>19" shows the die as a critical from 19 up. Three formats: "lines" (package 95: the default for everybody who never chose; one
message of several lines, roll_lines.py), "labels" (one line, every part with its short name, the shape in roll_line.py) and "rolls" (a line a roll, "/r"). Negative numbers are "-2", never
"+-2"; parts of 0 are left out."""
import re
from typing import NamedTuple

from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.core import dice as dc
from wp.rules_data import rules as rd

ROLLS, LABELS, LINES = ("rolls", "labels", "lines")
NAMED = (LABELS, LINES)               # the looks that say the sources inside the box
FORMATS = (LINES, LABELS, ROLLS)             # as the list of the settings shows them
ATTACK, DAMAGE, LUCKY = PARTS = ("attack", "damage", "lucky")
TWICE, THRICE = 2, 3                   # the x2 and x3 of an ability: words of the macro, no numbers of a rule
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


def number_box(total, parts=(), kind=rl.OTHER, row=None, crit=0):
    """"[[1d20+4[BAB] ]]": a throw of the d20 with its named parts; crit = the die is shown as a critical from this number up."""
    head = die() + ("cs>%d" % crit if crit and crit < rd.const("dice.d20_faces") else "")
    return rl.box(head + _labelled(total, parts), kind, row)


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


def _marks(row):
    """", magical, silver": what an ability says about the damage of every attack (package 87C)."""
    return "".join(", " + clean(x) for x in row.get("marks") or ())


def hit_formula(row, lines=None):
    """lines: [(label, value)] for the format with names; None = the total only."""
    head = "%scs>%d" % (die(), row["crit_range"])
    return head + (_term(row["to_hit"]) if lines is None else _labelled(row["to_hit"], lines))


class Mods(NamedTuple):
    """What the switches make of a damage (package 87A M6a): the dice at their maximum, x2, the add-ons (dice, number,
    type, name)."""
    maxed: bool = False
    double: bool = False
    adds: tuple = ()
    as_type: str = ""                  # package 87D N6: the own damage is of this type
    said: tuple = ()                   # the words of the switches ("nonlethal"), the damage together with the attack
    triple: bool = False               # queue task 65: x3 in the place of x2 (a lance)


PLAIN = Mods()


def most(dice):
    """The largest roll of "3d6+1" as text: "19"; what is no dice stays as it is."""
    if not dc.valid(dice):
        return dice
    d = dc.parse(dice)
    return str(d.count * d.size + d.bonus)


def damage_formula(tr, row, lines=None, mods=PLAIN):
    """The dice of the weapon, the flat bonus, then every extra part (package 73). First the maximum with all the bonuses,
    then x2 in brackets: "(18+9)*2"."""
    named = lines is not None
    die_of = most if mods.maxed or row.get("maxed") else (lambda dice: dice)
    terms = [_plus(die_of(row["dice"]))]
    terms.append(_labelled(row["damage"], lines) if named else _term(row["damage"]))
    adds = tuple((dice, flat, dtype, name, "") for dice, flat, dtype, name in mods.adds)
    for dice, flat, dtype, note, _source in tuple(row["parts"]) + adds:
        dice = die_of(dice)
        label = (type_word(tr, dtype) or note) if named else ""
        if dice:
            terms += [_plus(dice, label), _term(flat, label)]
        else:
            terms.append(_term(flat, label))
    text = _join(terms)
    if row.get("halved"):                                # package 87D N3: the whole of this press, x2 or half of it
        if mods.triple:
            return "floor((%s)*%d/%d)" % (text, THRICE, TWICE)
        return text if mods.double or row.get("doubled") else "floor((%s)/%d)" % (text, TWICE)
    n = (THRICE if mods.triple else TWICE if mods.double else 1) * (TWICE if row.get("doubled") else 1)
    return "(%s)*%d" % (text, n) if n > 1 else text


def mods_words(tr, mods):
    """" x2, maksimum": what is in the damage besides the attack itself ("" = nothing)."""
    out = (" " + tr("strike.word.triple" if mods.triple else "strike.word.double")) if mods.triple or mods.double else ""
    more = ([tr("strike.word.max")] if mods.maxed else []) + [clean(name) if name.startswith(tr("strike.addon").lower()) else "+" + clean(name) for _d, _f, _t, name in mods.adds if name]
    return out + "".join(", " + x for x in more + [clean(x) for x in mods.said])


def confirm_bonus(row):
    """RULES/combat.md "Crit": +0 / +4 / +8 to the confirmation by the multiplier of the weapon, and what feats and switches add."""
    return crit_hint(row) + sum(n for _label, n, _sources in row.get("confirm_lines") or ())


def crit_hint(row):
    return int(row["crit_hint"] or 0)


def damage_word(tr, row):
    """What is thrown: "damage"; a throw of a spell may say "healing" ... (package 91)."""
    word = clean(row.get("word") or "")
    return word[:1].lower() + word[1:] if word else tr("roll.word.damage")


def damage(tr, row, mods=PLAIN, texts=(), fmt=ROLLS, instead=False):
    """The damage of one hit as a throw of its own; texts = the words of the switches; instead = "in place of the last"."""
    if fmt == LINES:
        return rls.damage(tr, row, mods, texts, instead)
    name, words = clean(row["name"]), mods_words(tr, mods)
    said = "".join(" (%s)" % clean(x) for x in texts if x) + ((" - " + tr("strike.instead")) if instead else "")
    if fmt == LABELS:
        formula = damage_formula(tr, row, lines_of(tr, row["damage_lines"]), mods)
        return "%s, %s%s %s%s%s" % (name, damage_word(tr, row), words, rl.box(formula, rl.HURT, row), _type_words(tr, row, mods), said)
    row = dict(row, types=(mods.as_type,)) if mods.as_type else row
    types = " + ".join(clean(type_word(tr, t)) for t in _types(dict(row, parts=tuple(row["parts"]) + tuple(
        (d, f, t, n, "") for d, f, t, n in mods.adds))))
    return _roll(damage_formula(tr, row, mods=mods), name,
                 damage_word(tr, row) + words + (", " + types if types else "") + _marks(row) + said)


def _type_words(tr, row, mods):
    """" (fire)": the types nobody named inside the box (the own dice of the attack have no label)."""
    types = (mods.as_type,) if mods.as_type else tuple(t for t in row["types"] if t)
    return " (%s)" % " + ".join(clean(type_word(tr, t)) for t in types) if types else ""


def _roll(formula, name, what, fmt=ROLLS):
    """A plain throw; in the labels look what is done stands before it."""
    if fmt == LINES:
        return rls.check(name, what, rl.box(formula))
    if fmt == LABELS:
        return "%s %s" % (", ".join(x for x in (name, what) if x), rl.box(formula))
    return "/r %s \\ %s" % (formula, "%s: %s" % (name, what) if what else name)


def die_roll(die, name, what, fmt=ROLLS):
    """One die without a number: the HP of a new level."""
    return _roll("1d%d" % int(die), name, what, fmt)


def d20(name, total, parts=(), what="", fmt=ROLLS):
    """THE throw of a d20 with a number that is no attack: a check, a maneuver, a creature; parts = ((short name, value), ...)."""
    if fmt == LINES:
        return rls.check(name, what, number_box(total, parts))
    if fmt == LABELS:
        return "%s %s" % (", ".join(x for x in (name, what) if x), number_box(total, parts))
    return _roll(die() + _term(total), name, what)


def _notes(row, key):
    """Package 93: the words a line of the weapon group puts beside the throw."""
    return "".join(" (%s)" % clean(x) for x in row.get(key) or ())


def lines_of(tr, rows):
    """[(label, value)] of hit_lines / damage_lines, in the words of the hover."""
    return [(rl.label(tr, label, sources), value) for label, value, sources in rows]


def _rolls(tr, row, parts, mods=PLAIN):
    name = clean(row["name"])
    row = dict(row, types=(mods.as_type,)) if mods.as_type else row
    out = []
    if ATTACK in parts:
        out.append(_roll(hit_formula(row), name, tr("roll.attack", crit=threat(row["crit_range"]), mult=row["crit_mult"]) + _notes(row, "notes_hit")))
    if DAMAGE in parts:
        types = " + ".join(clean(type_word(tr, t)) for t in _types(row))
        out.append(_roll(damage_formula(tr, row, mods=mods), name,
                         (tr("roll.damage_types", types=types) if types else tr("roll.damage")) + mods_words(tr, mods) + _notes(row, "notes")))
    if LUCKY in parts:
        out.append(_roll("%scs>%d" % (die(), row["lucky"]), name, tr("roll.lucky", value=row["lucky"])))
    return out


def crit_said(tr, row):
    """"crit 19-20 x2, confirmation +0", and how far the weapon reaches."""
    out = tr("attack.crit", range=threat(row["crit_range"]), mult=row["crit_mult"], bonus="%+d" % confirm_bonus(row))
    return out + (", " + tr("card.feet", n=row["range_ft"]) if row.get("range_ft") else "")


def _labels(tr, row, parts, mods=PLAIN):
    out, name = [], clean(row["name"])
    if ATTACK in parts:
        hit = number_box(row["to_hit"], lines_of(tr, row["hit_lines"]), rl.HIT, row, row["crit_range"])
        out.append("%s %s, %s%s" % (name, hit, crit_said(tr, row), _notes(row, "notes_hit")))
    if DAMAGE in parts:
        formula = damage_formula(tr, row, lines_of(tr, row["damage_lines"]), mods)
        out.append("%s%s %s%s%s" % (tr("roll.word.damage"), mods_words(tr, mods), rl.box(formula, rl.HURT, row), _type_words(tr, row, mods),
                                    _notes(row, "notes")))
    if LUCKY in parts:
        out.append("%s %d+ %s" % (tr("roll.word.lucky"), row["lucky"], number_box(0, (), rl.LUCKY, row, row["lucky"])))
    return [", ".join(([] if ATTACK in parts else [name]) + out)] if out else []


def attack(tr, rows, fmt=ROLLS, parts=(ATTACK, DAMAGE), mods=PLAIN):
    """rows: the attack rows of one press (two weapons = both hands in one text), each with "name" already in words."""
    if fmt == LINES:
        return NL.join(rls.attack(tr, row, _hurting(row, parts, mods), mods) for row in rows)
    if fmt == LABELS:
        return rl.JOIN.join(x for row in rows for x in _labels(tr, row, _hurting(row, parts, mods), mods))
    return NL.join(x for row in rows for x in _rolls(tr, row, _hurting(row, parts, mods), mods))


def _hurting(row, parts, mods):
    """Package 87D: a net does no damage, so nothing is said of it."""
    if row["dice"] or row["damage"] or row["parts"] or mods.adds or row.get("extra_dice"):
        return parts
    return tuple(p for p in parts if p != DAMAGE)


def maneuver(tr, name, rows, fmt=ROLLS, parts=(ATTACK, DAMAGE)):
    """rows: one attack-like row per matching weapon (their numbers are the ones the maneuver row shows)."""
    shown = [dict(r, name="%s (%s)" % (name, r["name"])) for r in rows]
    return attack(tr, shown, fmt, tuple(p for p in parts if p != LUCKY))


def combat_maneuver(tr, name, rows, fmt=ROLLS):
    """The check of the combat maneuver (trip and so on): the number of the maneuver row."""
    return NL.join(d20("%s (%s)" % (clean(name), clean(weapon)), cmb, (), tr("roll.cmb"), fmt) for weapon, cmb in rows)


def check(tr, session, number, name, fmt=ROLLS):
    """A skill ("skill:<id>") or a save ("fort" ...): the total of its Sources view."""
    view = session.view("sources", number=number)
    total = int(view["total"])
    return d20(clean(name), total, sources_of(tr, session, view), "", fmt)


def sources_of(tr, session, view):
    """((short name, value), ...) of a view "sources"."""
    return tuple((rl.source(tr, session, r), r["value"]) for r in view["rows"] if r["counted"] and r["value"])


def plain_check(name, total, when="", fmt=ROLLS, parts=()):
    """1d20 + a total counted by the card of the number: an ability, or a save with its condition (package 94 B.10)."""
    return d20(clean(name + (", " + when if when else "")), total, parts, "", fmt)


def number_check(tr, ch, feat, a, fmt=ROLLS):
    """1d20 + a number of the ability (package 88)."""
    from wp.model import class_view as cv
    n = next((x for x in feat.numbers if x.nid == a.rolls), None)
    total = cv.formula_value(ch, n.formula) if n is not None else 0
    return d20(clean(a.name), total, ((n.name or a.name, total),) if n is not None else (), "", fmt)


def _cmb_parts(tr, entry):
    """Where the number of a combat maneuver comes from, when the row of the weapon says it."""
    return lines_of(tr, entry.get("cmb_lines") or ())


def _strike(tr, row, name, fmt, parts, with_damage, extra_hit=0, mods=PLAIN):
    """One strike of a special attack: the roll to hit and the damage; extra_hit = the own number of an extra strike."""
    shown = dict(row, name=name)
    if extra_hit:
        shown["to_hit"] = row["to_hit"] + extra_hit
        shown["hit_lines"] = tuple(row["hit_lines"]) + (("special_extra", extra_hit, ()),)
    wanted = tuple(p for p in parts if p == ATTACK or p == DAMAGE and with_damage or p == LUCKY and row.get("with_lucky"))
    return attack(tr, [shown], fmt, wanted, mods)


def special(tr, row, index, fmt=ROLLS, parts=(ATTACK, DAMAGE), mods=PLAIN):
    """The whole text of one press of a special attack or a maneuver (package 83 C2): the strikes, the extra strikes
    "if it hit", the save and the texts. row: a maneuver row with its names in words ("weapon_names" per entry);
    index = the entry (the weapon) pressed."""
    from wp.app import special_rows as sr
    name = clean(row["name"])
    out = []
    entries = row["rows"]
    every = range(len(entries)) if row["per_natural"] else (index,)
    pairs = row.get("seconds") or (None,) * len(entries)          # package 87B: the second weapon of a paired technique

    def said(whose, words):                                       # in the look with lines the name stands above already
        return rls.said(words) if fmt == LINES else "%s: %s" % (whose, words)
    rolled = []                                                   # package 95R: what lasts for one roll to hit is only in the first

    def struck(entry, *args):
        got = _strike(tr, dict(entry, **entry["later"]) if rolled and entry.get("later") else entry, *args)
        rolled.append(1)
        return got
    for i, entry in [(i, x) for i in every for x in (entries[i], pairs[i]) if x is not None]:
        weapon = "%s (%s)" % (name, clean(row["weapon_names"][i] if entry is entries[i] else entry["name"]))
        damage = row["damage_mode"] != "none"
        if row.get("maneuver") and row["roll"] != "cmb":               # package 87D N10: the maneuver AND the attack
            _name, _hit, _damage, check = row["weapons"][i]
            out.append(d20("%s: %s" % (weapon, clean(tr("std.maneuver." + row["maneuver"]))), check, _cmb_parts(tr, entry), tr("std.check"), fmt))
        if row["roll"] == "none":
            if damage:
                word = tr("spell_what.heal").lower() if row.get("heals") else tr("roll.damage")       # package 91
                named = lines_of(tr, entry["damage_lines"]) if fmt in NAMED else None
                out.append(_roll(damage_formula(tr, entry, named, PLAIN if row.get("heals") else mods), weapon, word, fmt))
            continue
        n = row["strikes"][i] * max(1, row.get("targets", 0))         # package 87A: so many targets, one press
        for k in range(n):
            label = "%s %d/%d" % (weapon, k + 1, n) if n > 1 else weapon
            if row["roll"] == "cmb" and row.get("maneuver"):
                label = "%s: %s" % (label, clean(tr("std.maneuver." + row["maneuver"])))
            if row["roll"] == "cmb":
                _name, _hit, _damage, check = row["weapons"][i]
                out.append(d20(label, check, _cmb_parts(tr, entry), tr("roll.cmb"), fmt))
            elif row.get("auto_hit"):                                  # package 87C: no roll, only its damage
                if ATTACK in parts:
                    out.append(rls.joined((rls.head(tr, label), said("", tr("special.roll.auto_hit")))) if fmt == LINES else said(label, tr("special.roll.auto_hit")))
                if DAMAGE in parts:
                    out.append(_strike(tr, entry, label, fmt, (DAMAGE,), damage, mods=mods))
            else:
                out.append(struck(entry, label, fmt, parts, damage, 0, mods))
        for k in range(row["extra"] * max(1, row.get("targets", 0))):
            label = tr("special.roll.extra", name=weapon)
            if row["extra"] * max(1, row.get("targets", 0)) > 1:
                label = "%s %d/%d" % (label, k + 1, row["extra"] * max(1, row.get("targets", 0)))
            out.append(struck(entry, label, fmt, parts, damage, row["extra_hit"], mods))
    word, hit, more = row.get("if") or ("", 0, "")
    more = row["if_more"][index] if row.get("if_more") else more
    if word and (hit or more) and ATTACK in parts:       # package 87A: a condition the program cannot know, said only
        out.append(said(name, " ".join([clean(word)] + ([tr("strike.if_hit", n="%+d" % hit)] if hit else [])
                                       + ([tr("strike.if_damage", n=more if isinstance(more, str) else "%+d" % more)] if more else []))))
    if row["save"]:
        out.append(said(name, clean(sr.save_text(tr, row))))
    if row["text"]:
        out.append(said(name, clean(row["text"])))
    if row["text_hit"]:
        out.append(said(name, "%s: %s" % (tr("special.roll.if_hit"), clean(row["text_hit"]))))
    return NL.join(x for x in out if x)
