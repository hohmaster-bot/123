"""What the window shows of the creatures (package 89A), Qt-free: the cards of the view "summons", their order in the strip,
the picture and the words of a line. No number is counted here."""
import re

from wp.app import creature_rolls as cr
from wp.app import number_cards as nc
from wp.app import small_card as sc
from wp.i18n import numbers as num
from wp.settings import images

CATALOG = "catalog:"
SAMPLES = ("\u041e\u0431\u0440\u0430\u0437\u0435\u0446: ", "Sample: ")      # how the samples of the catalogs begin

COMPANION, REFERENCE = "companion", "reference"
SEP = " \u00b7 "
PLACE = "creature:"                    # app setting window_places: "creature:<name>", "creature_lite:<name>"
PLACE_LITE = "creature_lite:"


def cards(session):
    """Every card, in the order they came; () without a character."""
    return tuple(session.view("summons")["creatures"]) if session.character is not None else ()


def card(session, cid):
    return next((b for b in cards(session) if b["head"]["id"] == cid), None)


def companions(session):
    """The strip on top: the companions that are on the field, never a short-lived thing."""
    return tuple(b for b in on_field(session) if b["head"]["tier"] == COMPANION)


def on_field(session):
    """Package 101, A8: every companion and every called creature that is on. The strip, "Creatures" and "Lite" show these."""
    return tuple(b for b in listed(session) if b["head"]["active"] and not (b["head"]["down"] and b["head"]["keeps"]))       # a destroyed machine is gone


def front_ac(tr, block):
    """"AC 16" of the front, short, for a small cell; "" = not known."""
    n = block["defence"]["ac_cells"]["2"]
    return "" if n is None else tr("creature.ac", n=n)


def listed(session):
    """The list of the tab: everything but the reference cards."""
    return tuple(b for b in cards(session) if b["head"]["card"] != REFERENCE)


def references(session, fid=None):
    """The reference cards; fid = only those of one ability. One that keeps itself and is off comes back by its button."""
    return tuple(b for b in cards(session) if b["head"]["card"] == REFERENCE and (b["head"]["active"] or not b["head"]["keeps"])
                 and (fid is None or b["head"]["link"].partition("/")[0] == fid))


def picture(session, block):
    """The file of the picture ("" = none, or it is gone)."""
    image = block["head"]["picture"]
    if not image:
        return ""
    path, _warn = images.resolve(session.app, image, session.user_dir)
    return path or ""


def letters(name):
    """The stand-in of a picture: the first letters of the first two words."""
    return "".join(w[0] for w in str(name).split()[:2]).upper() or "?"


def hp_words(tr, h):
    if not h["hp_max"]:                    # nobody said its number yet (a familiar)
        return "%s \u2014" % tr("resource.hp")
    more = " (+%d)" % h["temp_hp"] if h["temp_hp"] else ""
    return "%s %d / %d%s" % (tr("resource.hp"), h["hp"], h["hp_max"], more)


def ac_words(tr, block):
    """"AC 16" of the front, with what else is known: touch, flat-footed."""
    d = block["defence"]
    out = [tr("creature.ac", n=d["ac_cells"]["2"])] if d["ac_cells"]["2"] is not None else []
    if d["touch"] is not None:
        out.append(tr("creature.touch_ac", n=d["touch"]))
    if d["flat_footed"] is not None:
        out.append(tr("creature.flat", n=d["flat_footed"]))
    return out


def ac_tip(tr, block):
    """The card of the AC line: the rolls of the enemy against flat-footed and touch, under them what the card does not know."""
    from wp.app import ladder_text as lt
    d = block["defence"]
    out = [] if d["loses_dex"] else [tr("creature.keeps_dex")]
    if not d["flat_known"] and d["flat_footed"] is not None:
        out.append(tr("creature.flat_unknown"))
    parts = tuple((tr("ladder.name." + k), d[p]) for k, p in (("flat_footed", "flat_parts"), ("touch", "touch_parts")) if d[p])
    if not parts:
        return sc.Card(notes=tuple(out)) if out else None
    card = lt.modes(tr, parts)
    last = card.more[-1] if card.more else card
    last = last._replace(notes=last.notes + tuple(out))
    return card._replace(more=card.more[:-1] + (last,)) if card.more else last


