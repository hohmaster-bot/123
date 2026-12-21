"""Package 75 B: spells and their statuses through the window: "Cast" starts the buff in the same record (one undo) and
asks "On myself?" when the spell can go to somebody else; the Spells tab names the status; "+ Status" has "Cast" (the
cost + the effect) and "Effect only" (free)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _runner import Suite  # noqa: E402
from _p74_kit import SHOTS, click, hero, put, settle  # noqa: E402

from wp.catalog import store as cs  # noqa: E402

S = Suite("test_p75b")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
MAGE = "mage_armor"


def mana(s):
    return s.view("resources")["mana"]["current"]


def on(s):
    return sorted(x.name for x in s.character.statuses if x.active and x.source.startswith("spell:"))


def page(w):
    w.blocks["tabs"].select("spells")
    settle()
    return w.blocks["tabs"].pages["spells"]


def learn(s, eid):
    s.dispatch("catalog_add", kind="spells", entry=SPELLS[eid])
    return next(x.spid for x in s.character.spells if x.name == SPELLS[eid]["name"])


# ------------------------------------------------------------------ the cast
@S.case("shield", "RULES/buffs.md: Shield (personal, you) asks nothing: one press of Cast = one record, its status (AC +4 shield), "
        "the mana of circle 1 (1, classes_magic.md); one undo takes back both", (0, 1, ["cast_spell"], 1, 1, 0, 0))
def _():
    s, w, _p = hero("shield")
    spid = learn(s, "shield")
    p = page(w)
    m, n, asked, was = mana(s), len(s.character.log), len(w.messages), len(on(s))
    p.cast(spid)
    settle()
    questions = sum("?" in t for t in w.messages[asked:])
    new = [e.command for e in s.character.log[n:]]
    got = questions, len(on(s)) - was, new, len(new), m - mana(s)
    s.undo()
    settle()
    return got + (len(on(s)) - was, m - mana(s))


@S.case("asks", "Mage Armor (a touched creature) asks once; yes = the status and the cost, no = only the cost; one record each",
        ((1, 1, 1, ["cast_spell"]), (1, 0, 1, ["cast_spell"])))
def _():
    out = []
    for answer in (True, False):
        s, w, _p = hero("asks%s" % answer)
        p = page(w)
        w.answer_self = answer
        m, n, asked = mana(s), len(s.character.log), len(w.messages)
        p.cast(MAGE)
        settle()
        want = w.tr("cast.self_ask", name=next(x.name for x in s.character.spells if x.spid == MAGE))
        out.append((w.messages[asked:].count(want), len(on(s)), m - mana(s), [e.command for e in s.character.log[n:]]))
    return tuple(out)


@S.case("debuff", "Doom is on an enemy: no question, no status on the caster", (0, 0))
def _():
    s, w, _p = hero("debuff")
    spid = learn(s, "doom")
    p = page(w)
    n = len(w.messages)
    p.cast(spid)
    settle()
    return sum("?" in t for t in w.messages[n:]), len(on(s))


@S.case("refused", "not enough mana: the cast is refused, nothing is asked and nothing starts", (0, 0, 0))
def _():
    s, w, _p = hero("refused")
    s.dispatch("set_value", resource="mana", value=0)
    p = page(w)
    n, k = len(w.messages), len(s.character.log)
    p.cast(MAGE)
    settle()
    return sum("?" in t for t in w.messages[n:]), len(on(s)), len(s.character.log) - k


@S.case("again", "a cast while the effect runs: paid, the rounds are full again, one status, no warning", (2, 1, True))
def _():
    s, w, _p = hero("again")
    p, m = page(w), mana(s)
    p.cast(MAGE)
    p.cast(MAGE)
    settle()
    return m - mana(s), len(on(s)), not any(w.tr("warning.spell_status_not_started") in t for t in w.messages)


@S.case("own-only", "a spell learned by its name alone: the card of the catalog says whom it reaches: Shield (you), Mage Armor "
        "(a touched creature); an unknown one can go to anybody", (True, False, False))
def _():
    from wp.model.character import Spell
    from wp.model.spell_blocks import own_only
    return tuple(own_only(Spell(spid="x", name=n)) for n in (SPELLS["shield"]["name"], SPELLS[MAGE]["name"], "Nothing"))


@S.case("quick", "a cell of the quick panel and an old quick button ask the same question; no = only the cost",
        ((True, 0), (True, 0), (True, 1)))
def _():
    s, w, p = hero("quick")
    put(p, 0, "spell", MAGE)
    out = []
    for answer, press in ((False, lambda: click(p, 0)),
                          (False, lambda: s.run_quick({"id": "q", "action": {"command": "cast_spell", "params": {"spid": MAGE}}})),
                          (True, lambda: s.run_quick({"id": "q", "action": {"command": "cast_spell", "params": {"spid": MAGE}}}))):
        w.answer_self, m = answer, mana(s)
        press()
        settle()
        out.append((mana(s) < m, len(on(s))))
    return tuple(out)


# ------------------------------------------------------------------ the Spells tab
@S.case("tab", "the row of a spell with a buff names its status; the line under the table shows the status with its effect "
        "(Mage Armor: AC +4); Doom (only a debuff) keeps the button Statuses", (True, True, True, True))
def _():
    s, w, _p = hero("tab", size=(1920, 1080))
    spid = learn(s, "doom")
    p = page(w)
    p.select(next(i for i, r in enumerate(p.rows) if r[0] == MAGE))
    settle()
    name = s.view("sheet") and next(e["name"] for e in SPELLS[MAGE]["status_block"])

    def words(rid):
        i = next(i for i, r in enumerate(p.rows) if r[0] == rid)
        box = p.table.cellWidget(i, 1)
        return [b.text() for b in box.findChildren(type(p.buttons["cast"]))]
    w.grab().save(os.path.join(SHOTS, "spells_status_dark.png"))
    line = p.details.text().splitlines()[0]
    return w.tr("tabs_page.spells.status_named", name=name) in words(MAGE), w.tr("tabs_page.spells.status") in words(spid), \
        name in line, "4" in line


# ------------------------------------------------------------------ + Status
def _open(tag, key="", text="", page_="spells"):
    from wp.ui.status_add import open_status_add
    s, w, _p = hero(tag)
    d = open_status_add(w, page_)
    d.search.setText(text)
    if key:
        assert d.choose(key), key
    settle()
    return s, w, d


@S.case("own-first", "+ Status > Spells begins with the statuses of the spells the character knows, with their effects in the "
        "line under the list", (True, True, True))
def _():
    s, w, d = _open("own", "known:%s:0" % MAGE)
    know = sum(1 for r in d.rows if r[0].startswith("known:"))
    w.resize(1366, 768)
    d.show()
    settle()
    d.grab().save(os.path.join(SHOTS, "status_add_spell_dark.png"))
    return know > 0 and all(r[0].startswith("known:") for r in d.rows[:know]), "4" in d.about.text(), \
        not d.cast.isHidden() and d.ok.text() == w.tr("status_add.only_effect")


@S.case("dialog-cast", "Mage Armor in + Status: Cast = its cost and the effect in one record, no question; Effect only = the "
        "same effect, no cost", ((1, 1, ["cast_spell"], 0), (0, 1, ["spell_status"], 0)))
def _():
    out = []
    for i, press in enumerate(("cast", "ok")):
        s, w, d = _open("dlg%d" % i, "known:%s:0" % MAGE)
        m, n, k = mana(s), len(s.character.log), len(w.messages)
        getattr(d, press).click()
        settle()
        out.append((m - mana(s), len(on(s)), [e.command for e in s.character.log[n:]],
                    sum("?" in t for t in w.messages[k:])))
    return tuple(out)


@S.case("dialog-unknown", "a spell of the catalog the character does not know: the hover warns, Cast pays by its circle (Shield: "
        "circle 1 = 1 mana) and starts the effect; one undo; Haste (5 mana, over the mana level) is refused in the dialog", (True, 1, 1, (0, 0), True, 0))
def _():
    s, w, d = _open("unknown", "spellcat_shield_0", "%s" % SPELLS["shield"]["name"])
    s.dispatch("set_value", resource="mana", value=9)
    warned = w.tr("status_add.not_known") in d.cast.toolTip()
    m = mana(s)
    d.cast.click()
    settle()
    got = warned, m - mana(s), len(on(s))
    s.undo()
    settle()
    back = m - mana(s), len(on(s))
    from wp.ui.status_add import open_status_add
    d = open_status_add(w, "spells")
    d.search.setText("haste")
    d.choose("spellcat_haste_0")
    d.cast.click()
    settle()
    return got + (back, bool(d.message.text()), len(on(s)))


@S.case("dialog-end", "the end picked in the field goes to the status of the cast: 5 rounds", 5)
def _():
    s, w, d = _open("end", "known:%s:0" % MAGE)
    d.end.set_value("5")
    d.cast.click()
    settle()
    return next(x.remaining for x in s.character.statuses if x.source == "spell:" + MAGE)


@S.case("dialog-basic", "a basic condition is not a spell: one button Start", (True, True))
def _():
    s, w, d = _open("basic", page_="basic")
    d.choose(d.rows[0][0])
    return d.cast.isHidden(), d.ok.text() == w.tr("status_end.start")


@S.case("closed", "a dialog closed after the main window (its size is remembered then) breaks nothing", True)
def _():
    s, w, d = _open("closed", "known:%s:0" % MAGE)
    d.show()
    settle()
    w.close()
    d.resize(d.width() + 40, d.height() + 40)
    d.close()
    settle()
    return s.character is None


sys.exit(S.run())
