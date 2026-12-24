"""The wheel of the attacks (package 87A M6b; UI/DESIGN_SYSTEM.md 10.5), Qt-free. From the inside out: the middle (the repeat
of the last attack), the KINDS of attack (ordinary, aimed, aggressive, the techniques: the marked ones first), behind the
lit kind the armed WEAPONS it can be made with; a weapon has two small circles, HIT (the attack and the lucky one) and HURT
(the damage), and behind them a small circle for every add-on of its damage (BOOST + the status id).

kinds(session, tr) -> (Kind, ...); repeat(session, tr, kinds) -> (Kind, Weapon) of the middle; shown(kinds, scroll) = the
pages of 12. Disc(scale): the radii and the places, px from the centre; at(...) = what is under the mouse."""
import math
from typing import NamedTuple, Tuple

from wp.app import attack_rows as ar
from wp.app import icons as ic
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial as geo
from wp.app import radial_ways as rw
from wp.app import special_rows as sr
from wp.app import strikes as st
from wp.i18n import numbers as num
from wp.model import press
from wp.model import standard as std
from wp.rules_data import rules as rd

ORDINARY, AIMED, AGGRESSIVE, SPECIAL = "ordinary", rw.AIMED, rw.AGGRESSIVE, rw.SPECIAL
HIT, HURT, BOOST = "hit", "hurt", "boost:"
MIDDLE, KIND, WEAPON = "middle", "kind", "weapon"
NL = "\n"

# px at 100 %: the whole wheel is 430 across
MID, KINDS, CELLS, REACH = 49, 101, 183, 215          # the outer radius of the middle, the kinds, the weapons, the add-ons
CIRCLE = 32                            # the width of a small circle
GAP = 2                                # between two circles
BOX_W, BOX_H = 66, 45                  # the content of a weapon: picture and name, under them the two circles
NAME_H = 13                            # its first line
SPAN = 36.0                            # degrees of a weapon
BEYOND = 24                            # beyond the wheel by this much a click cancels
MOST_BOOSTS = 3                        # add-ons that have a circle; more are ticks under the attack


class Weapon(NamedTuple):
    rid: str
    name: str
    hit: str                           # "+5"
    row: dict                          # its attack row (attack_rows.py)
    hurts: bool                        # is there a damage to throw?
    boosts: Tuple = ()                 # ((status id, "+1d8", hover), ...)
    why: str = ""                      # why it cannot be pressed
    mark: str = ""
    picture: str = ""
    text: str = ""                     # for the plate beside the wheel


class Kind(NamedTuple):
    key: Tuple                         # (ORDINARY,) / (AIMED,) / (AGGRESSIVE,) / (SPECIAL, id)
    name: str
    weapons: Tuple[Weapon, ...]
    price: str = ""
    why: str = ""                      # no weapon it can be made with
    text: str = ""

    @property
    def dim(self):
        return not any(not w.why for w in self.weapons)

    @property
    def way(self):
        """The same key the list "taken out of the circle" and the settings use."""
        return ":".join(self.key)

    def first(self):
        """The weapon of a press on the kind itself: the first one that can."""
        return next((i for i, w in enumerate(self.weapons) if not w.why), None)


