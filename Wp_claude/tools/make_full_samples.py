"""The full samples (package 87B B-0 a): one file of a character, of the settings (values, both layout profiles, Lite, the
designs) and of an own catalog with EVERY stored field filled with a value that is not the default. Why: version .6 wiped the
second strip of the owner's window and every test was green, because the strip was empty in every sample.

    python Wp_claude/tools/make_full_samples.py            writes tests/samples_full/*.json
The test tests/storage/test_p87b_full.py falls when a new stored field is not in them: run this tool again and commit.
filled(cls) -> an instance; the character is a heap of values, not a hero: no rule is read from it."""
import dataclasses
import io
import json
import os
import sys
import typing

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from wp.catalog import schema as cat  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.settings import designs as ds  # noqa: E402
from wp.settings import schema as sch  # noqa: E402
from wp.settings import store as st  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

OUT = os.path.join(HERE, "..", "tests", "samples_full")
WORDS = {"Skill.tier": "advanced"}      # a field that takes only words of its own list
_N = [0]


def _default(f):
    if f.default is not dataclasses.MISSING:
        return f.default
    return f.default_factory() if f.default_factory is not dataclasses.MISSING else None


def _word(name):
    _N[0] += 1
    return "%s_%d" % (name, _N[0])


def _inner(cls, name):
    """The record a field of loose type (Any, Dict) holds, by what the program itself puts there."""
    return LOOSE.get("%s.%s" % (cls.__name__, name))


def value(cls, f, hint, deep):
    """A value of the type of the field that is not its default."""
    loose = _inner(cls, f.name)
    if loose is not None:
        return loose() if callable(loose) else loose
    if "%s.%s" % (cls.__name__, f.name) in WORDS:
        return WORDS["%s.%s" % (cls.__name__, f.name)]
    was = _default(f)
    origin, args = typing.get_origin(hint), typing.get_args(hint)
    if origin is typing.Union:
        hint = next(a for a in args if a is not type(None))
        origin, args = typing.get_origin(hint), typing.get_args(hint)
    if hint is bool:
        return not was
    if hint is int:
        return int(was or 0) + 1
    if hint is float:
        return float(was or 0) + 1.5
    if hint is str:
        return _word(f.name)
    if dataclasses.is_dataclass(hint):
        return filled(hint, deep + 1)
    if origin is tuple:
        if len(args) == 2 and args[1] is Ellipsis:
            return (_one(cls, f, args[0], deep),)
        return tuple(_one(cls, f, a, deep) for a in args)
    if origin is dict or hint is dict:
        k, v = args or (str, int)
        return {_one(cls, f, k, deep): _one(cls, f, v, deep)}
    return _word(f.name)


def _one(cls, f, hint, deep):
    origin = typing.get_origin(hint)
    if hint is int:
        return 3
    if hint is float:
        return 2.5
    if hint is bool:
        return True
    if hint is str or hint is typing.Any:
        return _word(f.name)
    if dataclasses.is_dataclass(hint):
        return filled(hint, deep + 1)
    if origin is tuple:
        args = typing.get_args(hint)
        return tuple(_one(cls, f, a, deep) for a in args if a is not Ellipsis)
    if origin is typing.Union:
        return _one(cls, f, next(a for a in typing.get_args(hint) if a is not type(None)), deep)
    return _word(f.name)


DEEP = 6                               # a record inside itself stops here


def filled(cls, deep=0):
    hints = typing.get_type_hints(cls)
    out = {}
    for f in dataclasses.fields(cls):
        if deep > DEEP:
            break
        out[f.name] = value(cls, f, hints[f.name], deep)
    if deep > DEEP:
        out = {f.name: (_word(f.name) if hints[f.name] is str else 1) for f in dataclasses.fields(cls)
               if _default(f) is None and f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING}
    return cls(**out)


def _creature():
    return (filled(cio.Creature, 1),)


def _active():
    return (filled(cio.ClassActive, 2),)


def _of(cls):
    return lambda: (filled(cls, 2),)


LOOSE = {"Template.feats": _of(cio.Feat), "Template.pools": _of(cio.ResourcePool),
         "Template.statuses": _of(cio.Status), "Character.creatures": _creature, "Feat.actives": _active, "RulesSettings.constants": lambda: {"new.hit_die": 8}}


def _entry(kind):
    """One entry of a kind with every field of its table."""
    by = {"int": 3, "number": 2.5, "bool": True, "dice": "1d6", "list": ["word"], "dict": {"ru": "word"}, "any": "word"}
    e = {}
    for f in cat.SCHEMAS[kind]:
        t = f["type"].replace("_or_null", "")
        words = [w for w in f.get("allowed") or () if w]
        e[f["name"]] = words[-1] if words and t in ("str", "int") else words[-1:] if words else by.get(t, "word_" + f["name"])
    return dict(e, id="own_full")


