"""Package 86 N (owner 2026-12-24; RULES/modules.md "Names of a rule set"): a text of the screen holds a mark in place
of the word, the word comes from the present rule set. Done for the two words the rule sets call differently: the
balance (Ranniag: energy) and the money (Ranniag: MZ). Russian words by hand.
Run: python Wp_claude/tests/ui/test_p86n.py"""
import io
import json
import os
import re
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p74_kit import settle  # noqa: E402
from _p75_kit import lite  # noqa: E402
from test_p79be import strong  # noqa: E402

from PySide6.QtWidgets import QAbstractButton, QLabel, QTableWidget  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.i18n import i18n, names  # noqa: E402

S = Suite("test_p86n")
ROOT = os.path.join(HERE, "..", "..", "..")
BALANCE, ENERGY = "\u0431\u0430\u043b\u0430\u043d\u0441", "\u044d\u043d\u0435\u0440\u0433"
WORDS = BALANCE + "|\u0434\u0435\u043d\\.|\u0434\u0435\u043d\u0435\u0433|\u0434\u0435\u043d\u044c\u0433"
# the texts that keep the word itself: another meaning (positive / negative energy, a drained status), the names of
# the rules of Ranniag's exhaustion, "no such thing in this rule set", and the money line that names its own unit
KEEP = ("damage_type.", "damage.negative", "damage.positive", "status.energy_drained", "rules.mechanics.energy_",
        "reason.no_energy", "creation.money")


def ru():
    with io.open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if isinstance(v, str) and not k.startswith("_")}


@S.case("no-bare-word", "no text of ru.json says the balance or the money without a mark, but the listed ones", [])
def _():
    def kept(k):
        return k == "creation.money" or any(k.startswith(x) for x in KEEP if x != "creation.money")
    return sorted(k for k, v in ru().items() if re.search(WORDS, re.sub(r"\{[^}]*\}", "", v), re.I) and not kept(k))


@S.case("forms", "a mark takes the word of the case, a capital mark a capital word; the rule set changes the word",
        ("\u0421\u0442\u043e\u0438\u0442 \u0431\u0430\u043b\u0430\u043d\u0441\u0430", "\u0411\u0430\u043b\u0430\u043d\u0441",
         "\u042d\u043d\u0435\u0440\u0433\u0438\u044e", "\u041c\u0417", "{~nothing.nom}"))
def _():
    s, _w = strong("n-forms")
    names.follow(s)
    a = i18n.t("form.field.cost_balance", "ru")
    b = i18n.t("resource.balance", "ru")
    ch = s.character
    s.character = replace(ch, mechanics=replace(ch.mechanics, mid="ranniag"))
    return a, b, names.fill("{~Balance.acc}", "ru"), names.fill("{~money.short}", "ru"), names.fill("{~nothing.nom}", "ru")


def shown(top):
    """The words of one window: its labels, buttons and table headers."""
    out = [x.text() if hasattr(x, "text") else "" for x in [top] + top.findChildren(QLabel)
           + top.findChildren(QAbstractButton)]
    for t in top.findChildren(QTableWidget):
        out += [t.horizontalHeaderItem(i).text() for i in range(t.columnCount()) if t.horizontalHeaderItem(i)]
    return [t for t in out if t]


def count(top, word):
    return sum(1 for t in shown(top) if re.search(word, t, re.I))


def windows(s, w, mid):
    ch = s.character
    s.new("R" + mid, replace(ch, mechanics=replace(ch.mechanics, mid=mid, effects=())))
    w.character_changed()
    for block in [b for b in w.blocks.values() if hasattr(b, "tab_page")]:
        for tab in block.open_tabs():
            block.tab_page(tab)
    settle()


@S.case("main-window", "Ranniag: no label of the window and its tabs says the balance, the energy is said; back to "
        "Classic: no energy", (0, True, 0, True))
def _():
    s, w = strong("n-main")
    w.show()
    windows(s, w, "ranniag")
    ran = count(w, BALANCE), count(w, ENERGY) > 0
    windows(s, w, "classic")
    return ran + (count(w, ENERGY), count(w, BALANCE) > 0)


def switch(s, mid):
    """The rule set taken by its command (the catalog tab "Mechanics"), as the player does it."""
    s.set_editor_mode(True) if hasattr(s, "set_editor_mode") else None
    r = s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", mid))
    assert r.ok, r
    settle()


@S.case("command-in-lite", "Clementine (Ranniag): the rule set switched by its command while Lite is shown: Lite says the "
        "new words at once, and the main window after it", (True, 0, True, 0, 0))
def _():
    s, w, m = lite("n-lite")
    had = count(m.lite, ENERGY) > 0
    switch(s, "classic")
    classic = count(m.lite, ENERGY)
    switch(s, "ranniag")
    again = count(m.lite, ENERGY) > 0, count(m.lite, BALANCE)
    w.actions["lite"].trigger()
    settle()
    return (had, classic) + again + (count(w, BALANCE),)


if __name__ == "__main__":
    sys.exit(S.run())