def side_tip(tr, block, cell):
    """The card of one side: its number and the rolls of the enemy against it (None = the number is not known)."""
    from wp.app import ladder_text as lt
    parts = block["defence"]["ladders"].get(cell)
    return lt.side(tr, tr("ac_cell." + cell), parts) if parts else None


def life_words(tr, h):
    """The rounds left, or that it is off; a companion: on the field or let go (package 101, A8)."""
    mate = h["tier"] == COMPANION
    if not h["active"]:
        return tr("creature.let_go" if mate else "creature.off")
    return tr("creature.rounds", n=h["rounds_left"], most=h["rounds"]) if h["rounds"] else tr("creature.on_field") if mate else ""


def line(tr, block):
    """The line under the name: "HP 13 / 21 - AC 16 - actions: 3"."""
    h = block["head"]
    out = [hp_words(tr, h)] + ac_words(tr, block)[:1]
    if h["actions_max"] and h["acts"]:
        out.append(tr("creature.actions", n=h["actions"]))
    if h["count"] > 1:
        out.append(tr("creature.pieces", n=h["count"]))
    if life_words(tr, h):
        out.append(life_words(tr, h))
    return SEP.join(out)


def speed_words(tr, block):
    """"land 50 ft": the ways of moving by their names; an own word of the player stays."""
    out = []
    for key, n in block["attack"]["speeds"].items():
        out.append(tr("creature.speed", name=speed_name(tr, key), n=n))
    return ", ".join(out)


HELD = ("resist", "move")


def held_words(tr, block):
    """What the creature has from the mode of its owner and has no cell of its own (package 89B)."""
    out = []
    for target, n in block["defence"].get("held", ()):
        head, _x, tail = target.partition(":")
        name = tr("damage_type." + tail) if head == HELD[0] else speed_name(tr, tail) if tail else ""
        out.append(tr("creature.held." + head, name=name, n=n))
    return ", ".join(out)


def press_words(row):
    """"+5 1d8+2" of a button of the mode."""
    return " ".join(x for x in (row["name"], "" if row["bonus"] is None else num.signed(row["bonus"]), row["damage"]) if x)


def givable(session):
    """((iid, name), ...) of the owner's weapons and armor a creature can take."""
    return tuple((it.iid, it.name) for it in session.character.items if it.kind == "armor" or it.groups)


def call_of(session, fid, key):
    """(ability id, press id) of the press that calls this card and takes its price; None = the ability has none."""
    f = next((x for x in session.character.feats if x.fid == fid), None)
    a = next((a for a in f.actives if a.summons == key), None) if f is not None else None
    return None if a is None else (f, a)


def attack_buttons(tr, block):
    """[(index, name, "+5" or "", "1d8+2" or "", the hover)] of the attack lines."""
    out = []
    pen = block["head"]["penalty"]
    for i, a in enumerate(block["attack"]["attacks"]):
        tip = [x for x in (a["text"], tr("creature.actions_of", n=a["actions"]) if a["actions"] else "", a["note"]) if x]
        if pen and a["bonus"] is not None:
            tip.append(tr("creature.row", n=block["head"]["attacks_made"], penalty=pen))
        out.append((i, cr.attack_words(a), "" if a["bonus"] is None else num.signed(a["bonus"] + pen),
                    cr.damage_label(block, i), "\n".join(tip)))
    return out


def attack_cards(tr, session, block, index):
    """(the card of the hit or None, the card of the damage or None) of an attack line (package 93 3.5)."""
    a = block["attack"]["attacks"][index]
    row = cr.attack_row(tr, block, index)
    return (nc.hit(tr, row) if a["bonus"] is not None else None,
            nc.damage(tr, session, row, name=cr.attack_words(a)) if row["dice"] or row["damage"] else None)


def save_buttons(tr, block):
    return [(k, tr("number." + k), num.signed(n)) for k, n in block["defence"]["saves"].items() if n is not None]


