"""Package 39 P4 (UI audit): the one-line fixes found by the audit. The unarmed attack button of the combat block
was refused ("no attack record unarmed") when the character had no stored unarmed record. A drive +1 / -1 level without enough comfort showed
the raw key reason.not_enough_comfort (no text in any language); now every refusal reason raised in the code has a
text (ru or en). Numbers by hand: constants drives.buy_up_cost 3, drives.buy_down_cost 2; comfort 0.
Run: python Wp_claude/tests/app/test_audit39.py"""
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_audit39")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAISE = re.compile(r'CommandError\((?:[^()]|\([^()]*\))*?,\s*"([a-z_0-9]+)"', re.S)


def reasons():
    out = set()
    for p in glob.glob(os.path.join(ROOT, "wp", "**", "*.py"), recursive=True):
        with io.open(p, encoding="utf-8") as f:
            out |= set(RAISE.findall(f.read()))
    return out


def _untexted():
    return sorted(r for r in reasons() if i18n.t("reason." + r, "en") == "reason." + r)


S.case("texts", "audit: every refusal reason raised in the code has a text (none shows its raw key)", [])(_untexted)


def _drive(cmd):
    c = dispatch(Character(), "add_drive", name="Revenge", level=1).state
    try:
        dispatch(c, cmd, did=c.drives[0].did)
    except CommandError as e:
        return i18n.text_for(e, "en")
    return "no refusal"


S.case("drive-up", "audit: +1 drive level with comfort 0 says need 3, have 0", "not enough comfort: need 3, have 0")(
    lambda: _drive("drive_buy_up"))
S.case("drive-down", "audit: -1 drive level with comfort 0 says need 2, have 0", "not enough comfort: need 2, have 0")(
    lambda: _drive("drive_buy_down"))

def _unarmed():
    c = Character()
    r = dispatch(c, "use_attack", rid="unarmed")
    r2 = dispatch(r.state, "use_attack", rid="unarmed")
    return len(c.attacks), r.state.iterative_count, r2.state.iterative_count, r2.state.log[-1].command


# no stored record; the combat block shows the default unarmed attack: a click counts 0 -> 1 -> 2
S.case("unarmed", "audit: the always-shown unarmed attack button works without a stored record (iterative 0 -> 1 -> 2)",
       (0, 1, 2, "use_attack"))(_unarmed)

if __name__ == "__main__":
    sys.exit(S.run())
