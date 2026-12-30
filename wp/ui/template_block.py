"""A family and an order in the window (package 87C S; RULES/creation.md "Templates"): the block of the step "Basics", the free
choices on top of the step "Training" and the card of the class tab. One code for the creation and for the played character: `do`
is what a change calls."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QComboBox, QGridLayout, QLineEdit, QVBoxLayout, QWidget

from wp.app import template_data as td
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import popups
from wp.ui import tab_logic as tl


def combo(rows, value, on, focus, empty=None):
    """A list of ((id, words), ...); on(id) runs on the next event: it may rebuild the page."""
    box = popups.Combo()
    if empty is not None:
        box.addItem(empty, "")
    for key, words in rows:
        box.addItem(words, key)
    box.setCurrentIndex(max(0, box.findData(value)))
    box.setProperty(cw.FOCUS, focus)
    box.setMinimumContentsLength(1)
    box.setSizeAdjustPolicy(QComboBox.AdjustToContents)
    box.activated.connect(lambda _=0: QTimer.singleShot(0, box, lambda: on(box.currentData())))
    return box


def facts(tr, entry, tier, played=False):
    """The lines beside a tier: the scores, what it counts by itself, its buttons, what is only a text."""
    got, out = td.preview(entry, tier), []
    if got["scores"]:
        out.append(tr("template.scores", list=", ".join("%s %d" % (tr("stat." + k), n) for k, n in got["scores"].items())))
    if got["skills"]:
        out.append(tr("template.skills", list=", ".join("%s (%s)" % (tl.skill_name(tr, k), tr("tier." + t).lower()) for k, t in got["skills"])))
    for key in ("counts", "buttons", "texts"):
        if got[key]:
            out.append(tr("template." + key, list=", ".join(got[key])))
    if got["asks"] and not played:         # the played character has them as rows of their own
        out.append(tr("template.asks", list=", ".join(got["asks"])))
    return out


def price(tr, n):
    return tr("template.price", n=num.signed(n) if n else "0")


# ------------------------------------------------------------------ the step "Basics"
def basics(page):
    """The block under the scores; None = the rule set has no templates and none is chosen."""
    tr, s = page.tr, page.session
    chosen = page.win.draft.get("templates", {})
    if not td.entries(s):
        lost = [p for p in chosen.values() if p.get("id")]
        if not lost:
            return None
        box, lay = cw.frame(tr("template.title"))
        lay.addWidget(cw.label(tr("template.not_here"), "warning"))
        return box
    box, lay = cw.frame(tr("template.title"))
    lay.addWidget(cw.label(tr("template.hint"), "muted"))
    for group in td.GROUPS:
        rows = td.entries(s, group)
        pick = chosen.get(group) or {}
        entry = next((e for e in rows if e["id"] == pick.get("id")), None)
        grid = QGridLayout()
        grid.addWidget(cw.label(tr("template.group." + group)), 0, 0)
        grid.addWidget(combo([(e["id"], e["name"]) for e in rows], pick.get("id", ""),
                             lambda tid, g=group, r=rows: page.session.set_template(g, tid, _first(r, tid)),
                             "template_" + group, tr("template.none_of")), 0, 1)
        if entry is not None:
            grid.addWidget(cw.label(tr("template.tier")), 1, 0)
            grid.addWidget(combo([(t["id"], "%s (%s)" % (t["name"], price(tr, int(t.get("experience", 0))))) for t in td.tiers(entry)],
                                 pick.get("tier", ""), lambda t, g=group, e=entry: page.session.set_template(g, e["id"], t),
                                 "tier_" + group), 1, 1)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        if entry is not None:
            for text in facts(tr, entry, pick.get("tier", "")):
                lay.addWidget(cw.label(text))
            words = cw.label(short(entry.get("text", "")), "muted")
            words.setToolTip(full_text(entry, pick.get("tier", "")))
            lay.addWidget(words)
    lay.addWidget(cw.label(tr("template.experience", n=num.signed(td.experience(s)) if td.experience(s) else "0"), "value"))
    return box


def _first(rows, tid):
    entry = next((e for e in rows if e["id"] == tid), None)
    return td.tiers(entry)[0]["id"] if entry else ""


SHORT = 220                            # letters


def short(text, most=SHORT):
    line = str(text).replace("\n", " ").strip()
    return line if len(line) <= most else line[:most].rsplit(" ", 1)[0] + " ..."


def full_text(entry, tier):
    return "\n".join(x for x in [entry.get("text", "")] + ["%s. %s" % t for t in td.texts(entry, tier) if t[1]] if x)


# ------------------------------------------------------------------ the free choices
def own_group(win, after):
    """The form of an own weapon group; it goes to the own catalog and then stands in the lists."""
    from wp.ui.create_dialog import open_view
    dlg = open_view(win, "group")
    if dlg is not None:
        dlg.finished.connect(lambda _r: QTimer.singleShot(0, dlg, after))
    return dlg


def choices(tr, session, do, locked=False, own=None):
    """The block "Free from the template": a row per choice; None = the templates ask nothing. do(tid, key, value, label);
    locked: a choice that was made stands as words (the played character without the editor mode)."""
    rows = td.asks(session)
    if not rows:
        return None
    left = sum(1 for r in rows if not r["value"])
    box, lay = cw.frame(tr("template.free", n=left) if left else tr("template.free_done"))
    for r in rows:
        name = cw.label("%s: %s" % (r["template"], r["name"]))
        lay.addWidget(name)
        if not r["value"]:
            lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr("creation.open_choice")), "warning"))
        if locked and r["value"]:
            lay.addWidget(cw.label(r["text"], "value"))
            continue
        lay.addWidget(_choice(tr, r, do))
        if r.get("needs"):                 # the conditions of a feat: a warning, never a refusal
            lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr("template.feat_needs", text=r["needs"])), "warning"))
        if r["kind"] == td.GROUP and own is not None:
            lay.addWidget(cw.flow(cw.button(tr("template.own_group"), own, focus="own_%s_%s" % (r["tid"], r["key"]), tip=tr("template.own_group_tip"))))
    return box


def _choice(tr, r, do):
    focus = "ask_%s_%s" % (r["tid"], r["key"])
    send = lambda value, label="": do(r["tid"], r["key"], value, label)
    if r["kind"] in td.LISTS:
        return combo(r["options"], r["value"], send, focus, tr("creation.choose"))
    if r["kind"] == td.FEAT:
        own = r["value"] == td.own_feat(r["tid"], r["key"])
        lines = combo(r["options"], "" if own else r["value"], send, focus, tr("creation.choose"))
        return _row(lines, _field(r["label"] if own else "", tr("template.own_feat"), focus + "_name",
                                  lambda text: send(td.own_feat(r["tid"], r["key"]) if text else "", text)))
    kept = {"family": r["family"] or (r["families"][0][0] if r["families"] else "")}
    name = _field(r["sub"], tr("template.skill_name"), focus + "_name",
                  lambda text: send("%s:%s" % (kept["family"], text) if text else ""))

    def family(fid):
        kept["family"] = fid
        if name.text().strip():
            send("%s:%s" % (fid, name.text().strip()))
    if len(r["families"]) == 1:
        return _row(cw.label(r["families"][0][1], "muted", False), name)
    return _row(combo(r["families"], kept["family"], family, focus), name)


def _field(text, hint, focus, on):
    field = QLineEdit(text)
    field.setPlaceholderText(hint)
    field.setToolTip(hint)
    field.setProperty(cw.FOCUS, focus)

    def left():
        said = field.text().strip()
        if said != text:
            QTimer.singleShot(0, field, lambda: on(said))
    field.editingFinished.connect(left)
    return field


def _row(*widgets):
    box = QWidget()
    grid = QGridLayout(box)
    grid.setContentsMargins(0, 0, 0, 0)
    for i, w in enumerate(widgets):
        grid.addWidget(w, 0, i)
    grid.setColumnStretch(len(widgets) - 1, 1)
    return box


# ------------------------------------------------------------------ the card of the class tab
class TemplateCard(QWidget):
    """The family and the order of the played character: words, abilities, open choices; the editor mode adds, changes, removes."""

    def __init__(self, page):
        super().__init__()
        self.page, self.key = page, None
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)

    def show_data(self, tr, s):
        ch = s.character
        key = (ch.templates, s.editor_mode, ch.mechanics.mid, ch.weapons, ch.skills, s.setting("language"))
        if key == self.key:
            return
        self.key = key
        cw.clear(self.box)
        mine = [t for t in ch.templates if t.group]
        can = s.editor_mode and td.entries(s)
        self.setVisible(bool(mine or can or td.asks(s)))           # package 88: a class ability has free choices too
        for t in mine:
            box, lay = cw.frame(tr("template.card", name=t.name, tier=t.tier_name))
            words = cw.label(short(t.text), "muted")
            words.setToolTip(t.text)
            lay.addWidget(words)
            entry = next((e for e in td.entries(s) if e["id"] == t.tid), None)      # its tiers are changed only under its rules
            words_of = entry or td.any_entry(s, t.tid)
            for text in facts(tr, words_of, t.tier, played=True) if words_of else ():
                lay.addWidget(cw.label(text))
            if s.editor_mode:
                row = [cw.button(tr("template.drop"), lambda x=t.tid: self.page.run("drop_template", tid=x), focus="drop_" + t.tid)]
                if entry:
                    row.insert(0, combo([(x["id"], x["name"]) for x in td.tiers(entry)], t.tier,
                                        lambda tier, x=t.tid: self.take(x, tier), "tier_" + t.tid))
                lay.addWidget(cw.flow(*row))
            self.box.addWidget(box)
        free = choices(tr, s, self.choose, locked=not s.editor_mode,
                       own=lambda: own_group(self.page.block.win, self.again))
        if free is not None:
            self.box.addWidget(free)
        if can:
            missing = [g for g in td.GROUPS if not any(t.group == g for t in mine)]
            for group in missing:
                rows = td.entries(s, group)
                self.box.addWidget(_row(cw.label(tr("template.group." + group), "", False),
                                        combo([(e["id"], e["name"]) for e in rows], "", lambda tid, r=rows: tid and self.take(tid, _first(r, tid)),
                                              "add_" + group, tr("template.none_of"))))

    def again(self):
        self.key = None
        self.show_data(self.page._tr, self.page.session)

    def take(self, tid, tier):
        params = td.take_params(self.page.session, tid, tier)
        return self.page.run("take_template", **params) if params else None

    def choose(self, tid, key, value, label=""):
        s = self.page.session
        self.key = None                        # a refused choice shows the old one again
        return self.page.run("choose_template", **td.choice_params(s, s.character, tid, key, value, label))
