"""The look "lines" of a roll (package 95, 0b; the owner, 28 Dec 23:38-23:42), without Qt: ONE message of several lines, no name of the hero:

    **Long bow, aimed**
    Hit - [[1d20+4[BAB] ]]
    Lucky 18+ - [[1d20cs>18 ]]

A dash between the word and the number; the DC and the caster level right under the name of a spell; the crit in words only while the
result is not read. The makers of roll_text.py give marked lines (mark), joined like the lines of the other looks; finish(...) puts the
lines of one name together in their order and writes the message. It begins with ONE and a line break: the sign says that the lines are
one message (wp/roll20/page.py) and keeps the break when the page cuts an empty first line off."""
import re

from wp.app import roll_line as rl
from wp.rules_data import rules as rd

ONE = rl.ONE
SIGN, CUT = "\x01", "\x02"             # inside the marked text only; finish takes them out
HEAD, UNDER, HIT, HURT, LUCKY, SAID, CRIT = "0123456"
NL = "\n"
DASH = " - "
COUNT = re.compile(r"^(.*\S) (?P<i>\d+)/(?P<n>\d+)$")
SAVES = {"will": "will", "fortitude": "fort", "fort": "fort", "reflex": "ref", "ref": "ref"}
HOW = {"negates": "negates", "half": "half", "halves": "half", "partial": "partial", "disbelief": "disbelief", "disbelieves": "disbelief"}
SAVE = re.compile(r"\b(%s)\b(?:\s+(%s)\b)?" % ("|".join(SAVES), "|".join(HOW)), re.I)
PARTS = re.compile(r"\s+or\s+|;\s*|,\s*(?![^()]*\))")      # "Will half (harmless) or Will half; see text"
NO_SAVE = ("", "none", "no", "-", "\u2014")


def plain(text):
    from wp.app import roll_text as rt
    return rt.clean(str(text).replace("*", " ").replace(SIGN, " ").replace(CUT, " "))


def big(text):
    return text[:1].upper() + text[1:]


def mark(rank, *fields):
    return SIGN + rank + CUT.join(fields)


def head(tr, name):
    """The name of the thing; its way of being pressed in small letters: "Long bow, aimed"."""
    for way in ("way.aimed", "way.aggressive"):
        name = name.replace(", " + tr(way), ", " + tr(way + ".short").lower())
    return mark(HEAD, plain(name))


def renamed(tr, text, names, way):
    """The marked text with the way of the press behind these names."""
    for n in names:
        text = (text + NL).replace(head(tr, n) + NL, head(tr, "%s, %s" % (n, tr("way." + way))) + NL)[:-1]
    return text


def said(text):
    return mark(SAID, plain(text)) if plain(text) else ""


def thrown(word, box):
    return mark(HIT, big(word), box)


def joined(lines):
    return NL.join(x for x in lines if x)


# ------------------------------------------------------------------ the damage: a box for every kind
def _word_of(tr, dtype):
    return tr("roll.hurt." + dtype) if tr("roll.hurt." + dtype) != "roll.hurt." + dtype else "%s (%s)" % (big(tr("roll.word.damage")), plain(dtype))


def _kinds(row, mods):
    """[(the types, the row with only this damage, its add-ons), ...]: the own damage with what has no type first."""
    own = (mods.as_type,) if mods.as_type else tuple(t for t in row["types"] if t)
    parts, adds = tuple(row["parts"]), tuple(mods.adds)
    if row.get("halved"):                                   # half of the whole: one number (package 87D N3)
        return [(own, row, adds)]
    typed = []
    for t in [t for _d, _f, t, _n, _s in parts] + [t for _d, _f, t, _n in adds]:
        if t and (t,) != own and t not in typed:
            typed.append(t)

    def of(kinds):                                          # the type is the word of the line: inside the box stands who gives it
        return (tuple((d, f, "", note, src) for d, f, t, note, src in parts if t in kinds),
                tuple((d, f, "", name) for d, f, t, name in adds if t in kinds))
    out = []
    mine, more = of(("",) + (own if len(own) == 1 else ()))
    if row["dice"] or row["damage"] or mine or more or not typed:
        out.append((own, dict(row, parts=mine), more))
    for t in typed:
        mine, more = of((t,))
        out.append(((t,), dict(row, dice="", damage=0, damage_lines=(), parts=mine), more))
    return out


