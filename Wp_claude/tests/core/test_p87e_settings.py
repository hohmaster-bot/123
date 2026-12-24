"""Package 87A2 E1: a settings file that is not whole, without Qt. Every field of today's file, at every depth, in turn taken
out, of a wrong type, out of its limits: the file is read, what the readers get has the shipped shape, everything else the
player set stays. The files of the released versions and of November (samples_settings/, each written by the code of that
version). The windows on them: ui/test_p87e_windows.py. Run: python Wp_claude/tests/core/test_p87e_settings.py"""
import copy
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _runner import Suite  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.settings import designs, keys, lite, radial_menus  # noqa: E402
from wp.settings import schema as sch  # noqa: E402
from wp.settings import store as st  # noqa: E402

S = Suite("test_p87e_settings")
SAMPLES = os.path.join(HERE, "..", "samples_settings")
STRIP = ("temp_hp", "attention", "initiative")
WRONG = (None, 7, -5, 10 ** 9, "nonsense", True, [], [3], {}, {"x": 1}, 0.5)


def sample(name="2026.12.24.4"):
    with io.open(os.path.join(SAMPLES, name + ".json"), encoding="utf-8") as f:
        data = json.load(f)
    for prof in data["profiles"]["classic"]:       # the second strip of the player (every shipped sample has it empty)
        prof["strips"] = [list(STRIP)]
    return data


def paths(v, way=()):
    """Every field at every depth; of a long list the first two records."""
    pairs = v.items() if isinstance(v, dict) else enumerate(v[:2]) if isinstance(v, list) else ()
    for k, x in list(pairs):
        yield way + (k,)
        yield from paths(x, way + (k,))


def put(data, way, value):
    new = copy.deepcopy(data)
    at = new
    for k in way[:-1]:
        at = at[k]
    if value is KeyError:
        del at[way[-1]]
    else:
        at[way[-1]] = value
    return new


def same(value, like):
    if isinstance(like, bool) or isinstance(value, bool):
        return isinstance(like, bool) and isinstance(value, bool)
    if isinstance(like, (int, float)):
        return isinstance(value, (int, float))
    return isinstance(value, tuple if isinstance(like, tuple) else dict if hasattr(like, "items") else type(like))


def faults(app):
    """What a reader of this file could fall over."""
    out = [k for k, v in app.values.items() if sch.check_key(k, v) and k in sch.KEYS]
    for mode in st.MODES:
        prof, like = st.profile(app, mode), st._shipped_profiles()[mode][0]
        out += ["%s.%s" % (mode, k) for k in like if not same(prof[k], like[k])]
        out += ["%s.%s" % (mode, k) for k, v in prof.items() if k in sch.FIELDS[mode] and sch.check_value(sch.FIELDS[mode][k], v)]
        for coll in ("panels", "elements", "cells"):
            out += ["%s.%s" % (coll, r) for r in prof.get(coll, ()) if not isinstance(r.get("id"), str)]
    lt, cl = st.profile(app, "lite"), st.profile(app, "classic")
    for p in lite.pages(lt):
        out += [] if isinstance(p["name"], str) and all(isinstance(x, str) for x in p["panels"]) else ["page %s" % p["id"]]
        lite.name_key(p)
    for form in cl["doll"].values():
        out += ["doll"] if isinstance(form, tuple) and not all({"id", "x", "y", "width", "height"} <= set(r) for r in form) else []
    out += [] if all(isinstance(c, str) for s in cl["strips"] for c in s) else ["strips"]
    radial_menus.kept(cl)
    dict(radial_menus.outer_off(cl))
    radial_menus.outer_scroll(cl)
    for a in ("sheet", "exit", "menu:attacks"):
        keys.key_of(app, a)
    for d in app.designs:
        designs.content(app, d["id"])
    for name in app.owners:
        designs.enter(app, name, tuple(app.owners))
    st.loads(st.dumps(app))
    return out


@S.case("every-field", "every field at every depth, missing and with eleven wrong values: read, and nothing a reader falls over",
        ([], True))
def _():
    data, bad, n = sample(), [], 0
    for way in paths(data):
        for value in (KeyError,) + WRONG:
            if way in (("kind",),) and isinstance(value, str):      # another kind of file is no settings file
                continue
            if way == ("format",) and isinstance(value, int) and not isinstance(value, bool):
                continue
            n += 1
            try:
                got = faults(st.from_data(put(data, way, value)))
            except Exception as e:      # noqa: BLE001 - whatever falls is the finding
                got = "%s: %s" % (type(e).__name__, e)
            if got:
                bad.append((way, value if value is not KeyError else "missing", got))
    return bad[:8], n > 2000


@S.case("others-stay", "one broken value costs only itself: the scale 1.2, the text 15, the own page and the own menu stay",
        (1.2, 13, True, True, 100))
def _():
    data = put(put(sample(), ("values", "font_size"), "big"), ("profiles", "lite", 0, "scale"), 9000)
    app = st.from_data(data)
    lt, cl = st.profile(app, "lite"), st.profile(app, "classic")
    return (st.get(app, "ui_scale"), st.get(app, "font_size"), any(p["name"] == "Mine" for p in lite.pages(lt)),
            any(m["name"] == "Own" for m in radial_menus.kept(cl)), lt["scale"])


@S.case("versions", "the files of the seven versions given out and of November: read, the scale 1.2 and the text 15 are there",
        (8, []))
def _():
    names = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(SAMPLES, "*.json")))
    bad = []
    for name in names:
        app = st.from_data(sample(name))
        if faults(app) or (st.get(app, "ui_scale"), st.get(app, "font_size")) != (1.2, 15):
            bad.append(name)
    return len(names), bad


@S.case("whole", "a whole file is not changed by the reading", True)
def _():
    data = sample()
    return st.to_data(st.from_data(data))["profiles"] == data["profiles"] and qc.LAYOUT is not None


@S.case("strips", "the second strip under the window stays, in the profile and in a design; only its broken part goes",
        ([list(STRIP)], [list(STRIP)], [["attention"]]))
def _():
    data = sample()
    data["designs"] = [{"id": "d1", "name": "D", "content": {"classic": {"strips": [list(STRIP)]}}}]
    app = st.from_data(data)
    broken = st.from_data(put(sample(), ("profiles", "classic", 0, "strips"), [["attention", 7], "x", None]))
    return ([list(s) for s in st.profile(app, "classic")["strips"]],
            [list(s) for s in app.designs[0]["content"]["classic"]["strips"]],
            [list(s) for s in st.profile(broken, "classic")["strips"]])


@S.case("unknown", "what a newer version added stays", ("kept", 5))
def _():
    data = put(put(sample(), ("values", "later_key"), "kept"), ("profiles", "lite", 0, "later_field"), 5)
    app = st.from_data(data)
    return app.values["later_key"], st.profile(app, "lite")["later_field"]


if __name__ == "__main__":
    sys.exit(S.run())
