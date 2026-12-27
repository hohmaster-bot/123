"""The wheel of the attacks (package 87B B-1.8; UI/DESIGN_SYSTEM.md 10.5), Qt-free. From the inside out: the MIDDLE = the last
attack again; the ring of CELLS = every attack of ONE thing one can strike with now (ordinary, double, aimed, aggressive, the
techniques); behind the cell under the mouse the ring of the BOOSTS, only what a boost changes. A cell and the middle have
three parts: BOTH (attack and damage at once), HIT (the attack), HURT (the damage).

arms(session) = what one can strike with, in the order of the hands; cells(session, tr, rid) = the attacks of one of them;
pages(cells) = 8 a page, the last cell turns it; repeat(...) = (cell, arm) of the middle. Disc(scale, count): the radii and the
places, px from the centre; at(...) = what is under the mouse."""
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
from wp.model import twf
from wp.rules_data import rules as rd

ORDINARY, AIMED, AGGRESSIVE, SPECIAL, DOUBLE = "ordinary", rw.AIMED, rw.AGGRESSIVE, rw.SPECIAL, std.DOUBLE
BOTH, HIT, HURT = "both", "hit", "hurt"
MIDDLE, CELL, RING, MORE = "middle", "cell", "ring", "more"
NL = "\n"

# px at 100 %: the whole wheel is 424 across
MID, INNER, BIG, HALVES, RING_IN, REACH = 58, 62, 128, 168, 172, 212
BAR = -12                              # the bar of the T in the middle, below its centre line is the big part
LEFT_OUT = 45.0                        # degrees of a boost that stands alone
SIDE, WIDE = 20.0, 34.0                # degrees of a part beside others; of one with a picture and a name
BEYOND = 24                            # beyond the wheel by this much a click cancels
MOST = 8                               # attacks on a page; more: the last cell turns the page
TOGETHER = "*"
MOST_BOOSTS = 3                        # boosts that have a place; more are ticks under the attack


class Arm(NamedTuple):
    """One thing one can strike with now."""
    rid: str
    name: str
    row: dict                          # its attack row, one weapon, whatever its toggle says
    mark: str = ""
    picture: str = ""


class Boost(NamedTuple):
    sid: str
    name: str
    text: str                          # "+1d8"
    hit: str = ""                      # "+9": it changes the attack too, then it has three parts
    tip: str = ""
    picture: str = ""
    why: str = ""                      # package 88: why it does nothing now (grey)
    on: bool = False                   # every throw has it already
    sids: Tuple[str, ...] = ()         # the switches this part takes ("all together": several)


class Cell(NamedTuple):
    key: Tuple                         # (ORDINARY,) / (DOUBLE,) / (AIMED,) / (AGGRESSIVE,) / (SPECIAL, id)
    name: str
    hit: str = ""                      # "+5", "+5 / -1"; "" = no roll to hit
    hurts: bool = True
    row: dict = {}
    boosts: Tuple[Boost, ...] = ()
    mark: str = ""                     # the picture of the technique; the weapon has its own
    price: str = ""
    why: str = ""                      # why it cannot be pressed
    text: str = ""
    way: str = ""                      # the way of use_attack
    short: str = ""                    # its name in the narrow place; "" = the name

    @property
    def out(self):
        """The key the list "taken out of the circle" and the settings use."""
        return ":".join(self.key)

    @property
    def halves(self):
        """The outer parts: both, or the one that is left."""
        return tuple(p for p, there in ((HIT, self.hit), (HURT, self.hurts)) if there)


# ------------------------------------------------------------------ what it holds
def arms(session, tr):
    """The hands (right, left), a shield, the natural attacks, the fist."""
    ch = session.character
    if ch is None:
        return ()
    alone = ch
    with rd.using(ch):
        for r in ch.attacks:
            alone = twf.toggled(alone, r.rid, False) if r.twf else alone
    rows = {r["weapon"]: r for r in reversed(ar.rows(session, alone)) if r["kind"] == "attack" and r["available"]}
    out = []
    for r in rw.armed(session):
        row = rows.get(r.item)
        if row is not None:
            state = qc.state(session, tr, session.setting("language"), {"kind": qc.ATTACK, "id": row["id"], "name": ""})
            out.append(Arm(row["id"], qm.attack_name(tr, row), row, ic.attack(session, row), state.picture))
    return tuple(out)