def _weapon(row):
    """Is it struck with a weapon or a limb; else a spell, an ability or a thing, whose damage says its kind at once."""
    return row.get("kind") != "throw" or bool(row.get("creature"))


def hurt(tr, row, mods):
    """The lines of the damage; finish chooses the words: alone "Piercing", with the roll to hit "Damage", of several "Damage by fire"."""
    from wp.app import roll_text as rt
    out, word = [], plain(row.get("word") or "")
    for types, one, adds in _kinds(row, mods):
        formula = rt.damage_formula(tr, one, rt.lines_of(tr, one["damage_lines"]), mods._replace(adds=adds))
        kind = " + ".join(plain(rt.type_word(tr, t)) for t in types)
        several = _word_of(tr, types[0]) if len(types) == 1 else big(tr("roll.word.damage")) + (" (%s)" % kind if kind else "")
        if _weapon(row):
            words = big(kind) or big(tr("roll.word.damage")), big(tr("roll.word.damage")), several, "1"
        else:
            own = big(word) + (" (%s)" % kind if kind else "") if word and word != plain(tr("spell_what.damage")) else several
            words = own, own, own, ""
        out.append(mark(HURT, *words, rl.box(formula, rl.HURT, row, words[0])))
    return out


def nothing(row, mods):
    return not (row["dice"] or row["damage"] or row["parts"] or mods.adds)


def damage(tr, row, mods, texts, instead):
    from wp.app import roll_text as rt
    words = rt.mods_words(tr, mods).strip(" ,")
    texts = [t for t in texts if t != row.get("save_said")]              # the save stands with its DC under the name
    return joined([head(tr, row["name"]), _under(row)] + ([] if nothing(row, mods) else hurt(tr, row, mods))
                  + [said(words)] + [said(t) for t in texts if t] + ([said(tr("strike.instead"))] if instead else []))


def _under(row):
    return mark(UNDER, plain(row["under"])) if row.get("under") else ""


# ------------------------------------------------------------------ the attack
def attack(tr, row, parts, mods):
    from wp.app import roll_text as rt
    out = [head(tr, row["name"]), _under(row)]
    if rt.ATTACK in parts:
        touch = str(row.get("hit") or "").endswith("touch")
        out.append(thrown(tr("roll.line.hit_touch" if touch else "roll.line.hit"),
                          rt.number_box(row["to_hit"], rt.lines_of(tr, row["hit_lines"]), rl.HIT, row, row["crit_range"])))
        out += [said(x) for x in row.get("notes_hit") or ()]
        out.append(mark(CRIT, tr("attack.crit", range=rt.threat(row["crit_range"]), mult=row["crit_mult"], bonus="%+d" % rt.confirm_bonus(row))))
    if rt.DAMAGE in parts:
        out += hurt(tr, row, mods) + [said(rt.mods_words(tr, mods).strip(" ,"))] + [said(x) for x in row.get("notes") or ()]
    if rt.LUCKY in parts:
        out.append(mark(LUCKY, "%s %d+" % (big(tr("roll.word.lucky")), row["lucky"]), rt.number_box(0, (), rl.LUCKY, row, row["lucky"])))
    return joined(out)


def check(name, what, box):
    """A throw of its own: "Stealth - [[..]]"; with a second word the name stands above."""
    return joined([mark(HEAD, plain(name)), thrown(plain(what), box)]) if what else thrown(plain(name), box)


# ------------------------------------------------------------------ a spell
def save_words(tr, save, harmless=False):
    """None = the spell has no save; "" = it has one the program cannot read; "Will half". A harmless save is none for the chat (Q697);
    harmless=True: the catalog says it too."""
    whole = str(save or "").strip()
    text = whole if harmless else "; ".join(x for x in PARTS.split(whole) if "harmless" not in x.lower())
    if text != whole and not SAVE.search(text):
        return None
    found = [(SAVES[a.lower()], HOW.get(b.lower(), "")) for a, b in SAVE.findall(text)]
    if not found:
        first = re.split(r"[\s;,(]", text.lower(), maxsplit=1)[0]
        return None if first in NO_SAVE else ""
    out = []
    for key, how in found:
        words = tr("number." + key) + (" " + tr("save_how." + how) if how else "")
        if words not in out:
            out.append(words)
    return ", ".join(out)


