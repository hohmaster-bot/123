"""Package 56 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0).
- the status window (Character > "\u041e\u043a\u043d\u043e \u0441\u0442\u0430\u0442\u0443\u0441\u043e\u0432..."): the source switcher; the catalog source: "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"
  applied (rounds 0 = its own 6): on, 6 rounds, the hover names the source, the rounds and the effects; the dark
  screenshots of two sources (status_window_catalog_dark.png, status_window_class_dark.png);
- the Class tab: an own on / off ability "\u0429\u0438\u0442 \u0432\u0435\u0440\u044b": "\u0412\u043a\u043b / \u0432\u044b\u043a\u043b" switches its status, the window (source \u041a\u043b\u0430\u0441\u0441)
  shows the same record on; ended in the window, the Class tab shows it off;
- "\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043a\u0430\u043a \u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a...": the own source "\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438" appears in the switcher with the status;
- an asked aftermath: the reminder names both statuses and the button "\u0412\u043a\u043b\u044e\u0447\u0438\u0442\u044c \u0423\u0442\u043e\u043c\u043b\u0451\u043d";
- the Spells tab (Klementin, level 1): Haste from the catalog has the row button "\u0421\u0442\u0430\u0442\u0443\u0441\u044b"; "\u041d\u0430 \u0441\u0435\u0431\u044f" = 1 round
  (caster level 1); the hover lists "\u0421\u0442\u0430\u0442\u0443\u0441: \u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435"; Entangle "\u041f\u0440\u043e\u0441\u0442\u043e \u0442\u0430\u0439\u043c\u0435\u0440" = 10 x 1 = 10 rounds, kind timer;
  "\u041a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435" copies the text with the statuses.
Run: python Wp_claude/tests/ui/test_p56.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p56: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p56")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p56_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
RAGE = "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"
TIRED = "\u0423\u0442\u043e\u043c\u043b\u0451\u043d"
HASTE = "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435"
ENTANGLED = "\u0417\u0430\u043f\u0443\u0442\u0430\u043d"
SHIELD = "\u0429\u0438\u0442 \u0432\u0435\u0440\u044b"
ALLIES = "\u0421\u043e\u044e\u0437\u043d\u0438\u043a\u0438"


def klementin(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    QAPP.processEvents()
    return s, w


def window(w):
    w.actions["statuses"].trigger()
    QAPP.processEvents()
    return w.page_windows["statuses"]


def row_of(page, name):
    return [r.name for r in page.shown].index(name)


def shot(pw, name):
    pw.resize(1000, 520)
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    return bool(pw.grab().save(os.path.join(SHOTS, name), "PNG"))


def _apply():
    s, w = klementin("apply")
    w.choose_theme("dark")
    pw = window(w)
    p = pw.page
    sources = [p.source.itemData(i) for i in range(p.source.count())]
    p.set_source("catalog")
    QAPP.processEvents()
    i = row_of(p, RAGE)
    p.select(i)
    w.answer_int = 0                       # 0 = its own duration (6 rounds)
    p.press("apply")
    QAPP.processEvents()
    st = next(x for x in s.character.statuses if x.name == RAGE)
    i = row_of(p, RAGE)
    tip = p.table.item(i, 0).toolTip()
    ok = shot(pw, "status_window_catalog_dark.png")
    pw.close()
    w.close()
    return (sources[:2], "catalog" in sources and "spell_catalog" in sources, st.active, st.remaining,
            "\u0418\u0441\u0442\u043e\u0447\u043d\u0438\u043a:" in tip, "stat:str +4" in tip,
            "\u043f\u043e\u0441\u043b\u0435 \u043e\u043a\u043e\u043d\u0447\u0430\u043d\u0438\u044f".lower() in tip.lower(), ok)


S.case("apply", "the switcher (active now, all ... catalog, spell catalog); the rage applied: on, 6 rounds; the hover: "
       "source, effects, aftermath; the dark screenshot", (["active", "all"], True, True, 6, True, True, True, True))(
    _apply)


def _class_toggle():
    s, w = klementin("toggle")
    w.choose_theme("dark")
    s.dispatch("add_own_ability", title=SHIELD, mode="toggle")
    w.blocks["tabs"].select("class")
    QAPP.processEvents()
    cp = w.blocks["tabs"].pages["class"]
    cp.select([r[0] for r in cp.rows].index(s.character.feats[-1].fid))
    cp.act("toggle")
    QAPP.processEvents()
    on_class = next(x for x in s.character.statuses if x.name == SHIELD).active
    pw = window(w)
    p = pw.page
    p.set_source("ability")            # package 72: the player's own ability is the kind "Abilities"
    QAPP.processEvents()
    i = row_of(p, SHIELD)
    in_window = p.shown[i].active
    ok = shot(pw, "status_window_class_dark.png")
    p.select(i)
    p.press("end")
    QAPP.processEvents()
    off = next(x for x in s.character.statuses if x.name == SHIELD).active
    mode = cp.table.item([r[0] for r in cp.rows].index(s.character.feats[-1].fid), 1).text()
    w.answer_text = ALLIES
    p.select(row_of(p, SHIELD))
    p.press("save")
    QAPP.processEvents()
    group = p.current_source(), [r.name for r in p.shown]
    pw.close()
    w.close()
    return on_class, in_window, off, mode.endswith("\u0432\u044b\u043a\u043b"), group, ok


S.case("class-toggle", "one state, two places: on in the Class tab = on in the window (source Abilities, package 72); ended in the "
       "window = off in the Class tab; saved to the own source 'Soyuzniki'; the dark screenshot",
       (True, True, False, True, ("group:" + ALLIES, [SHIELD]), True))(_class_toggle)


def _ask_note():
    s, w = klementin("ask")
    s.dispatch("apply_status", entry=dict(STATUSES["rage_example"], aftermath_ask=True))
    sid = next(x for x in s.character.statuses if x.name == RAGE).sid
    s.dispatch("tick")                 # package 57 (Q404): 1 round ran, the fatigue 2 rounds (0 rounds: none)
    s.dispatch("remove_status", sid=sid)
    QAPP.processEvents()
    rb = w.blocks["reminders"] if "reminders" in w.blocks else None
    if rb is None:
        rb = next(b for b in w.blocks.values() if type(b).__name__ == "RemindersBlock")
    rb.refresh(s)
    QAPP.processEvents()
    nid = s.character.trigger_notes[-1].nid
    widgets = rb.trigger_rows[nid]
    text, button = widgets["text"].text(), widgets["action"].text()
    widgets["action"].click()
    QAPP.processEvents()
    tired = next(x for x in s.character.statuses if x.name == TIRED).active
    w.close()
    return RAGE in text and TIRED in text, TIRED in button, tired


S.case("ask-note", "an asked aftermath: the reminder names both statuses, the button names Utomlyon; pressed: on",
       (True, True, True))(_ask_note)


def _spells():
    s, w = klementin("spells")
    for sid in ("haste", "entangle"):
        s.dispatch("catalog_add", kind="spells", entry=SPELLS[sid])
    w.blocks["tabs"].select("spells")
    QAPP.processEvents()
    p = w.blocks["tabs"].pages["spells"]
    haste = next(x for x in s.character.spells if x.name == "Haste").spid
    ent = next(x for x in s.character.spells if x.name == "Entangle").spid
    rows = [r[0] for r in p.rows]
    has_button = "status" in p.row_keys[haste]
    tip = p.table.item(rows.index(haste), 0).toolTip()
    p.select(rows.index(haste))
    menu = p.act("status")
    texts = [a.text() for a in menu.actions()]
    menu.actions()[0].trigger()
    QAPP.processEvents()
    h = next(x for x in s.character.statuses if x.name == HASTE)
    rows = [r[0] for r in p.rows]
    p.select(rows.index(ent))
    menu = p.act("status")
    ent_texts = [a.text() for a in menu.actions()]
    menu.actions()[0].trigger()
    QAPP.processEvents()
    e = next(x for x in s.character.statuses if x.name == ENTANGLED)
    rows = [r[0] for r in p.rows]
    p.select(rows.index(haste))
    copied = p.act("copy")
    w.close()
    return (has_button, "\u0421\u0442\u0430\u0442\u0443\u0441: " + HASTE in tip, len(texts), (h.remaining, h.kind),
            len(ent_texts), (e.remaining, e.kind), "Haste" in copied and HASTE in copied)


S.case("spells", "Haste: the row button, the hover 'Status: Uskorenie'; menu 'On myself' + 'Timer only'; on myself = "
       "1 round (level 1); Entangle: only 'Timer only' = 10 rounds, a timer; the copy has the statuses",
       (True, True, 2, (1, "buff"), 1, (10, "timer"), True))(_spells)

if __name__ == "__main__":
    sys.exit(S.run())
