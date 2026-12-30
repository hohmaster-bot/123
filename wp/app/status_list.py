"""The statuses block without Qt (package 72 A, B; owner 2026-12-17; RULES/buffs.md "Filters and colours").

items(session) -> the boxes of the list in their order: the pain and the state below 0 HP (they stay shown among the
    statuses), the statuses of the sheet, the injuries, the items whose effects act; every Item has its source kind
    (wp/model/status_kinds.py), which is its colour and its filter.
basics(session) -> the basic conditions of the catalog that are not on the sheet yet (the tab "Bazovye" offers them).
filters(items) -> "all", the source kinds that have statuses right now, then the two tabs "own" and "basic".
split(items, flt) -> (shown, off): the running ones of the filter and the ones that always stay in sight, in the order of the
    sheet; then the other switched off (or hidden) ones.
standing(ch, st, kind): package 87B B-1.10 [OWNER: "they are always seen, like the favoured enemy of a ranger, switched
    off: I wanted it, I switched it on"]: a status that an ability of the class, the race or a talent switches on.
press(session, sid) -> (feat, active, hover) of the ability whose press starts the status (its price), or None.
tip(tr, session, item) -> the hover: the kind and the record the status came from, how it ends, the effects in words
    with their source, the escape DC, the aftermath, the note.
"""
from typing import Any, NamedTuple, Optional, Tuple

from wp.app import change_text
from wp.commands import action_cmds
from wp.app import effect_text as et
from wp.app import injury_words
from wp.app import status_end as se
from wp.app import status_window as sw
from wp.core import effects as ef
from wp.model import container_view as cv
from wp.model import formula_vars as fv
from wp.model import status_kinds as sk
from wp.rules_data import rules as rd

ALL, OWN, BASIC = "all", sk.OWN, sk.BASIC
STATUS, INJURY, ITEM = cv.STATUS, cv.INJURY, cv.ITEM
PAIN, STATE, ENTRY = "pain", "state", "entry"      # Item.what beside the kinds of the container entries
NL = "\n"
CAN_BE_FLANKED = "can_be_flanked"
CAN_BE_SURPRISED = "can_be_surprised"
SELF_EXPLAINED = {CAN_BE_FLANKED: "statuses.tip.cannot_be_flanked", CAN_BE_SURPRISED: "statuses.tip.cannot_be_surprised"}


class Item(NamedTuple):
    key: str                           # the status sid / the injury id / the item iid / "pain" / "state" / "catalog:<id>"
    name: str
    kind: str                          # the source kind: the colour and the filter
    what: str
    active: bool = True
    info: Tuple[str, tuple] = ("", ())     # the short end text beside the name: (i18n key, values); "" = nothing
    charges: Optional[Tuple[int, int]] = None
    favorite: bool = False
    hidden: bool = False
    data: Any = None                   # the container entry / the catalog entry
    standing: bool = False             # stays in sight when it is off (grey)
    addon: bool = False                # package 88: extra damage of an attack, not the status of the same name
    tone: str = sk.NEUTRAL             # package 100: good / bad / neutral


SWITCHED = (sk.CLASS, sk.RACE, sk.FEAT, sk.ABILITY, sk.TEMPLATE)
OF_SHEET = ("feat:", "class:", "race:", "template:")
YES, NO = "yes", "no"


def _does(ch, st):
    """Does switching it on do something: an effect, a charge, a hit point ...; a plain mark or an aftermath does not."""
    if any(x.aftermath == st.sid for x in ch.statuses):
        return False
    return bool(st.effects or st.one_shot or st.strike or st.charges or st.per_tick_hp or st.per_tick_dice or st.triggers
                or st.rerolls or st.pools or st.natural_attacks or st.per_tick_restore)


def standing(ch, st, kind):
    if st.standing:
        return st.standing == YES
    return kind in SWITCHED and str(st.source or "").startswith(OF_SHEET) and _does(ch, st)


def press(session, sid):
    from wp.model import actives
    ch = session.character
    for f in ch.feats:
        for a in getattr(f, "actives", ()):
            if a.add_status == sid and not a.at_cast:
                return f, a, actives.hover(ch, f, a)
    return None


def on_free(session, sid):
    """Extra damage: does it work with free attacks (package 88 A3)?"""
    return not next(s for s in session.character.statuses if s.sid == sid).strike.get("not_free")


