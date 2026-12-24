"""Package 80: what the self check of the built program (wp/ui/selftest.py) needs from below the window."""
import io
import json
import os

from wp.catalog import store as cs
from wp.model.character import Item


def catalog_counts():
    """{kind: entries} of the shipped catalogs; every count equals what the files hold."""
    counts = {}
    for name in sorted(os.listdir(cs.SHIPPED_DIR)):
        path = os.path.join(cs.SHIPPED_DIR, name)
        raw, kind = 0, name[:-5] if name.endswith(".json") else name
        if cs.EXTRA in kind:                      # package 85: counted with the main file of its kind
            continue
        parts = ([path] + list(cs.extra_paths(cs.SHIPPED_DIR, kind)) if os.path.isfile(path)
                 else [os.path.join(path, x) for x in sorted(os.listdir(path))])
        for part in parts:
            if not part.endswith(".json"):
                continue
            with io.open(part, encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict) or data.get("kind") != kind:
                raw = None                     # not a catalog (a table of the engine)
                break
            raw += len(data.get("entries", ()))
        if raw is None:
            continue
        loaded = len(cs.load_shipped(kind).entries)
        assert loaded == raw, "%s: %d loaded, %d in the files" % (kind, loaded, raw)
        counts[kind] = loaded
    assert len(counts) >= 8, "only %s" % sorted(counts)
    return counts


def sword():
    """The item of the check: a sword in the right hand."""
    return Item("st_sword", "Selftest sword", kind="weapon", hands=1, groups=("basic_simple",), in_hands=True,
                hand="right", damage_medium="1d6")
