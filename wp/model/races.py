"""A race in the character (package 36 P3; owner decisions 1, 9, 15, 16; package 40; RULES/races.md).

Package 40 (decisions 1-4): the race is a free name (Character.race_name); every race ability is taken on its own
(take_ability: the feat and everything the ability carries) from the catalog or a ready pack. The text below is the
package 36 history; the race snapshot (race_id, race_info) is only read for characters saved before package 40.

A race entry of the catalog (kind races) holds only what affects the character: effects (stats, HP, ...), speed,
abilities (id, name, text, price in training, needs, effects, triggers, charges, tags, held_by), statuses, pools,
quirks, languages, type tags. copies(entry, ch) builds the records the character gets, each with the source
"race:<id>": the race's own effects are one feat "race_<id>" (stat changes and HP are EFFECTS, never edits of base
values); every ability WITHOUT a price is a feat at once; a priced ability is bought later (buy_race_ability). The
entry is kept as a snapshot (Character.race_info, JSON text): a catalog change never changes the taken copy.
"""
import json
from dataclasses import replace

from wp.catalog import convert
from wp.core import natural as na
from wp.core import rerolls as rr
from wp.core import resource_types as rt
from wp.core.damage import Pool
from wp.core.effects import OneShot, Status
from wp.core.triggers import Trigger
from wp.model import race_languages as rl
from wp.model.character import Feat, ResourcePool, Usage
from wp.model.class_types import ClassNumber, magic_from
from wp.model.maneuver_records import Maneuver
from wp.model.notebook import Quirk

SOURCE = "race:"


def source_of(rid):
    return SOURCE + rid


def snapshot(ch):
    """The taken race entry (a dict) or {}."""
    return json.loads(ch.race_info) if ch.race_info else {}


def _triggers(d):
    return tuple(Trigger(**{k: (dict(v) if k == "params" else v) for k, v in dict(t).items()})
                 for t in d.get("triggers", ()))


def _effects(d):
    return tuple(convert.effect(e) for e in d.get("effects", ()))


STATUS_FIELDS = ("per_tick_hp", "charge_source", "charge_per_round", "pay_every", "standing", "full_ticks", "source_ref", "temp_hp_stacks",
                 "refresh_on_reuse", "per_tick_dice", "kind", "escape_dc", "aftermath", "aftermath_ask",   # pkg 56
                 "aftermath_rule", "aftermath_n",   # package 57
                 "keep_on_long_rest", "strike", "this_round", "concentration")               # package 63 (Q444 changed), 87C


def _usage(a):
    """The charges of an ability and their recharge rule (package 37 P2.1): {"charges": N, "recharge": rule}."""
    u = a.get("usage")
    if not u:
        return None
    n = int(u.get("charges", 0))
    return Usage(charges_max=n, charges_current=n, recharge=u.get("recharge", "manual"))


def _numbers(a):
    """The formula numbers of a class ability (package 45): ClassNumber records."""
    return tuple(ClassNumber(n["id"], n.get("name", n["id"]), str(n.get("formula", "0")), n.get("note", ""))
                 for n in a.get("numbers", ()))


PRESS_TEXT = ("choose", "status_amount", "needs_status", "free_while", "ends_status", "ask_pool", "needs_cond",
              "status_pay_every", "status_rounds", "spend_too", "rest", "injury", "unless_status", "ask_max", "actions_by", "to_cards", "lets_out", "back_actions", "per_round", "once_pool", "rolls")


def _press(x):
    """Package 87A2: what one press does beyond the old active (class_types.ClassActive)."""
    out = {k: str(x[k]) for k in PRESS_TEXT if k in x}
    out.update({"counts_attack": bool(x["counts_attack"])} if x.get("counts_attack") is not None else {})
    return dict(out, actions=int(x.get("actions", 0)), reactions=int(x.get("reactions", 0)), toggle=bool(x.get("toggle", False)), tells=bool(x.get("tells", False)), throw=dict(x.get("throw", {})), mend=dict(x.get("mend", {})),
                gives={str(k): str(v) for k, v in dict(x.get("gives", {})).items()}, shortens=int(x.get("shortens", 0)),
                at_cast=dict(x.get("at_cast", {})), options=tuple((str(k), str(v)) for k, v in x.get("options", ())))


def _actives(a):
    """The panel buttons of a class ability (package 49, D-C3): ClassActive records."""
    from wp.model.class_types import ClassActive
    return tuple(ClassActive(x["id"], x.get("name", x["id"]), x.get("text", ""), str(x.get("spend", "")),
                             str(x.get("drop_status", "")), int(x.get("set_overload", -1)),
                             str(x.get("add_status", "")), tuple(x.get("hover", ())),
                             str(x.get("min_overload", "")), str(x.get("ask", "")), str(x.get("ask_adds", "")),
                             ask_formula=str(x.get("ask_formula", "")), moves=bool(x.get("moves", False)),
                             summons=str(x.get("summons", "")), **_press(x))
                 for x in a.get("actives", ()))


