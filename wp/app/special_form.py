"""What the lists of the form of a special attack offer and how its plain data turns into a record (package 83 C4),
without Qt."""
import dataclasses

from wp.app import ui_data
from wp.catalog import store as cs
from wp.model import defense_view as dfv
from wp.model import mastery as mst
from wp.model import special as spc
from wp.rules_data import rules as rd

DAMAGE_MODES = ("", "plus", "own", "none")
ROLLS = ("", "cmb", "none")
SAVES = ("", "fort", "ref", "will")
OWN_STATUS = "own_status"
UNARMED, ANY = spc.UNARMED, spc.ANY
WORDS = (("special.word.style", "style"), ("special.word.spent", "spent"))   # a formula typed in the player's words


def words(tr, formula):
    """The stored formula in the player's words."""
    out = str(formula or "")
    for key, code in WORDS:
        out = out.replace(code, tr(key))
    return out


def codes(tr, text):
    out = str(text or "").strip()
    for key, code in WORDS:
        word = tr(key)
        low = out.lower()
        while word.lower() in low:
            at = low.index(word.lower())
            out = out[:at] + code + out[at + len(word):]
            low = out.lower()
    return out


def lean(special):
    """Without the parts that say nothing (a file keeps only what differs from the defaults)."""
    plain = spc.PLAIN
    return {k: v for k, v in special.items() if v != getattr(plain, k) and not (k in ("only_kinds", "first_free_kinds", "pair_kinds") and not v)}


def data_of(m):
    """A record of the character as the plain data of the form."""
    out = {k: getattr(m, k) for k in ("mid", "name", "description", "to_hit", "damage", "cost_actions", "actions",
                                      "cost_balance", "cost_spirit", "cost_reactions", "required_group",
                                      "required_level", "moves", "icon")}
    out["required_tags"] = tuple(m.required_tags)
    out["special"] = {f.name: getattr(m.special, f.name) for f in dataclasses.fields(m.special)} if m.special else {}
    out["with"] = spc.of(m).with_what
    return out


def _entry(session, gid):
    return ui_data.catalog_entry(session, "weapon_groups", gid) or {}


def group_name(session, gid):
    from wp.app import mastery_data
    return mastery_data.group_name(session, gid)


def kind_choices(session, gid):
    """(kind id, name): the weapon kinds of the group; without one, of the weapons of the character."""
    held = [it.wkind for it in session.character.items if it.wkind and (not gid or gid in it.groups)]
    names = {}
    rows = {e["id"]: e for e, _layer in cs.merged(session.catalog("weapons"))}
    for e in rows.values():
        if (gid and gid in e.get("groups", ())) or e["id"] in held:
            kind = e.get("wkind") or e["id"]       # package 99: an own dagger counts as a dagger, so the technique names the dagger
            names[kind] = rows.get(kind, e).get("name", kind)
    for kind in held:
        names.setdefault(kind, kind)
    return tuple(sorted(names.items(), key=lambda x: x[1]))


def kind_name(session, kind):
    """The words of a weapon kind of the catalog (package 87D)."""
    return next((str(e.get("name") or kind) for e, _layer in cs.merged(session.catalog("weapons")) if e["id"] == kind), kind)


def choices(session, tr, gid="", tags=(), own=True):
    """What the lists offer. gid = the style / group; own = a record of the character (else a row of a style, whose
    stances and resources are the style's own)."""
    ch = session.character
    custom = own and not gid and tags
    if gid:
        here = [("", tr("special.with.group", name=group_name(session, gid))), ("any", tr("special.with.any"))]
    else:
        here = [("", tr("special.with.written") if custom else tr("special.with.any"))]
    here += [("unarmed", tr("special.with.unarmed")), ("natural", tr("special.with.natural"))]
    entry = _entry(session, gid) if gid else {}
    pools = [(str(g.get("id") or g.get("pid")), str(g.get("name") or g.get("id") or g.get("pid")))
             for g in entry.get("pools", ())]
    stances = [(str(s.get("id") or ""), str(s.get("name", ""))) for s in entry.get("stances", ()) if s.get("id")]
    if own:
        have = {p[1] for p in pools}
        pools += [(p.pid, p.name) for p in (ch.pools if ch is not None else ()) if p.name not in have]
        stances = [(f.fid, f.title or f.fid) for f in (ch.feats if ch is not None else ()) if f.is_stance]
    statuses = {e["id"]: e for e, _layer in cs.merged(session.catalog("statuses"))}
    with rd.using(ch) if ch is not None else _nothing():
        most = int(rd.const("special.max_strikes", ch))
    return {"with": here, "kinds": kind_choices(session, gid) if ch is not None else (), "pools": tuple(pools),
            "stances": tuple(stances), "statuses": statuses, "types": tuple(dfv.TYPES), "max_strikes": most}