def spell_line(tr, ch, spell, more=0):
    """"DC 16 (Will half), CL 6": the DC only of a spell with a save; more = what a tick of this cast adds to it."""
    from wp.model import class_view
    from wp.model import classes as klass
    words, dc = save_words(tr, spell.save), class_view.spell_dc(ch, spell.circle)
    out = [_dc(tr, dc + more, words)] if words is not None and dc is not None else []
    return ", ".join(out + ["CL %d" % klass.caster_level(ch)])


def dc_line(tr, dc, save):
    """The line of an ability: its DC alone, with the save when it says one of the three."""
    how = " " + tr("save_how.half") if save == "ref" else ""            # as throw_rows.save_words: half by the reflexes
    return _dc(tr, dc, tr("number." + save) + how if save in SAVES.values() else "")


def _dc(tr, dc, words):
    return tr("roll.line.dc", dc=dc) + (" (%s)" % words if words else "")


def cast(tr, ch, spell):
    """A spell without any throw: its name and the line of its DC and its caster level."""
    with rd.using(ch):
        return joined([head(tr, spell.name), mark(UNDER, plain(spell_line(tr, ch, spell)))])


# ------------------------------------------------------------------ the message
class _Block:
    def __init__(self, name, at):
        self.name, self.at, self.lines = name, at, []


def _blocks(text, who):
    """The lines by the name and the number of the strike they stand under, in the order the names were said."""
    out, name, at = [], who, 0
    for raw in text.split(NL):
        if not raw.strip():
            continue
        rank, fields = (raw[1:][:1], raw[1:][1:].split(CUT)) if raw.startswith(SIGN) else (SAID, [plain(raw)])
        if rank == HEAD:
            name, at = fields[0], 0
            m = COUNT.match(name)
            base, i, n = (m.group(1), int(m["i"]), int(m["n"])) if m else (name, 0, 0)
            if 0 < i <= n and n > 1:
                name, at = base, i
            name = "%s: %s" % (who, name[:1].lower() + name[1:]) if who else name
            if not any((b.name, b.at) == (name, at) for b in out):
                out.append(_Block(name, at))
            continue
        block = next((b for b in out if (b.name, b.at) == (name, at)), None)
        if block is None:
            block = _Block(name, at)
            out.append(block)
        block.lines.append((rank, fields))
    names = list(dict.fromkeys(b.name for b in out))
    return sorted(out, key=lambda b: (names.index(b.name), b.at))


def _line(rank, fields, at, hits, hurts, reading):
    n = " %d" % at if at else ""
    if rank == HURT:
        alone, one, several, _weapon_word, box = fields
        return (alone if not hits else one if hurts == 1 else several) + n + DASH + box
    if rank in (HIT, LUCKY):
        return fields[0] + n + DASH + fields[1]
    if rank == CRIT:
        return "" if reading else "*%s*" % fields[0]
    return fields[0]


def finish(tr, text, who="", reading=False):
    """The message; who = a creature that throws; reading = the program reads the result and throws the confirmation itself."""
    out, last, low = [], None, []
    for b in _blocks(text, plain(who)):
        ranks = [r for r, _f in b.lines]
        hits, hurts = HIT in ranks, ranks.count(HURT)
        if b.name != last:
            out += low
            low, last = [], b.name
            alone = hurts and not hits and any(r == HURT and "1" in f[:-1] for r, f in b.lines)
            if b.name:
                out.append("%s%s%s%s" % (rl.BOLD, b.name, ", " + tr("roll.word.damage") if alone else "", rl.BOLD))
            told = set()
        for rank, fields in sorted(b.lines, key=lambda x: x[0]):
            line = _line(rank, fields, b.at, hits, hurts, reading)
            if not line or rank in (UNDER, SAID, CRIT) and line in told:
                continue
            told.add(line)
            (low if rank in (SAID, CRIT) else out).append(line)
    out += low
    return ONE + NL + NL.join(out) if out else ""