def catalog(kind):
    return cs.dumps(cs.from_data({"kind": kind, "format": cs.FORMAT, "title": "Mine", "counter": 7,
                                  "retired": ["old_id"], "meta": {"note": "word"},
                                  "source": {"id": "own_pack", "name": "Own pack"}, "entries": [_entry(kind)]}))


def setting(spec, shipped=None):
    """A value of a setting that is allowed and is not its default."""
    t, was = spec.get("type", "any"), spec.get("default", shipped)
    if t == "bool":
        return not was
    if t in ("int", "float"):
        n = was or 0
        return next(x for x in (n + 1, n - 1, spec.get("max"), spec.get("min")) if x is not None and x != was
                    and sch.check_value(spec, x) is None)
    if t == "enum":
        return next(x for x in spec["allowed"] if x != was)
    if t in ("string", "folder_name"):
        return "word"
    if t == "color":
        return "#123456"
    if t == "hotkey":
        return "Ctrl+Alt+F7"
    if t in ("point", "rect"):
        return [11, 12, 13, 14][:2 if t == "point" else 4]
    if t == "list":
        one = {"string": "word", "int": 3, "enum": (spec.get("allowed") or ("word",))[0]}.get(spec.get("item"), "word")
        return [x for x in spec.get("allowed", ())][:1] or [one]
    if t == "map":
        one = setting({k: v for k, v in dict(spec, type=spec["value"]).items() if k in ("type", "min", "max", "allowed")}) \
            if "value" in spec else "word"
        return {k: one for k in spec.get("keys") or (["toggle_mode"] if "hotkey" in str(spec.get("value")) else ["word"])}
    return "word"


def _record(table, rid, **more):
    return dict({"id": rid}, **dict({n: setting(s) for n, s in sch.FIELDS[table].items() if n != "id"}, **more))


def _profile(mode):
    shipped = json.loads(json.dumps(st._plain(st._shipped_profiles()[mode][0])))
    out = dict(shipped, **{n: setting(s, shipped.get(n)) for n, s in sch.FIELDS[mode].items() if s["type"] not in ("list", "map")})
    if mode == "lite":
        out.update(elements=[_record("element", "own_element")], pages=shipped["pages"] + [
            {"id": "page_9", "name": "Mine", "panels": ["life", "quick"]}], plates={"page_9/life": [1, 2, 300, 40]})
        return out
    slot = dict(_record("doll_slot", "head"), x=0.1, y=0.2, width=0.3, height=0.4)
    out.update(panels=[_record("panel", "own_panel")], panels_new=[_record("panel", "own_panel")], cells=[_record("cell", "own_cell")],
               doll={"background": "own_picture", "basic": [slot]}, strips=[["temp_hp", "attention"], ["initiative"]],
               quick_layout=[{"kind": "status", "id": "sid:haste", "name": "word"}, {}, {"kind": "arm", "id": "axe"}],
               radial_menus=[{"id": "own_menu", "name": "Own", "source": "own", "items": [{"kind": "skill", "id": "acrobatics"}]}],
               radial_known=["attacks"], radial_outer_off=["attacks"], radial_outer_scroll=not shipped.get("radial_outer_scroll", False),
               notes=[{"id": "note_1", "target": "block:defense", "text": "look here"}])
    return out


def settings():
    values = {k: setting(sch.KEYS[k]) for k in sch.KEYS if sch.KEYS[k]["domain"] != "rules"}
    profiles = {m: [_profile(m)] for m in st.MODES}
    own = {"values": {"pool_order": ["mana"]}, "fields": {"quick_layout": [{"kind": "skill", "id": "acrobatics"}]}}
    look = {m: {k: v for k, v in _profile(m).items() if k not in ds.NAMES + ds.OWN_FIELDS} for m in st.MODES}
    data = {"kind": st.KIND, "format": st.FORMAT, "app": "", "values": values, "profiles": profiles,
            "active": {m: "default" for m in st.MODES},
            "quick_buttons": [_record("quick_button", "own_button")],
            "images": [_record("image", "own_image", file="images/own_image.png")],
            "image_for": {"item:sword": "own_image"},
            "designs": [{"id": "one", "name": "One"},
                        {"id": "two", "name": "Two", "content": {"values": {"font_size": 15}, "classic": dict(
                            look["classic"], tab_rows=3), "lite": dict(look["lite"], scale=120)}}],
            "design": "one", "owners": {"hero": {"design": "one"}, "other": {"design": "two", "own": own}},
            "owner": "hero", "counter": 9, "retired": ["old_id"]}
    return st.dumps(st.from_data(data))


def character():
    _N[0] = 0
    return cio.dumps(filled(cio.Character))


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "catalogs"), exist_ok=True)
    for name, text in [("character", character()), ("settings", settings())] + \
            [("catalogs/" + k, catalog(k)) for k in cat.KINDS]:
        with io.open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as out:
            out.write(text)
    print("written: %d files" % (2 + len(cat.KINDS)))