# ------------------------------------------------------------------ what it holds
def kinds(session, tr):
    ch = session.character
    if ch is None:
        return ()
    rows = ar.rows(session)
    armed = [r.item for r in rw.armed(session)]
    attacks = sorted((r for r in rows if r["kind"] == "attack" and r["weapon"] in armed), key=lambda r: armed.index(r["weapon"]))
    gone = {key for key, _name in rw.taken_out(session)}
    last, lang = st.last(tr, session), session.setting("language")
    looks = {}
    for r in attacks:
        state = qc.state(session, tr, lang, {"kind": qc.ATTACK, "id": r["id"], "name": ""})
        looks[r["id"]] = (qm.attack_name(tr, r), ic.attack(session, r), state.picture)

    def weapon(rid, row, to_hit, hurts, kind, oid, why="", text=""):
        name, mark, picture = looks[rid]
        got = st.boosts(tr, session, last) if st.is_row(last, kind, oid, rid) else st.boosts_now(tr, session, row, oid if kind == "maneuver" else "")
        return Weapon(rid, name, num.signed(to_hit) if to_hit else "+0", row, hurts, got[:MOST_BOOSTS] if hurts else (), why, mark,
                      picture, text)
    with rd.using(ch):
        n, actions = std.aimed(ch), press.attack(ch)
    price = tr("radial.price.actions", n=actions)
    out = []
    for key, label, less, text in ((ORDINARY, "attack.ordinary", 0, ""), (AIMED, "way.aimed", n, "radial.aimed_text"),
                                   (AGGRESSIVE, "way.aggressive", 0, "radial.aggressive_text")):
        if key in gone:
            continue
        ws = []
        for r in attacks:
            words = tr(text, n=n, hit=num.signed(r["to_hit"] - n)) if key == AIMED else tr(
                text, text=tr("way.aggressive.text")) if text else ""
            ws.append(weapon(r["id"], r, r["to_hit"] - less, True, "attack", r["id"], text=words))
        out.append(Kind((key,), tr(label), tuple(ws), price, "" if ws else tr("strike.wheel.no_weapon")))
    have = {r["id"] for r in attacks}
    specials = []
    for m in rw.marked_first(session, [r for r in rows if r["kind"] == "maneuver" and r["roll"] == ""]):
        if "%s:%s" % (SPECIAL, m["id"]) in gone:
            continue
        ws = []
        for r in attacks:                      # in the order of the hands
            rid = r["id"]
            if rid not in have or rid not in m["records"] or sr.need_of(m, rid):
                continue
            entry = m["rows"][m["records"].index(rid)]
            ws.append(weapon(rid, entry, entry["to_hit"], m["damage_mode"] != "none", "maneuver", m["id"],
                             sr.why_with(tr, m, rid).replace(NL, "; ")))
        why = "" if ws else sr.reason_text(tr, m).replace(NL, "; ") or tr("strike.wheel.no_weapon")
        specials.append(Kind((SPECIAL, m["id"]), m["name"], tuple(ws), rw.short_price(tr, m), why,
                             NL.join(qm.maneuver_lines(tr, m))))
    marked = [k for k in specials if qm.is_favorite(session, k.key[1])]
    others = [k for k in specials if k not in marked]
    return tuple(out + marked + [k for k in others if k.weapons] + [k for k in others if not k.weapons])


def shown(found, scroll):
    """The pages of the kinds; they turn only when the player switched that on (package 84), else one page."""
    pages = geo.pages(found, geo.MOST)
    return pages if scroll else pages[:1]


def _last_press(session):
    """(kind key, record id or "") of the newest attack that is not cancelled, in this fight or copied out of combat."""
    ch = session.character
    if ch.in_combat:
        line = next((x for x in reversed(session.fight_lines()) if x.command in st.PRESSES and not x.cancelled), None)
        got = None if line is None else (line.command, line.params)
    else:
        got = session.plain_attack[:2] if session.plain_attack else None
    if got is None:
        return None
    command, params = got[0], dict(got[1] or {})
    if command == st.MANEUVER:
        return (SPECIAL, params.get("mid", "")), params.get("record", "")
    return (params.get("way") or ORDINARY,), params.get("rid", "")


def repeat(session, tr, found):
    """(kind, weapon) of the middle: the last attack while it is possible, else the first attack with the first weapon;
    None = there is nothing to attack with."""
    kept = _last_press(session) if session.character is not None else None
    if kept is not None:
        for k in found:
            w = next((w for w in k.weapons if w.rid == kept[1] and not w.why), None)
            if k.key == kept[0] and w is not None:
                return k, w
    return next(((k, k.weapons[k.first()]) for k in found if k.first() is not None), None)