def _item(e):
    info = se.entry_text(e) if e.kind == STATUS else ("", ())
    if info[0] == se.HAND_TEXT:          # until ended by hand: the hover says it, the box stays short
        info = ("", ())
    return Item(e.eid, e.name or e.eid, e.source_kind, e.kind, e.active, info, e.charges, e.favorite, e.hidden, e)


def holder(session, it):
    """Who holds this row, or "" when the player may take it off (package 101, B2): a worn thing, an injury, the race, the carrier it hangs on."""
    ch = session.character
    if it.what != STATUS:
        return it.name if it.what in (ITEM, INJURY) else ""
    if it.kind == sk.RACE:
        return ch.race_name
    st = next((x for x in ch.statuses if x.sid == it.key), None)
    link = session.view("links").get(st.held_by) if st is not None and st.held_by else None
    return str(link["name"]) if link is not None and link["present"] else ""


def may_take_off(session, it):
    return it.what == STATUS and it.active and not holder(session, it)


def items(session):
    ch = session.character
    if ch is None:
        return ()
    out = []
    pain = session.view("resources")["pain"]
    if pain:
        out.append(Item(PAIN, PAIN, sk.INJURY, PAIN, info=("statuses.pain", (pain,)), tone=sk.BAD))
    state = sw.state_row(ch)
    if state is not None:
        out.append(Item(STATE, state.name, sk.INJURY, STATE, data=state, tone=sk.BAD))
    have = {s.sid: s for s in ch.statuses}
    named = lambda x: x._replace(name=injury_words.said(session, x.name)) if x.what == INJURY else x       # noqa: E731
    rows = (named(_item(e)) for e in session.view("statuses")["container"].entries)
    return tuple(out) + tuple(i._replace(standing=i.what == STATUS and i.key in have and standing(ch, have[i.key], i.kind),
                                         tone=sk.tone_of(ch, have[i.key]) if i.what == STATUS and i.key in have else sk.BAD if i.what == INJURY else sk.NEUTRAL,
                                         addon=i.what == STATUS and i.key in have and bool(have[i.key].strike.get("addon")))
                              for i in rows)


def basics(session):
    ch = session.character
    if ch is None:
        return ()
    from wp.catalog import store as cs
    have = {s.source for s in ch.statuses}
    return tuple(Item("catalog:" + e["id"], e["name"], BASIC, ENTRY, False, data=e)
                 for e, _layer in cs.merged(session.catalog(sw.KIND))
                 if sk.entry_kind(e) == BASIC and "catalog:" + str(e["id"]) not in have)


def filters(rows):
    return (ALL,) + sk.present(r.kind for r in rows) + sk.TABS


def split(rows, flt):
    mine = [r for r in rows if flt == ALL or r.kind == flt]
    on = tuple(r for r in mine if (r.active or r.standing) and not r.hidden)
    return on, tuple(r for r in mine if r not in on)


def stack_mark(st):
    """" x2" beside the name; a status that counts events says it from the first one."""
    return ef.mark(st.stacks, ef.counts_events(st))


def stack_numbers(st=None):
    """The numbers of the stack row of a status's menu (package 81); one that counts events begins with 0 (queue task 40)."""
    return range(0 if st is not None and ef.counts_events(st) else 1, int(rd.const("effect.status_stacks_max")) + 1)


def can_shed(session, it):
    """Is "take one off (1 action)" offered for this box: in combat, a running status with the tag (package 81)."""
    ch = session.character
    if ch is None or not ch.in_combat or it.what != STATUS or not it.active:
        return False
    st = next((s for s in ch.statuses if s.sid == it.key), None)
    return st is not None and action_cmds.SHED_TAG in st.tags


def title(tr, it):
    if it.what == PAIN:
        return tr("number.pain")
    if it.what == STATE:
        return tr("defense_row.state." + it.name)
    if it.addon:
        return tr("strike.addon_of", name=it.name)
    return it.name + ef.mark_of(it.data) if it.what == STATUS else it.name


def info(tr, it):
    key, values = it.info
    parts = [tr(key, values=values)] if key else []
    if it.what == STATUS and it.active and getattr(it.data, "one_roll", False):
        parts = [tr("status.one_roll")]             # instead of "attacks: 1" and of rounds
    if it.charges:
        parts.append("%d/%d" % tuple(it.charges))
    return ", ".join(parts)


def picture(session, it):
    """The file of the own picture of a status / an item (image_for "status:<sid>", "item:<iid>"), or None."""
    if it.what not in (STATUS, ITEM):
        return None
    from wp.settings import images
    path, _why = images.image_of(session.app, it.what, it.key, session.user_dir)
    return None if path == images.PLACEHOLDER else path