def _creatures(a):
    """The cards an ability calls (package 89A): the fields of a template, "id" = the key of the card."""
    if not a.get("creatures"):
        return ()
    from wp.model import summons
    return tuple(summons.from_entry(dict({"origin_kind": "class", "origin": a.get("name", "")}, **c), str(c["id"]))
                 for c in a["creatures"])


def ability_feat(rid, a, source=None):
    """The feat of a race ability; package 45: a class ability too (source class:<id>, with its choice group, pick
    hint, minimum level, class level and formula numbers)."""
    from wp.model.group_sources import _after
    return Feat(fid=a["id"], title=a.get("name", a["id"]), source=source or source_of(rid),
                cost=int(a.get("price", 0)), effects=_effects(a), triggers=_triggers(a), text=a.get("text", ""),
                needs=a.get("needs", ""), held_by=a.get("held_by", ""), usage=_usage(a),
                rerolls=rr.from_data(a.get("rerolls")), type_tags=tuple(a.get("type_tags", ())),
                group=str(a.get("group", "")), pick=str(a.get("pick", "")), min_level=int(a.get("min_level", 0)),
                class_level=int(a.get("level", 0)), numbers=_numbers(a), excludes=tuple(a.get("excludes", ())),
                option=str(a.get("option", "")), points=int(a.get("points", 1)), limit=str(a.get("limit", "")),
                choice_kind=str(a.get("choice", "")), choice_own=bool(a.get("choice_own", False)), names_choice=str(a.get("names_choice", "")),
                choice_tier=str(a.get("choice_tier", "")), actives=_actives(a),
                natural_attacks=na.from_data(a.get("natural_attacks")),
                after=_after(a.get("after")), magic=magic_from(a), at_start=bool(a.get("at_start", False)), creatures=_creatures(a), on_still=tuple(sorted((str(k), str(v)) for k, v in a.get("on_still", {}).items())),
                bond=tuple(sorted((str(k), str(v)) for k, v in a.get("bond", {}).items())),
                grants=tuple(sorted((str(k), str(v)) for k, v in a.get("grants", {}).items())),
                each_cycle=tuple(str(x) for x in a.get("each_cycle", ())), rest_note=str(a.get("rest_note", "")), does=str(a.get("does", "")), choice_options=tuple(str(x) for x in a.get("choice_options", ())))


def _maneuver(rid, d, source=None):
    """A maneuver an ability brings (package 87A2)."""
    from wp.model.group_sources import _special
    n, wait = int(d.get("charges") or 0), int(d.get("cooldown") or d.get("cooldown_rounds") or 0)       # queue task 60: cooldown 1 = once a round
    more = {k: int(d[k]) for k in ("damage", "cost_actions", "cost_balance", "cost_spirit", "required_level") if k in d}       # package 99
    more.update({k: str(d[k]) for k in ("required_group", "tag_mode") if k in d}, required_tags=tuple(str(x) for x in d.get("required_tags", ())),
                counts_attack=d.get("counts_attack"), effects=_effects(d))
    return Maneuver(mid=str(d["id"]), name=str(d.get("name", d["id"])), description=str(d.get("text") or d.get("description") or ""),
                    to_hit=int(d.get("to_hit", 0)), actions=None if d.get("actions") is None else int(d["actions"]),
                    cost_reactions=int(d.get("reactions") or d.get("cost_reactions") or 0), moves=bool(d.get("moves", False)),
                    usage=Usage(n, n, str(d.get("recharge", "manual")), wait) if n or wait else None,
                    special=_special(d.get("special")), source=source or source_of(rid), icon=str(d.get("icon", "")), **more)


def _status(rid, d, source=None):
    charges = d.get("charges")
    extra = {k: d[k] for k in STATUS_FIELDS if k in d}
    if "one_shot" in d:                # e.g. 2 temp HP for one tick (Heavy swing, package 37)
        extra["one_shot"] = tuple(OneShot(o["resource"], int(o.get("amount", 0)), str(o.get("dice", "")))
                                  for o in d["one_shot"])
    return Status(name=d.get("name", d["id"]), sid=d["id"], effects=_effects(d), active=False,
                  source=source or source_of(rid),
                  duration=d.get("duration", "infinite"), note=d.get("text", ""), triggers=_triggers(d),
                  charges=Pool(int(charges), int(charges)) if charges else None,
                  rerolls=rr.from_data(d.get("rerolls")), pools=rt.grants_from_data(d.get("pools")),
                  natural_attacks=na.from_data(d.get("natural_attacks")),
                  tags=tuple(str(t) for t in d.get("tags", ())), **extra)