def _boosts(tr, session, last, kind, oid, rid, row):
    """The boosts of a cell: of the last attack when it is that one (its condition is of that moment), else as of now."""
    of_last = st.is_row(last, kind, oid, rid)
    found = st.boosts(tr, session, last) if of_last else st.boosts_now(tr, session, row, oid if kind == "maneuver" else "")
    out = []
    for x in found[:MOST_BOOSTS]:
        there = x["on"] or x["has"]
        n = 0 if there else x["hit"]
        picture = qc.own_picture_of(session, qc.STATUS, x["sid"]) or ""
        text = "+" + x["text"] if x["text"] != "0" else tr("strike.addon") if x["addon"] and not x["hit"] else ""
        out.append(Boost(x["sid"], x["name"], text, (num.signed(row["to_hit"] + n) or "+0") if x["hit"] else "", x["tip"], picture,
                         x["why"], there, () if there else (x["sid"],)))
    return tuple(out) + _all_together(tr, row, found[:MOST_BOOSTS])


def _all_together(tr, row, found):
    """Package 88: one more part that takes every add-on that works; of the ones where only the largest counts the largest."""
    got = [x for x in found if x["addon"] and not x["why"] and not x["on"] and not x["has"]]
    best = {}
    for x in got:
        key = x["one_of"] or x["sid"]
        if key not in best or x["hit"] > best[key]["hit"]:
            best[key] = x
    if len(best) < 2:
        return ()
    n = sum(x["hit"] for x in best.values())
    text = "".join("+" + x["text"] for x in best.values() if x["text"] != "0")
    return (Boost(TOGETHER, tr("strike.addon_all"), text, (num.signed(row["to_hit"] + n) or "+0") if n else "",
                  NL.join(x["name"] for x in best.values()), "", "", False, tuple(x["sid"] for x in best.values())),)


def _pair_misses(ch, m, arm):
    """A paired technique of this weapon's group that has no second weapon now: it stands there grey."""
    return m["pair"] and not m["records"] and (m["of_group"] == arm.row["group"] or not m["of_group"])


def cells(session, tr, arm):
    """The attacks that can be made with this thing."""
    ch = session.character
    if ch is None or arm is None:
        return ()
    rid, r, last = arm.rid, arm.row, st.last(tr, session)
    gone = {key for key, _name in rw.taken_out(session)}
    with rd.using(ch):
        n, actions = std.aimed(ch), press.attack(ch)
        record = next((x for x in std.armed(ch) if x.rid == rid), None)
        double = record is not None and twf.offered(ch, record)
        toggled = record is not None and record.twf
    price = tr("radial.price.actions", n=actions)
    mine = _boosts(tr, session, last, "attack", rid, rid, r)
    out = [Cell((ORDINARY,), tr("attack.ordinary"), num.signed(r["to_hit"]) if r["to_hit"] else "+0", True, r, mine, "",
                price, "", "", std.ONE if toggled else "")]
    techniques = _techniques(session, tr, arm, last, gone)
    if double and not any(c.row.get("pair_of") and not c.why for c in techniques):
        rows = st.rows_of(tr, session, rid, way=DOUBLE)
        if len(rows) > 1:
            out.append(Cell((DOUBLE,), tr("way.double"), " / ".join(num.signed(x["to_hit"]) if x["to_hit"] else "+0" for x in rows),
                            True, rows[0], (), ic.SLOT_MARK + DOUBLE, price, "", _double_text(tr, rows), DOUBLE,
                            tr("strike.wheel.double")))
    out.append(Cell((AIMED,), tr("way.aimed"), num.signed(r["to_hit"] - n) if r["to_hit"] - n else "+0", True, r, mine,
                    ic.SLOT_MARK + AIMED, price, "", tr("radial.aimed_text", n=n, hit=num.signed(r["to_hit"] - n)), AIMED,
                    tr("strike.wheel.aimed")))
    out.append(Cell((AGGRESSIVE,), tr("way.aggressive"), num.signed(r["to_hit"]) if r["to_hit"] else "+0", True, r, mine,
                    ic.SLOT_MARK + AGGRESSIVE, price, "", tr("radial.aggressive_text", text=tr("way.aggressive.text")), AGGRESSIVE,
                    tr("strike.wheel.aggressive")))
    return tuple(c for c in out if c.key == (ORDINARY,) or c.out not in gone) + techniques