# ------------------------------------------------------------------ the geometry
class Disc(NamedTuple):
    scale: float
    count: int                         # the kinds of this page

    @property
    def step(self):
        return geo.FULL / max(1, self.count)

    @property
    def mid(self):
        return MID * self.scale

    @property
    def kinds(self):
        return KINDS * self.scale

    @property
    def cells(self):
        return CELLS * self.scale

    @property
    def reach(self):
        return REACH * self.scale

    @property
    def circle(self):
        """The radius of a small circle."""
        return CIRCLE * self.scale / 2


def polar(far, degrees):
    a = math.radians(degrees)
    return far * math.sin(a), -far * math.cos(a)


def row(disc, i, n):
    """((from, to), ...) in degrees of the n weapons behind the kind i, centred on it; never more than fit a circle."""
    n = min(n, int(geo.FULL // SPAN))
    start = i * disc.step - n * SPAN / 2
    return tuple((start + k * SPAN, start + (k + 1) * SPAN) for k in range(n))


def box(disc, span):
    """(x, y, width, height) of the content of a weapon."""
    x, y = polar((KINDS + CELLS) / 2 * disc.scale, sum(span) / 2)
    w, h = BOX_W * disc.scale, BOX_H * disc.scale
    return x - w / 2, y - h / 2, w, h


def circles(disc, span, weapon):
    """{part: (x, y)} of the small circles of a weapon."""
    x, y, w, h = box(disc, span)
    r, down = disc.circle, y + h - disc.circle
    out = {HIT: (x + r, down), HURT: (x + w - r, down)}
    if not weapon.hurts:
        return {HIT: (x + w / 2, down)}
    far = disc.cells + (disc.reach - disc.cells) / 2
    step = math.degrees(2 * math.asin((r + GAP * disc.scale) / far))
    for k, b in enumerate(weapon.boosts):
        out[BOOST + b[0]] = polar(far, sum(span) / 2 + (k - (len(weapon.boosts) - 1) / 2) * step)
    return out


def middle(disc, weapon):
    """{part: (x, y)} of the circles of the repeat; one add-on at most."""
    side = disc.circle + GAP * disc.scale / 2
    if weapon is None:
        return {}
    if not weapon.hurts:
        return {HIT: (0.0, 0.0)}
    out = {HIT: (-side, 0.0), HURT: (side, 0.0)}
    if weapon.boosts:
        out[BOOST + weapon.boosts[0][0]] = (0.0, disc.mid - disc.circle)
    return out


def part_at(places, dx, dy, disc):
    near = min(places.items(), key=lambda kv: math.hypot(dx - kv[1][0], dy - kv[1][1]), default=None)
    return near[0] if near and math.hypot(dx - near[1][0], dy - near[1][1]) <= disc.circle else ""


def outside(dx, dy, disc):
    return math.hypot(dx, dy) > disc.reach + BEYOND * disc.scale


class Spot(NamedTuple):
    zone: str = ""                     # MIDDLE / KIND / WEAPON
    kind: int = -1
    weapon: int = -1
    part: str = ""                     # "" = beside the circles


def at(dx, dy, disc, found, held, again):
    """The Spot under the mouse; held = the kind lit before (its weapons stay while the mouse is behind the kinds), again =
    the weapon of the middle."""
    far = math.hypot(dx, dy)
    if far < disc.mid:
        return Spot(MIDDLE, part=part_at(middle(disc, again), dx, dy, disc))
    if not found:
        return Spot()
    a = geo.angle(dx, dy)
    if far <= disc.kinds or held is None or held >= len(found):
        i = geo.sector(dx, dy, disc.count)
        if far <= disc.kinds:
            return Spot(KIND, i)
    else:
        i = held
    spans = row(disc, i, len(found[i].weapons))
    k = geo.cell_at(spans, a)
    if k is None:
        return Spot("", i)
    return Spot(WEAPON, i, k, part_at(circles(disc, spans[k], found[i].weapons[k]), dx, dy, disc))
