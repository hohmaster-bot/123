"""Package 87B B-0: the log shows names, never ids ("Ataka: weapon:kinzhal (v serii: 1)" of the owner's screen). Every text
journal.cmd.* that prints a record is written for every record of a full character AND for every id the program counts by
itself (the attack of a weapon in the hands, a natural attack, a status for a chosen thing, "feat:<id>" of a charge).
Run: python Wp_claude/tests/model/test_p87b_log.py"""
import json
import os
import re
import sys
from dataclasses import fields, is_dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TESTS))
sys.path.insert(0, os.path.join(TESTS, "core"))
sys.path.insert(0, ROOT)
from _runner import Suite  # noqa: E402
from dataclasses import replace  # noqa: E402

from wp.app import journal_text as jt  # noqa: E402
from wp.commands import journal  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.model import natural  # noqa: E402
from wp.model import standard  # noqa: E402
from wp.model.character import LogEntry  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

RICH = os.path.join(TESTS, "compat", "release_1", "characters")
S = Suite("p87b_log")
RU = json.load(open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8"))
IDS = ("iid", "sid", "fid", "rid", "mid", "cid", "did", "oid", "pid", "kid", "lid", "spid", "tid", "ref", "owner_id",
       "status", "template", "holder", "record", "training", "injury_id", "seed_id", "pack")
HOME = {"iid": "items", "sid": "statuses", "fid": "feats", "mid": "maneuvers", "cid": "creatures", "did": "drives",
        "pid": "pools", "kid": "quirks", "lid": "lenses", "spid": "spells", "injury_id": "injuries", "seed_id": "seeds"}


def load(name):
    with open(os.path.join(RICH, name + ".json"), encoding="utf-8") as f:
        ch = cio.loads(f.read())
    return replace(ch, statuses=ch.statuses + (Status("Blade on fire", "burning:kinzhal", source="feat:x"),))


def named(ch):
    """{param: ((id, its name), ...)}: the records with a name of the collection the param belongs to."""
    out = {}
    for param, coll in HOME.items():
        rows = []
        for r in getattr(ch, coll):
            key = next((getattr(r, f.name) for f in fields(r) if f.name.endswith("id") and getattr(r, f.name)), "") \
                if is_dataclass(r) else ""
            name = journal._record_name(r)
            if key and name:
                rows.append((key, name))
        out[param] = rows
    out["rid"] = [(r.rid, natural.name(ch, r.rid)) for r in natural.records(ch)]
    out["rid"] += [("weapon:" + i.iid, i.name) for i in ch.items if i.groups]
    out["owner_id"] = [("feat:" + k, n) for k, n in out["fid"]] + out["fid"] + out["iid"]
    out["ref"] = out["owner_id"]
    out["sid"] = out["sid"] + [(k + ":fire", n) for k, n in out["sid"] if ":" not in k]
    return out


def lines(ch):
    """(a text that shows an id, ...), how many texts were written."""
    bad, n = [], 0
    have = named(ch)
    for key, text in RU.items():
        if not key.startswith("journal.cmd."):
            continue
        for param in IDS:
            if not re.search(r"\{[?!+]?%s[}@]" % param, text):
                continue
            for i, name in have.get(param, ()):
                entry = LogEntry(seq=1, command=key[12:], kind="other", params={param: i}, result={},
                                 names=journal.names_of((ch,), {param: i}))
                said = jt.text(entry, "ru", ch)
                n += 1
                if name not in said or i in said.replace(name, ""):
                    bad.append((key[12:], param, i, said))
    return bad, n


@S.case("rich", "every record and every counted id of the full character, in every text that names one", ([], True))
def _():
    bad, n = lines(load("rich"))
    print("written: %d" % n)
    return bad[:8], n > 100


@S.case("klementin", "the same with the second character of the release", ([], True))
def _():
    bad, n = lines(load("klementin"))
    print("written: %d" % n)
    return bad[:8], n > 100


@S.case("standard", "a maneuver everybody has: its words, not its id", [])
def _():
    ch, bad = load("rich"), []
    for mid in standard.IDS:
        for cmd in ("use_standard", "use_maneuver"):
            e = LogEntry(seq=1, command=cmd, kind="other", params={"mid": mid}, result={},
                         names=journal.names_of((ch,), {"mid": mid}))
            said = jt.text(e, "ru", ch)
            if mid in said:
                bad.append((cmd, mid, said))
    return bad


if __name__ == "__main__":
    sys.exit(S.run())
