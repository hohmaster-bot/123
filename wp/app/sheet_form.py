"""The commands of the changed fields of the sheet editor (package 41; split from forms.py in package 87B). Qt-free."""
from wp.app import forms as fm


def plan(session, fs, values):
    ch, spec = session.character, fm.DEF["forms"][fm.SHEET]
    before = {f.key: f.value for f in fs}
    out, sheet, lists = [], {}, []
    for key, v in values.items():
        if v == before.get(key) or (v is None and key != "xp_add"):
            continue
        sp = spec.get("special", {}).get(key)
        if key.startswith(fm.ABILITY):
            _, a, f = key.split(":")
            out.append(("edit_ability", {"name": a, f: v}))
        elif key in fm.NAMED_LISTS:
            if fm.NAMED_LISTS[key][0] not in lists:
                lists.append(fm.NAMED_LISTS[key][0])
        elif key.startswith(fm.COURSE):
            sheet.setdefault("attention_courses", dict(ch.attention_courses))[key[len(fm.COURSE):]] = v
        elif sp:
            if v is not None and v != 0:
                out.append((sp["command"], dict(sp.get("with", {}), **{sp["param"]: v})))
        else:
            sheet[key] = v
    for coll in lists:
        out += _named_plan(ch, values, before, coll)
    if sheet:
        out.insert(0, ("edit_sheet", sheet))
    return out


def _named_plan(ch, values, before, coll):
    """The commands of a list of names and of the list of those with the flag (package 87B: languages and the native ones,
    seeds and the sprouted ones); a name only in the second list comes to both."""
    from wp.commands.edit_cmds import COLLECTIONS
    from wp.model import ids
    from wp.model.character import Language, Seed
    make, oid = {"languages": Language, "seeds": Seed}[coll], COLLECTIONS[coll]
    get = lambda key: list(values.get(key) if values.get(key) is not None else before.get(key) or ())      # noqa: E731
    plain, flagged = (next(k for k, (c, flag) in fm.NAMED_LISTS.items() if c == coll and bool(flag) == f) for f in (False, True))
    flag, names, on = fm.NAMED_LISTS[flagged][1], get(plain), get(flagged)
    old = {x.name for x in getattr(ch, coll)}
    gone = [n for n in old if n not in names]
    on = [n for n in on if n not in gone]
    names += [n for n in on if n not in names]
    out = [("remove_entry", {"collection": coll, "oid": getattr(x, oid)}) for x in getattr(ch, coll) if x.name in gone]
    out += [("edit_entry", {"collection": coll, "oid": getattr(x, oid), flag: x.name in on}) for x in getattr(ch, coll)
            if x.name not in gone and getattr(x, flag) != (x.name in on)]
    taken = [getattr(x, oid) for x in getattr(ch, coll)]
    for n in names:
        if n not in old:
            taken.append(ids.make_id(n, taken))
            old.add(n)
            out.append(("add_entry", {"collection": coll, "record": make(taken[-1], n, n in on)}))
    return out