def bonds(session):
    """({"fid", "name", "cid", "animal", "cr", "limit"}, ...): the abilities that bind an animal and who is bound (package 88 C2)."""
    from wp.model import creature_bond as cb
    ch, out = session.character, []
    for f in cb.carriers(ch) if ch else ():
        c = cb.bound(ch, f.fid)
        out.append({"fid": f.fid, "name": f.title, "cid": c.cid if c else "", "animal": c.name if c else "",
                    "cr": c.cr if c else "", "limit": cb.warned(ch, c) if c else None})
    return tuple(out)


def unbound(session):
    """((id, name), ...) of the creatures that may be bound: not of an ability, no reference card."""
    return tuple((c.cid, c.name) for c in session.character.creatures if not c.bond and not c.link and not c.card)


def animals(session):
    """The samples of the catalogs to bind."""
    return tuple(e for e, _origin in templates(session, called=False) if "fid" not in e)


def called(session, spell):
    """((entry, how many: "1", "1d3"), ...) of the creatures this spell calls (package 95: `called_by` of the templates)."""
    eid = spell.source[len(CATALOG):] if spell.source.startswith(CATALOG) else spell.spid
    from wp.catalog import store as cs
    return tuple((e, str(by.get("count") or "1")) for e, _layer in cs.merged(session.catalog("summon_templates"))
                 for by in e.get("called_by") or () if by.get("spell") == eid)


def templates(session, called=True):
    """((entry, where it comes from), ...) of "Call...": the cards of the abilities, then the templates of the catalogs; called = also the
    ones only a spell calls (never offered as a bound animal)."""
    ch = session.character
    out = [({"fid": f.fid, "key": c.cid, "name": c.name}, f.title) for f in ch.feats for c in f.creatures] if ch else []
    from wp.catalog import store as cs
    rows = [(e, e.get("origin", "")) for e, _layer in cs.merged(session.catalog("summon_templates")) if called or not e.get("called_by")]
    return tuple(out) + tuple(sorted(rows, key=lambda r: (bool(r[0].get("sample")), str(r[0].get("name", "")).lower())))


# ------------------------------------------------------------------ the form
SPEEDS = ("land", "fly", "swim", "climb", "burrow")
SAVES = ("fort", "ref", "will")
SCORES = ("str", "dex", "con", "int", "wis", "cha")
CELLS = ("1", "2", "3", "4", "", "6", "7", "8", "9")         # the grid of the AC: the middle is the creature
NEW = {"name": "", "tier": COMPANION, "hp_max": "10", "ac": "10", "rounds": 0}


def entry(session, cid):
    """The fields of a card as the form shows them: the texts with their formulas, over them what was changed by hand."""
    from wp.model import creature_live as cl
    from wp.model import summons as sm
    if not cid:
        return dict(NEW)
    ch = session.character
    return sm.entry_of(cl.live(ch, sm.find(ch, cid)))


def speed_name(tr, key):
    return tr("creature.speed." + key) if key in SPEEDS else key


def speed_key(tr, name):
    """The stored key of a way of moving typed in words; an unknown word stays the player's own."""
    low = str(name).strip().lower()
    return next((k for k in SPEEDS if low in (k, tr("creature.speed." + k).lower())), str(name).strip())


def damage_types():
    from wp.app import strikes
    return strikes.damage_types()


# ------------------------------------------------------------------ what a spell calls (package 95)
HOURS = re.compile(r"(\d+)\s*hours?\s*/\s*level", re.I)


def lasting(session, spell):
    """(the rounds of what a spell calls = the caster level, the hours when its card says hours a level, else 0)."""
    from wp.model import classes as klass
    level, m = klass.caster_level(session.character), HOURS.search(str(spell.duration or ""))
    return level, int(m.group(1)) * level if m else 0


def most_called(count):
    """The most a throw like "1d3" calls."""
    from wp.core import dice as dc
    return dc.parse(count).count * dc.parse(count).size if dc.valid(count) else 1


def template_words(e):
    """The hover of a template: its numbers, then its text."""
    return "\n".join(x for x in ("%s: %s" % (a.get("name", ""), a.get("text", "")) for a in e.get("attacks") or ()) if x) + "\n" + str(e.get("text") or "")