def _pool(rid, p, source=None):
    return ResourcePool(p["id"], p.get("name", p["id"]), p.get("max", 0), int(p.get("current", 0)),
                        p.get("restore", "manual"), source or source_of(rid), where=rt.where_of(p.get("where")),
                        order=int(p.get("order", 0)), icon=str(p.get("icon", "")), remind=bool(p.get("remind", False)),
                        actions=rt.actions_from_data(p.get("actions")),   # package 68
                        auto=tuple(str(x) for x in p.get("auto", ())), auto_off=tuple(str(x) for x in p.get("auto_off", ())))


def _quirk(rid, q, source=None):
    return Quirk(q["id"], q.get("name", q["id"]), text=q.get("text", ""), effects=_effects(q),
                 source=source or source_of(rid), rerolls=rr.from_data(q.get("rerolls")))


def take_ability(ch, rid, a, cost=None, source=None):
    """The character with one race ability taken (package 40, owner decision 2): the ability feat (source race:<rid>)
    and everything the ability carries: its statuses, pools, quirks (source race:<rid>), languages, the speed (a base
    ability "<race>: speed") and its type tags. A record whose id the character already has is not added twice.
    The feat lists what it added (Feat.brought) so removing it (package 40 P4) takes exactly that away.
    Package 45: a class ability is taken the same way with source = "class:<class id>"."""
    feat = ability_feat(rid, a, source)
    if cost is not None:
        feat = replace(feat, cost=cost)
    brought, fields = [], {}
    for coll, key, make in (("statuses", "sid", _status), ("pools", "pid", _pool), ("quirks", "kid", _quirk),
                            ("maneuvers", "mid", _maneuver)):
        have = {getattr(r, key) for r in getattr(ch, coll)}
        new = tuple(r for r in (make(rid, d, source) for d in a.get(coll, ())) if getattr(r, key) not in have)
        brought += ["%s:%s" % (coll, getattr(r, key)) for r in new]
        fields[coll] = getattr(ch, coll) + new
    langs = rl.languages(a.get("languages", ()), ch.languages)
    brought += ["languages:" + lg.lid for lg in langs]
    fields["languages"] = ch.languages + langs
    if a.get("asks") and not any(t.tid == a["id"] for t in ch.templates):      # package 88: its free choices
        from wp.model import template_build as tb
        from wp.model.template import Template
        fields["templates"] = ch.templates + (Template(a["id"], str(a.get("name", a["id"])), asks=tb.made_asks(a["asks"])),)
        brought.append("templates:" + a["id"])
    if a.get("speed") is not None:
        brought.append("base_speed:%d" % int(ch.base_speed))
        fields["base_speed"] = int(a["speed"])
    feat = replace(feat, brought=tuple(brought))
    return _started(replace(ch, feats=ch.feats + (feat,), **fields), a, brought)


def _started(ch, a, brought):
    """Package 68: a new pool whose data names a start value (a number or a formula) starts with it."""
    from wp.model import formulas as fx
    starts = {p["id"]: p["start"] for p in a.get("pools", ()) if str(p.get("start", "")).strip()
              and "pools:" + p["id"] in brought}
    return ch if not starts else replace(ch, pools=tuple(
        replace(p, current=max(0, fx.safe_value(starts[p.pid], ch))) if p.pid in starts else p for p in ch.pools))


def race_name(ch):
    """The race name (package 40, decision 4): the name the player wrote; a character saved before package 40 shows
    the name of its taken race entry (its snapshot), else its race id."""
    return ch.race_name or snapshot(ch).get("name") or ch.race_id


def groups(ch):
    """((race id, ((feat id, name, text), ...)), ...): the taken race abilities grouped by their source race:<id>,
    in the order they were taken."""
    out = {}
    for f in ch.feats:
        if f.source.startswith(SOURCE):
            out.setdefault(f.source[len(SOURCE):], []).append((f.fid, f.title or f.fid, f.text))
    return tuple((rid, tuple(rows)) for rid, rows in out.items())


def view(ch):
    """The race view: the free race name, the taken race abilities grouped by race, the speed (the base speed), the
    type tags and the languages the race abilities gave."""
    snap = snapshot(ch)
    race = tuple(f for f in ch.feats if f.source.startswith(SOURCE))
    tags = tuple(snap.get("type_tags", ())) + tuple(t for f in race for t in f.type_tags)
    given = set(snap.get("_languages_given", ())) | {b.split(":", 1)[1] for f in race for b in f.brought
                                                     if b.startswith("languages:")}
    return {"name": race_name(ch), "groups": groups(ch), "speed": ch.base_speed, "type_tags": tuple(dict.fromkeys(tags)),
            "languages": tuple((lg.name, lg.native) for lg in ch.languages if lg.lid in given)}