class _nothing:
    def __enter__(self):
        return None

    def __exit__(self, *_a):
        return False


def tags_of(data, gid, with_what):
    """required_tags of a record of the character after "what with" was chosen."""
    if with_what == "unarmed":
        return ("unarmed",)
    if with_what in ("any", "natural"):
        return ()
    if gid:
        return (gid,)
    return tuple(data.get("required_tags", ()))


def record_params(data, values, gid, level):
    """The params of add_maneuver / edit_maneuver from the form. values = SpecialFields.value() + "name"."""
    out = dict(values)
    with_what = out.pop("_with", None)
    if "special" in out:
        out["special"] = lean(hidden_kept(data.get("special"), out["special"]))
    moved = gid != data.get("required_group", "")
    if with_what is not None or moved:
        now = with_what if with_what is not None else data.get("with", "")
        out["required_tags"] = tags_of(data, gid, now)
        special = dict(out.get("special", data.get("special") or {}))
        special["with_what"] = now
        out["special"] = lean(special)
    fresh = not data.get("mid")
    if fresh or moved:
        out["required_group"] = gid
    if fresh or level != data.get("required_level", 0):
        out["required_level"] = level
    return out


def groups(session):
    """(gid, name) of the styles and groups on the sheet."""
    ch = session.character
    return tuple((e.gid, group_name(session, e.gid)) for e in ch.weapons if not mst.is_named(e.gid))


def row_choices(session, tr, gid, row):
    """The lists of the row of a style: its own stances and resources when the style is saved already."""
    got = choices(session, tr, gid, (), own=False)
    if not gid:
        got["with"] = [("", tr("special.with.style")), ("any", tr("special.with.any"))] + got["with"][1:]
    else:
        got["with"][0] = ("", tr("special.with.style"))
    return got


def icons(tr):
    """((name, words), ...) of the pictures of a technique (package 87B); "" = as its weapon."""
    from wp.app import icons as ic
    return (("", tr("special.form.icon_none")),) + tuple((n, tr("choice.icon." + n)) for n in ic.technique_names())


HIDDEN = ("die_set", "first_free_kinds")                   # package 85: parts of a special attack that the form has no field for


def hidden_kept(before, now):
    before = before or {}
    return dict(now or {}, **{k: before[k] for k in HIDDEN if before.get(k)})


def row_of(row, name, level, values):
    """The row of a catalog entry from the fields: what was touched replaces, the rest stays as written."""
    out = dict(row, name=name, level=level)
    with_what = values.pop("_with", None)
    if "special" in values:
        values["special"] = hidden_kept(row.get("special"), values["special"])
    out.update(values)
    special = dict(out.get("special") or {})
    if with_what is not None:
        special["with_what"] = with_what
        out.pop("unarmed", None)
    out["special"] = lean(special)
    if not out["special"]:
        del out["special"]
    if not out.get("icon"):
        out.pop("icon", None)
    if not out.get("moves"):
        out.pop("moves", None)
    if out.get("actions") is None:
        out.pop("actions", None)
    return out


def row_words(tr, row):
    """The short words of a row of a style in its list: price, damage, strikes."""
    sp = dict(row.get("special") or {})
    out = [tr("special.price." + k, n=int(row["cost_" + k])) for k in ("balance", "spirit", "reactions")
           if row.get("cost_" + k)]
    if sp.get("balance_all"):
        out.append(tr("special.price.balance_all"))
    if sp.get("damage_mode") == "own":
        out.append(words(tr, sp.get("extra_dice", "")))
    if int(sp.get("strikes", 1)) > 1:
        out.append(tr("attack.strikes", n=sp["strikes"]))
    out += [tr("special.form." + k) + " %+d" % int(row[k]) for k in ("to_hit",) if row.get(k)]
    return tuple(out)
