"""Package 74 E (owner 2026-12-21, Q500, Q502): any buff can be put on oneself: every status of the catalog by "+ Status" and
every spell of the catalog by "Apply to myself" (the same entries, the command apply_status); the long rest ends the
statuses "until a short rest" too, with their aftermath, in one undo step.
Run: python Wp_claude/tests/model/test_pkg74e.py"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import spell_self  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg74e")
TMP = tempfile.mkdtemp(prefix="wp_p74e_")


def _refused(pairs):
    """The entries that did not give an active status with their source on an empty character; one that is PAID from a class
    resource (the ki aura of a monk) needs that resource and says so in words: not a buff of someone else."""
    bad, n = [], 0
    for eid, entry, source in pairs:
        n += 1
        try:
            r = dispatch(Character(), "apply_status", entry=entry, source=source, ticks=5)
        except CommandError as e:
            bad.append((eid, e.reason))
            continue
        if not any(s.active and s.source == source for s in r.state.statuses):
            bad.append(eid)
    return bad, n > 0


S.case("q500-statuses", "Q500: every status of the catalog can be put on oneself (+ Status); the ki aura without ki is refused in words",
       ([("ki_aura", "status_pays_from_pool")], True))(
    lambda: _refused((e["id"], e, "catalog:" + e["id"]) for e in cs.load_shipped("statuses").entries))
S.case("q500-spells", "Q500: every spell of the catalog can be put on oneself (Apply to myself), a buff from another player too",
       ([], True))(
    lambda: _refused((e["id"], entry, src) for e in cs.load_shipped("spells").entries for entry, src in spell_self.statuses(e)))


def _long():
    s = Session(os.path.join(TMP, "c"), os.path.join(TMP, "s"))
    s.character = Character(statuses=(
        Status("Ward", sid="ward", duration="short_rest", aftermath="weak"), Status("Weak", sid="weak", active=False),
        Status("Hand", sid="hand"), Status("Off", sid="off", duration="short_rest", active=False)))
    r = s.dispatch("long_rest")
    on = sorted(x.name for x in s.character.statuses if x.active)
    s.undo()
    return r.ok, on, sorted(x.name for x in s.character.statuses if x.active), tuple(r.info["ended"])


S.case("q502", "Q502: the long rest ends a status until a short rest: its aftermath starts, the one by hand stays; one undo",
       (True, ["Hand", "Weak"], ["Hand", "Ward"], ("Ward",)))(_long)

if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
