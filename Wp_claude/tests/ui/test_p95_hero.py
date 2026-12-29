"""Package 95.5: the pages of the group "Hero" as rows: an ability in ONE place, its text folded, only the buttons it has. ASCII only.
Run: python Wp_claude/tests/ui/test_p95_hero.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import ui_data  # noqa: E402

S = Suite("test_p95_hero")
KEPT = []
PAGES = ("class", "race", "feats", "injuries", "drives", "narrative")


def hero(tab, editor=False):
    """The ranger, a race pack, one feat of the catalog, an own ability, a quest, a quirk, a light injury, a drive."""
    if not KEPT:
        s, w = nsk.window("full_ranger")
        assert s.dispatch("pack_add", **ui_data.take_params(s, "packs", "azana")).ok
        feat = next(e for e in ui_data.catalog_all(s, "feats") if not e.get("choice") and not e.get("choice_kind") and not e.get("needs"))
        s.character = replace(s.character, training=5000, trauma=500)
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "feats", feat["id"])).ok
        for name, params in (("add_own_ability", {"title": "Mine", "mode": "permanent"}), ("add_note", {"kind": "quest", "name": "Q", "text": "find it"}),
                             ("add_note", {"kind": "quirk", "name": "K", "text": "odd"}), ("add_injury", {"severity": "light"}), ("add_drive", {"name": "D"})):
            assert s.dispatch(name, **params).ok, name
        KEPT.extend((s, w, s.character, feat))
    s, w, start, feat = KEPT
    s.character = start
    s.set_editor_mode(editor)
    if w.expanded:
        w.expand_block(None)
    p = w.blocks["tabs"].tab_page(tab)
    if hasattr(p, "unfolded"):
        p.unfolded.clear()
    w.blocks["tabs"].select(tab)
    w.character_changed()
    nsk.settle(2)
    return s, w, w.blocks["tabs"].pages[tab], feat


@S.case("place", "every ability stands in exactly one of Class, Race, Feats", ([], True, True, True))
def _():
    seen = {}
    for t in PAGES[:3]:
        s, _w, p, feat = hero(t)
        for f in s.character.feats:
            if f.fid in p.kept:
                seen.setdefault(f.fid, []).append(t)
    odd = [f.fid for f in s.character.feats if len(seen.get(f.fid, ())) != 1]
    return odd, seen["dynamo"] == ["race"], seen[feat["id"]] == ["feats"], any(v == ["class"] for v in seen.values())


@S.case("fold", "the text is folded; a press unfolds it with the buttons, another one folds it", (False, True, True, False))
def _():
    _s, _w, p, _feat = hero("race")
    first = "text" in p.kept["dynamo"]
    p.kept["dynamo"]["name"].click()
    now = "text" in p.kept["dynamo"], "effects" in p.kept["dynamo"]
    p.kept["dynamo"]["name"].click()
    return (first,) + now + ("text" in p.kept["dynamo"],)


@S.case("own", "an own ability stands apart in Class and is edited there", (True, True))
def _():
    s, w, p, _feat = hero("class")
    own = next(f.fid for f in s.character.feats if (f.title or f.fid) == "Mine")
    p.kept[own]["name"].click()
    p.kept[own]["own_edit"].click()
    nsk.settle(1)
    dlg = w.form_dialog
    dlg.reject()
    return "own_edit" in p.kept[own], dlg is not None


@S.case("editor", "Edit and Remove only in the editor mode; Remove takes this ability away", (False, True, False))
def _():
    s, _w, p, feat = hero("feats")
    p.kept[feat["id"]]["name"].click()
    plain = "remove_taken" in p.kept[feat["id"]]
    s, _w, p, feat = hero("feats", editor=True)
    p.kept[feat["id"]]["name"].click()
    there = "remove_taken" in p.kept[feat["id"]]
    p.kept[feat["id"]]["remove_taken"].click()
    left = any(f.fid == feat["id"] for f in s.character.feats)
    s.set_editor_mode(False)
    return plain, there, left


@S.case("injuries", "three buttons take an injury; its row heals it; attention is not here", (2, 1, False))
def _():
    s, _w, p, _feat = hero("injuries")
    p.kept["take"]["heavy"].click()
    two = len(s.character.injuries)
    jid = s.character.injuries[0].jid
    p.kept[jid]["name"].click()
    p.kept[jid]["heal"].click()
    return two, len(s.character.injuries), p.downtime.isVisible()


@S.case("words", "an injury the program named itself is said in Russian everywhere: the row 'On the hero', the downtime, the log", ([], True))
def _():
    from wp.app import status_list as sl
    s, w, _p, _feat = hero("downtime")
    s.character = replace(s.character, attention=1)
    w.character_changed()
    nsk.settle(1)
    p = w.blocks["tabs"].pages["downtime"]
    texts = [i.name for i in sl.items(s)] + [p.kept["attention_str_heal"]["text"].full]
    return [t for t in texts if "light" in t], any(w.tr("injury_name.light") == t for t in texts)


@S.case("drives", "a drive: its level at the edge, the quest text and the buttons inside", (True, True))
def _():
    s, w, p, _feat = hero("drives")
    did = s.character.drives[0].did
    level = p.kept[did]["name"].tail == w.tr("ns.life.level", n=s.character.drives[0].level)
    p.kept[did]["name"].click()
    return level, all(k in p.kept[did] for k in ("up", "down", "quest", "text"))


@S.case("notes", "Narrative: the kinds as a strip; a quest is closed, a quirk burned, a text written, a new one added", ("done", "found", True, 2))
def _():
    s, w, p, _feat = hero("narrative")
    p.strip.press("quest")
    nsk.settle(1)
    qid = s.character.quests[0].qid
    p.kept[qid]["name"].click()
    p.kept[qid]["close"].click()
    done = "done" if s.character.quests[0].done else "open"
    p.kept[qid]["write"].click()
    w.card.fields["text"].setText("found")
    w.card.buttons["save"].click()
    text = s.character.quests[0].text
    p.name_edit.setText("Q2")
    p.add_button.click()
    many = len(s.character.quests)
    p.strip.press("quirk")
    nsk.settle(1)
    kid = s.character.quirks[-1].kid
    p.kept[kid]["name"].click()
    p.kept[kid]["close"].click()
    burned = s.character.quirks[-1].burned
    p.strip.press("quest")
    return done, text, burned, many


@S.case("name", "the name of the race is written in the field", "Wolf")
def _():
    s, _w, p, _feat = hero("race")
    p.name.setText("Wolf")
    p.name_button.click()
    return s.character.race_name


@S.case("width", "no page of the hero is wider than its column or takes the whole window by itself", [])
def _():
    out = []
    for t in PAGES:
        _s, w, p, _feat = hero(t)
        for key in list(p.kept)[:3]:
            if isinstance(p.kept[key], dict) and "name" in p.kept[key]:
                p.kept[key]["name"].click()
        nsk.settle(2)
        side = max(w.blocks["tabs"].areas[t].horizontalScrollBar().maximum(), p.area.widget().minimumSizeHint().width() - p.area.viewport().width())
        if side > 0 or w.expanded:
            out.append((t, side, w.expanded))
    return out


@S.case("price", "an injury costs pain: the button says how much, without it it is grey (RULES/injuries.md: 2 / 5 / 12)", (["2", "5", "12"], [True, True, False]))
def _():
    s, w, p, _feat = hero("injuries")
    s.character = replace(s.character, trauma=6)
    w.character_changed()
    nsk.settle(1)
    made = [p.kept["take"][k] for k in ("light", "medium", "heavy")]
    return [b.text().split("\u2212")[-1] for b in made], [b.isEnabled() for b in made]


@S.case("sheet", "95.8: the sheet in four columns without scrolling, the attacks with their damage; a narrow window has the former page", (4, 0, True, True, False))
def _():
    from wp.ui import sheet_page as sp
    from wp.ui.sheet_window import open_sheet
    _s, w, _p, _feat = hero("class")
    d = open_sheet(w)
    d.resize(1300, 720)
    d.show()
    nsk.settle(4)
    lefts = nsk.edges([x.mapTo(d, x.rect().topLeft()).x() for _sid, x in d.rows])
    bar = d.scroll.verticalScrollBar().maximum()
    hit = next(x.row for sid, x in d.rows if sid == "attacks")
    four = d.four
    d.resize(820, 720)
    nsk.settle(3)
    narrow = d.four
    d.close()
    return len(lefts), bar, "d" in hit.value and " \u00b7 " in hit.value and bool(hit.label), four and set(sum(sp.FOUR, ())) == set(sp.ORDER), narrow


if __name__ == "__main__":
    sys.exit(S.run())