def _double_text(tr, rows):
    return ", ".join("%s: %s" % (x["name"], qm.damage_short(x)) for x in rows)


def _techniques(session, tr, arm, last, gone):
    ch, out = session.character, []
    for m in rw.marked_first(session, [r for r in ar.rows(session) if r["kind"] == "maneuver" and r["weapon"]]):
        if "%s:%s" % (SPECIAL, m["id"]) in gone:
            continue
        lines = NL.join(x for x in (sr.save_text(tr, m), m["text"], m["text_hit"]) if x)      # package 93: the numbers stand in the card
        mark, price = ic.technique(session, m) or arm.mark, rw.short_price(tr, m)
        if arm.rid not in m["records"]:
            if _pair_misses(ch, m, arm):
                out.append(Cell((SPECIAL, m["id"]), m["name"], "", False, arm.row, (), mark, price,
                                sr.reason_text(tr, m).replace(NL, "; "), lines))
            continue
        if sr.need_of(m, arm.rid):             # below its level: the list has it
            if not m["pair"]:
                continue
        i = m["records"].index(arm.rid)
        row, second = dict(m["rows"][i], pair_of=m["pair"]), m["seconds"][i]
        hits = [rw.hit_words(m, i)] + ([num.signed(second["to_hit"]) or "+0"] if second else [])
        hurts = m["damage_mode"] != "none"
        out.append(Cell((SPECIAL, m["id"]), m["name"], " / ".join(x for x in hits if x), hurts, row,
                        _boosts(tr, session, last, "maneuver", m["id"], arm.rid, row) if hurts else (), mark, price,
                        sr.why_with(tr, m, arm.rid).replace(NL, "; "), lines))
    return tuple([c for c in out if not c.why] + [c for c in out if c.why])


def pages(found):
    """The cells by pages; more than a page: the last cell of each says how many are left and turns to the next one, the last
    page leads back to the first."""
    if len(found) <= MOST:
        return (tuple(found),)
    step = MOST - 1
    parts = [tuple(found[i:i + step]) for i in range(0, len(found), step)]
    out = []
    for n, part in enumerate(parts):
        left = len(found) - (n + 1) * step
        out.append(part + (Cell((MORE, str(max(0, left))), "", "", False),))
    return tuple(out)


def _last_press(session):
    """(cell key, record id or "") of the newest attack that is not cancelled, in this fight or copied out of combat."""
    ch = session.character
    if ch.in_combat:
        line = next((x for x in reversed(session.fight_lines()) if x.command in st.WEAPONS and not x.cancelled), None)
        got = None if line is None else (line.command, line.params)
    else:
        got = session.plain_attack[:2] if session.plain_attack else None
    if got is None:
        return None
    command, params = got[0], dict(got[1] or {})
    if command == st.MANEUVER:
        return (SPECIAL, params.get("mid", "")), params.get("record", "")
    way = params.get("way") or ORDINARY
    return (ORDINARY if way == std.ONE else way,), params.get("rid", "")


