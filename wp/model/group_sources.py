"""What a weapon group / combat style brings (package 79b; RULES/combat.md "What a combat STYLE can give").

The node on the sheet (WeaponEntry) carries the definitions copied from the catalog entry: maneuvers (each with the level
from which it works), stances, resources. sync(before, after) runs after every command (commands/base.dispatch), like
model/pool_sources.py, and keeps the sheet equal to them: a maneuver "<group>.<id>" and a stance feat "<group>.<id>" with
the source "group:<group>"; the node gone = they go. The resources are pools with the carrier "group" (pool_sources).
"""
from dataclasses import fields, replace

from wp.core import resource_types as rt
from wp.core import triggers as tg
from wp.core.effects import Effect
from wp.model import formulas as fx
from wp.model import ids
from wp.model.maneuver_records import After, GroupStance, LineSwitch, Maneuver, Special, StyleLine, Usage, of_rules

SOURCE = "group:"
UNARMED = "unarmed"                    # the maneuver tag of an unarmed attack (model/maneuver_view.py)
NUMBERS = ("to_hit", "damage", "cost_actions", "cost_balance", "cost_spirit", "cost_reactions")


def _effects(rows):
    out = []
    for d in rows or ():
        out.append(Effect(**{k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in dict(d).items()}))
    fx.validate_effects(out)                                  # a broken formula is refused (a ValueError)
    return tuple(out)


def _ids(rows, stem):
    """The rows with an id each (a row typed without one gets it from its name)."""
    used, out = set(), []
    for d in rows or ():
        key = str(d.get("id") or "") or ids.make_id(str(d.get("name", "")) or stem, used)
        used.add(key)
        out.append((key, d))
    return out


def _after(rows):
    """The buttons under the last attack (package 87D N9)."""
    names = {f.name for f in fields(After)}
    return tuple(After(aid=str(d.get("id", "")), **{k: v for k, v in dict(d).items() if k in names}) for d in rows or ())


def _switches(rows):
    return tuple(LineSwitch(str(d["id"]), str(d.get("name", "")), dict(d.get("strike") or {}), bool(d.get("on"))) for d in rows or ())


def _special(data):
    """The special part of a row of a group (package 83 C); unknown keys of a newer entry are left out."""
    if not data:
        return None
    names = {f.name for f in fields(Special)}
    out = {k: v for k, v in dict(data).items() if k in names}
    for k in ("only_kinds", "first_free_kinds", "pair_kinds", "count_damage"):
        if k in out:
            out[k] = tuple(out[k])
    if "after" in out:
        out["after"] = _after(out["after"])
    return Special(**out)


def _usage(d):
    """Package 85: a technique that waits some rounds after a press ("cooldown_rounds" of the row)."""
    rounds = int(d.get("cooldown_rounds", 0))
    return Usage(cooldown_rounds=rounds) if rounds > 0 else None


def _over(ch, gid, m):
    """Package 85: an improved technique replaced it ("until_level")."""
    from wp.model import mastery as mst
    if not m.until_level:
        return False
    kinds = m.special.only_kinds if m.special is not None else ()
    return mst.level_in_use(ch, gid, kinds) >= m.until_level


def _price(rows):
    """[{"resource": "spirit", "amount": 10}, ...] -> ((resource, amount), ...)."""
    return tuple((str(d["resource"]), int(d["amount"])) for d in rows or () if int(d.get("amount", 0)) > 0)


def _triggers(rows):
    return tuple(tg.Trigger(**{k: (dict(v) if k == "params" else v) for k, v in dict(t).items()}) for t in rows or ())


def arms_from(entry):
    """The weapons of a style (package 87B B-1.7): ((kind, needed level), ...)."""
    return tuple((str(d["kind"]), int(d.get("level", 0))) for d in entry.get("arms") or () if d.get("kind"))


def lines_from(entry):
    """The lines of the levels of a style (package 83 D1). ValueError / TypeError on broken data."""
    out = []
    for key, d in _ids(entry.get("lines"), "line"):
        out.append(StyleLine(lid=key, name=str(d.get("name", "")), level=int(d.get("level", 0)),
                             kinds=tuple(str(k) for k in d.get("kinds") or ()),
                             stance_only=bool(d.get("stance_only")), stance_free=bool(d.get("stance_free")),
                             effects=_effects(d.get("effects")), text=str(d.get("text", "")),
                             triggers=_triggers(d.get("triggers")), until_level=int(d.get("until_level", 0)), module=str(d.get("module", "")),
                             qualified=bool(d.get("qualified")), props=dict(d.get("props") or {}),
                             switches=_switches(d.get("switches")), after=_after(d.get("after"))))
    return tuple(out)