def origin(ch, ref):
    """The record a source ref names ("feat:x" -> the feat's title); "" when the record has no name of its own."""
    from wp.model import source_names as sn
    head, sep, rid = str(ref or "").partition(":")
    if not sep:
        return ""
    if head == "spell":
        return next((s.name for s in ch.spells if s.spid == rid), "")
    if head == "class" and ch.class_info is not None:
        return ch.class_info.name or ""
    if head == "race":
        return getattr(ch, "race_name", "") or ""
    return sn.name_of(ch, rid if head in ("feat", "item", "quirk", "template") else ref)


def effect_lines(tr, ch, effects, source):
    """Every effect in words with its source; a conditional or situational one says when it counts."""
    out = []
    for e in effects:
        when = e.situational or (e.condition.partition(":")[2] if e.condition.startswith("manual:") else e.condition)
        if e.condition in SELF_EXPLAINED:            # package 81 A3: said in words, and only when it does not hold
            when = "" if fv.condition(ch, e.condition) else tr(SELF_EXPLAINED[e.condition])
        out.append("%s%s \u2014 %s" % (et.effect(tr, ch, e), " [%s]" % when if when else "", source))
    return out


def mode_lines(tr, session, st):
    """A mode paid in rounds (package 89B): when it is paid next, the options that make it."""
    from wp.app import options_view as ov
    out = []
    if st.active and st.pay_every and st.charge_per_round:
        out.append(tr("status.next_pay", n=st.pay_every - st.rounds_lasted % st.pay_every))
    for gid in ov.ids(session):
        if ov.GROUPS[gid].get("used") == st.sid:
            have = ov.counts(session.character, gid)
            rows = [r["name"] + (" x%d" % have[r["id"]] if have[r["id"]] > 1 else "") for s in ov.group(session, gid)["sections"]
                    for r in s["rows"] if have.get(r["id"])]
            out += [tr("status.taken_options", names=", ".join(rows))] if rows else []
    return out


def tip(tr, session, it):
    ch = session.character
    kind = tr("status_kind." + it.kind)
    if it.what == PAIN:
        return NL.join([tr("statuses.tip.source", src=tr("status_window.source.state")), tr("statuses.pain_tip")])
    if it.what == STATE:
        return NL.join([tr("statuses.tip.source", src=tr("status_window.source.state")),
                        tr(sw.state_tip(ch, it.name)), tr("defense_row.tip_negative")])
    if it.what == ENTRY:
        e = it.data
        return NL.join(x for x in (tr("statuses.tip.source", src=kind), tr("statuses.tip.press"),
                                   str(e.get("text") or e.get("description") or "")) if x)
    e = it.data
    from_ = origin(ch, e.source)
    lines = [tr("statuses.tip.source", src=kind + (": " + from_ if from_ else ""))]
    if it.what == STATUS:
        key, values = se.entry_text(e)
        lines.append(tr("statuses.tip.end", end=tr(key, values=values)))
        if e.per_tick_dice:
            lines.append(tr("statuses.dice", values=(e.per_tick_dice,)))         # package 44 P3
        lines.append(se.nominal_tip(tr, e))                                      # package 58
    if e.effects:
        lines += [tr("statuses.tip.effects")] + effect_lines(tr, ch, e.effects, it.name)
    rec = next((s for s in ch.statuses if s.sid == it.key), None) if it.what == STATUS else None
    lines += mode_lines(tr, session, rec) if rec is not None else []
    if rec is not None and rec.one_shot:             # package 73: what it changed when it started
        lines.append(tr("statuses.tip.one_shot", list=", ".join(change_text.lines(tr, ch, rec.one_shot))))
    if it.what == ITEM:
        thing = next((x for x in ch.items if x.iid == it.key), None)
        words = et.acting(tr, ch, thing) if thing is not None else []
        lines += [tr("statuses.tip.effects")] + ["%s \u2014 %s" % (w, it.name) for w in words] if words else []
    if e.escape_dc:
        lines.append(tr("status_window.tip.escape", dc=e.escape_dc))
    if e.aftermath:
        st = next((s for s in ch.statuses if s.sid == it.key), None)
        from wp.model import aftermath
        after = aftermath.text_of(ch, st) if st is not None else None
        if after:
            lines.append(tr("status_window.tip.aftermath_ask" if after[1] else "status_window.tip.aftermath",
                            name=after[0]))
    if e.note:
        lines.append(e.note)
    return NL.join(x for x in lines if x)