def repeat(session, tr, found):
    """(cell, arm) of the middle: the last attack while it is possible, else the ordinary one with the first thing; None =
    there is nothing to attack with. found = arms()."""
    if not found:
        return None
    kept = _last_press(session)
    arm = next((a for a in found if kept is not None and a.rid == kept[1]), None)
    if arm is not None:
        cell = next((c for c in cells(session, tr, arm) if c.key == kept[0] and not c.why), None)
        if cell is not None:
            return cell, arm
    return cells(session, tr, found[0])[0], found[0]


# ------------------------------------------------------------------ the geometry
class Disc(NamedTuple):
    scale: float
    count: int                         # the cells of this page

    @property
    def step(self):
        return geo.FULL / max(1, self.count)

    @property
    def mid(self):
        return MID * self.scale

    @property
    def inner(self):
        return INNER * self.scale

    @property
    def big(self):
        return BIG * self.scale

    @property
    def halves(self):
        return HALVES * self.scale

    @property
    def ring(self):
        return RING_IN * self.scale

    @property
    def reach(self):
        return REACH * self.scale


def polar(far, degrees):
    a = math.radians(degrees)
    return far * math.sin(a), -far * math.cos(a)


def span(disc, i):
    """(from, to) in degrees of the cell i."""
    return i * disc.step - disc.step / 2, i * disc.step + disc.step / 2


def half_spans(disc, i, cell):
    """{part: (from, to)} of the outer parts of a cell."""
    a, b = span(disc, i)
    parts = cell.halves
    wide = (b - a) / max(1, len(parts))
    return {p: (a + k * wide, a + (k + 1) * wide) for k, p in enumerate(parts)}


def ring_parts(cell):
    """((boost number, part), ...) of the ring behind a cell: the damage alone; attack, both, damage when the attack
    changes too."""
    return tuple((k, p) for k, b in enumerate(cell.boosts) for p in ((HIT, BOTH) + ((HURT,) if b.text else ()) if b.hit else (HURT,)))


def ring_spans(disc, i, cell):
    """The places of ring_parts, centred on the cell; the part with the picture and the name is wider."""
    parts = ring_parts(cell)
    widths = [LEFT_OUT if len(parts) == 1 else WIDE if p == BOTH or not cell.boosts[k].hit else SIDE for k, p in parts]
    less = min(1.0, geo.FULL / sum(widths)) if widths else 1.0
    at_, out = i * disc.step - sum(widths) * less / 2, []
    for w in widths:
        out.append((at_, at_ + w * less))
        at_ += w * less
    return tuple(out)


class Spot(NamedTuple):
    zone: str = ""                     # MIDDLE / CELL / RING
    cell: int = -1
    part: str = ""
    boost: int = -1


def middle_part(dx, dy, disc, cell):
    """The T of the middle: below the big part, above the attack and the damage (or the one that is left)."""
    parts = cell.halves
    if dy >= BAR * disc.scale or not parts:
        return BOTH
    return parts[0] if dx < 0 or len(parts) == 1 else parts[1]


def at(dx, dy, disc, found, held, again):
    """The Spot under the mouse; held = the cell lit before (its ring stays while the mouse is on it), again = the cell of
    the middle or None."""
    far = math.hypot(dx, dy)
    if far < disc.mid:
        return Spot(MIDDLE, part=middle_part(dx, dy, disc, again) if again is not None else "")
    if not found or far > disc.reach:
        return Spot()
    a, i = geo.angle(dx, dy), geo.sector(dx, dy, disc.count)
    if far <= disc.big:
        return Spot(CELL, i, BOTH)
    if far <= disc.ring:
        spans = half_spans(disc, i, found[i])
        k = geo.cell_at(tuple(spans.values()), a)
        return Spot(CELL, i, tuple(spans)[k] if k is not None else BOTH)
    for n in dict.fromkeys(x for x in (held, i) if x is not None and 0 <= x < len(found)):
        k = geo.cell_at(ring_spans(disc, n, found[n]), a)
        if k is not None:
            boost, part = ring_parts(found[n])[k]
            return Spot(RING, n, part, boost)
    return Spot("", i)


def outside(dx, dy, disc):
    return math.hypot(dx, dy) > disc.reach + BEYOND * disc.scale