def from_entry(entry):
    """(maneuvers, stances, pools) of a catalog entry of a weapon group. ValueError / TypeError on broken data."""
    maneuvers = tuple(
        Maneuver(mid=key, name=str(d.get("name", "")) or key, description=str(d.get("description", "")),
                 effects=_effects(d.get("effects")), required_level=int(d.get("level", 0)),
                 required_tags=(UNARMED,) if d.get("unarmed") else (), counts_attack=d.get("counts_attack"),
                 actions=None if d.get("actions") is None else int(d["actions"]), special=_special(d.get("special")),
                 until_level=int(d.get("until_level", 0)), usage=_usage(d), moves=bool(d.get("moves", False)),
                 icon=str(d.get("icon", "")), module=str(d.get("module", "")),
                 **{n: int(d.get(n, 0)) for n in NUMBERS})
        for key, d in _ids(entry.get("granted_maneuvers"), "maneuver"))
    stances = tuple(
        GroupStance(fid=key, title=str(d.get("name", "")) or key, text=str(d.get("text", "")),
                    effects=_effects(d.get("effects")), price=_price(d.get("price")),
                    level=int(d.get("level", 0)), kinds=tuple(str(k) for k in d.get("kinds") or ()))
        for key, d in _ids(entry.get("stances"), "stance"))
    return maneuvers, stances, rt.grants_from_data(entry.get("pools"))


def _wanted(ch):
    from wp.model.character import Feat
    maneuvers, stances = {}, {}
    for e in ch.weapons:
        gid = e.gid
        if not e.works_in(ch):
            continue
        for m in e.maneuvers:
            if _over(ch, gid, m) or not of_rules(ch, m.module):
                continue
            key = "%s.%s" % (gid, m.mid)
            special = m.special
            if special is not None and special.stance:             # a stance of the same group, by its id in the sheet
                special = replace(special, stance="%s.%s" % (gid, special.stance))
            maneuvers[key] = replace(m, mid=key, source=SOURCE + gid, required_group=gid, special=special,
                                     required_tags=(gid,) + m.required_tags)     # its weapons (and unarmed if so)
        for s in e.stances:
            key = "%s.%s" % (gid, s.fid)
            stances[key] = Feat(fid=key, title=s.title, source=SOURCE + gid, cost=0, effects=s.effects, text=s.text,
                                is_stance=True, stance_price=s.price)
    return maneuvers, stances


def _keep(new, old, names):
    """The new definition with what the player or the play changed on the sheet."""
    return replace(new, **{n: getattr(old, n) for n in names})


def _merged(have, want, key, kept, source=SOURCE):
    out, seen = [], set()
    for x in have:
        k = getattr(x, key)
        if not x.source.startswith(source):
            out.append(x)
        elif k in want:
            seen.add(k)
            out.append(_keep(want[k], x, kept))
    out.extend(v for k, v in want.items() if k not in seen)
    return tuple(out)


def _switch_statuses(ch):
    """{sid: Status}: the switches of the damage the lines of the groups bring at the present levels (package 87D N6)."""
    from wp.core import effects as ef
    from wp.model import mastery as mst
    out = {}
    for e in ch.weapons:
        for line in e.lines:
            if not line.switches or not e.works_in(ch) or not of_rules(ch, line.module):
                continue
            if mst.level_in_use(ch, e.gid, line.kinds) < line.level:
                continue
            for s in line.switches:
                strike = dict({"groups": [e.gid]}, **s.strike)
                if line.kinds:
                    strike.setdefault("weapon_kinds", list(line.kinds))
                sid = "%s.%s.%s" % (e.gid, line.lid, s.key)
                out[sid] = ef.Status(s.name, sid=sid, source=SOURCE + e.gid, source_kind="ability", kind=ef.BUFF,
                                     strike=strike, note=line.text, standing="yes", active=s.on)
    return out


def _sync_switches(ch):
    want = _switch_statuses(ch)
    if not want and not any(str(s.source).startswith(SOURCE) for s in ch.statuses):
        return ch
    out, seen = [], set()
    for s in ch.statuses:
        if not str(s.source).startswith(SOURCE):
            out.append(s)
        elif s.sid in want:
            seen.add(s.sid)
            out.append(_keep(want[s.sid], s, ("active", "hidden", "favorite", "standing")))
    out += [s for sid, s in want.items() if sid not in seen]
    return ch if tuple(out) == ch.statuses else replace(ch, statuses=tuple(out))


def sync(before, after):
    after = _sync_switches(after)
    maneuvers, stances = _wanted(after)
    had = any(x.source.startswith(SOURCE) for x in after.maneuvers + after.feats)
    if not maneuvers and not stances and not had:
        return after
    new_m = _merged(after.maneuvers, maneuvers, "mid", ("favorite", "usage", "notes"))
    new_f = _merged(after.feats, stances, "fid", ("condition_tag",))
    if new_m != after.maneuvers:
        after = replace(after, maneuvers=new_m)
    if new_f != after.feats:
        stance = after.active_stance
        if stance and not any(f.fid == stance for f in new_f):
            stance = None
        after = replace(after, feats=new_f, active_stance=stance)
    return after
