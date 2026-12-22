"""The attack list of the combat tab (package 58, P6: GP27, GP62; UI_WISHES "Classic screen v2" the attack list).

One row per attack record (wp/app/attack_rows.py): the weapon button "<name> +N" (a click = use_attack: the quick
weapon button of package 34 stays; the unarmed attack is "Bezoruzhnyj +N"), the damage ("uron 1d8+3"; extra dice of
the weapon shown, never rolled), the critical range / multiplier ("krit ot 19, x2") and the type (blizhnij /
dal'nij / metatel'nyj). One row per maneuver: its name, the numbers with each matching weapon (to-hit, damage, CMB)
and its price. Every hover names the parts of its number and their SOURCES (D-SRC): BAB, the ability, size,
qualification, pain, the iterative penalty and each typed bonus with the records that give it. The program rolls no
dice (DESIGN.md 2). An attack that is not available (its weapon not in the hands) is shown greyed with the reason.
"""
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import attack_rows as ar
from wp.app.attack_words import FIXED, line_label
from wp.app import icons as ic
from wp.app import quick_more as qm
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import icons as ui_icons
from wp.ui import roll_copy as rc
from wp.ui import tab_logic as tl
from wp.ui.flow_layout import FlowLayout
from wp.ui.form_dialog import open_form

NL = "\n"
def signed(n):
    return num.signed(int(n))


def source_text(tr, s):
    """A source name: a record name as it is, an i18n key "source.<id>" in words (the id when no text)."""
    head, _dot, rest = s.partition(".")
    return tl.label(tr, s, rest) if head == "source" and rest else s


def lines_tip(tr, title, total, lines):
    out = [tr("attack.tip.total", what=title, total=signed(total))]
    for label, value, sources in lines:
        if not value and not (label in FIXED or ":" in label):
            continue                          # a typed bonus of 0 says nothing; BAB / the ability / size always shown
        who = (" (" + ", ".join(source_text(tr, s) for s in sources) + ")") if sources else ""
        out.append(tr("attack.tip.line", label=line_label(tr, label), value=signed(value), sources=who))
    return NL.join(out)


def damage_text(tr, r):
    base = (r["dice"] + (signed(r["damage"]) if r["damage"] else "")) if r["dice"] else signed(r["damage"])
    return tr("attack.damage", text=base + types_text(tr, r["types"]) + parts_text(tr, r["parts"]))


def type_name(tr, t):
    """The damage type as a word after a number: "1d6 ogon'", "1d8 rubyashchee"."""
    return tl.label(tr, "attack.part." + t, tr("damage_type." + t))


def types_text(tr, types):
    return " " + "/".join(type_name(tr, t) for t in types) if types else ""


def part_text(tr, part):
    """One more part of the damage (package 73): "1d6+1 ogon'"."""
    dice, flat, dtype, note, _source = part
    number = dice + (signed(flat) if flat else "") if dice else num.plain(flat)
    return " ".join(x for x in (number, type_name(tr, dtype) if dtype else "", note) if x)


def parts_text(tr, parts):
    return "".join(" + " + part_text(tr, p) for p in parts)


def parts_tip(tr, r):
    """Where every part comes from."""
    return [tr("attack.tip.part", part=part_text(tr, p), source=source_text(tr, p[-1])) for p in r["parts"]]


def dice_note(tr, r):
    """Package 59 (P8, Q421): which dice column the damage shows (RULES/weapons.md: the card has small and medium
    only; a large character sees the medium column)."""
    size = r.get("size") or "medium"
    if size == "large":
        return tr("attack.dice_large")
    return tr("attack.dice_note", size=tl.label(tr, "choice.size." + size, size))


def hit_tip(tr, r):
    """To hit with every bonus and penalty by name (the hover of the button; the radial menu shows it too)."""
    tip = lines_tip(tr, tr("attack.what.hit"), r["to_hit"], r["hit_lines"])
    if r.get("unqualified"):           # package 78
        tip = tr("attack.tip.unqualified") + NL + tip
    if not r["available"]:
        tip = tr("attack.missing", items=", ".join(r["missing"]) or "?") + NL + tip
    for key, n in zip(("attack.cost_actions", "attack.cost_reactions"), r["cost"]):      # package 77
        tip += NL + tr(key, n=n) if n else ""
    return tip


def damage_tip(tr, r):
    return (lines_tip(tr, tr("attack.what.damage"), r["damage"], r["damage_lines"]) + NL + dice_note(tr, r)
            + "".join(NL + x for x in parts_tip(tr, r)))


def crit_text(tr, r):
    return tr("attack.crit", range=r["crit_range"], mult=r["crit_mult"])


def attack_name(tr, r):
    name = r["name"] or tr("attack.unarmed")
    return tr("attack.way", name=name, way=r["way"]) if r.get("way") else name     # package 78: the way of use


class AttackList(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block = block
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.side = QWidget()              # package 79b F: the number of the next attack; the block puts it beside
        self.series = QVBoxLayout(self.side)     # the list, outside its scroll: all of it is always seen
        self.series.setContentsMargins(0, 0, 0, 0)
        self.series.setSpacing(1)
        self.series_buttons = []
        self.rows, self.widgets = (), {}

    def _clear(self):
        while self.box.count():
            item = self.box.takeAt(0)
            lay = item.layout()
            if lay is not None:
                while lay.count():
                    w = lay.takeAt(0).widget()
                    if w is not None:
                        w.hide()
                        w.setParent(None)
                        w.deleteLater()
            elif item.widget() is not None:
                item.widget().hide()
                item.widget().setParent(None)
                item.widget().deleteLater()

    def height_of(self, n, width):
        """The height of the first n rows at this width (package 80)."""
        lines = [self.box.itemAt(i).layout() for i in range(min(n, self.box.count()))]
        high = sum(x.heightForWidth(width) if x.hasHeightForWidth() else x.sizeHint().height() for x in lines if x)
        return high + max(0, self.box.spacing()) * max(0, len(lines) - 1)

    def show_rows(self, tr, session):
        self._clear()
        self.rows = ar.rows(session) if session is not None else ()
        self.widgets = {}
        for r in self.rows:
            line = FlowLayout()            # package 67: a long attack wraps, its button is never cut
            self.box.addLayout(line)       # before its widgets: they count in the height at once (package 76)
            if r["kind"] in ("attack", "off"):
                ws = self._attack(tr, r, line)
            else:
                ws = self._maneuver(tr, r, line)
            line.addStretch(1)
            self.widgets[(r["kind"], r["id"])] = ws
        self._show_series(tr, session)

    def _show_series(self, tr, session):
        """A button a penalty of the rule, the present one lit; a press sets the series by hand (undo, journal)."""
        while self.series.count():
            w = self.series.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self.series_buttons = []
        if not self.rows or session is None or session.character is None:
            return
        values, now = ar.series(session)
        for i, value in enumerate(values):
            b = cp.kind(QPushButton(signed(value) if value else "+0"), "segment")
            b.setCheckable(True)
            b.setChecked(i == now)
            b.setToolTip(tr("attack.series_tip"))
            b.clicked.connect(lambda _=False, n=i: self.block.run("set_iterative_count", n=n))
            self.series.addWidget(b)
            b.show()                       # counted in the height at once, not after the event loop
            self.series_buttons.append(b)
        self.series.addStretch(1)

    def _attack(self, tr, r, line):
        b = QPushButton(tr("attack.button", name=attack_name(tr, r), hit=signed(r["to_hit"])))
        b.setObjectName("small")
        b.clicked.connect(lambda _=False, rid=r["id"]: rc.press_attack(self.block.win, self.block.run, rid))
        b.setEnabled(r["available"])
        b.setToolTip(hit_tip(tr, r))
        session = self.block.session                      # package 79b D: the picture of the weapon
        toks, side = ui_icons.tokens(self.block.win, session)
        b.setIcon(ui_icons.icon(ic.attack(session, r), toks, side))
        b.setIconSize(ui_icons.size(side))
        dmg = QLabel(damage_text(tr, r))
        dmg.setToolTip(damage_tip(tr, r))
        crit = QLabel(crit_text(tr, r))
        crit.setToolTip(tr("attack.tip.crit", range=r["crit_range"], mult=r["crit_mult"], lucky=r["lucky"],
                           hint=r["crit_hint"]))
        kind = QLabel(tl.label(tr, "attack.type." + r["type"], r["type"]))
        kind.setObjectName("muted")
        out = {"button": b, "damage": dmg, "crit": crit, "type": kind}
        if r["from"]:                      # a natural attack (package 76): who gives it; the editor mode: its numbers there
            out["from"] = QLabel(tr("attack.from", name=r["from"]))
            out["from"].setObjectName("muted")
            out["from"].setToolTip(tr("attack.from_tip"))
            if self.block.session.editor_mode:
                out["edit"] = cp.by_key(QPushButton(tr("attack.edit")), "change")
                out["edit"].setToolTip(tr("attack.edit_tip", name=r["from"]))
                out["edit"].clicked.connect(lambda _=False, form=r["form"], name=r["from"]: open_form(self.block.win, *form, title=name))
        if r["kind"] == "off":             # the second attack of the same press (one action, one attack tag)
            b.setEnabled(False)
            b.setText(tr("attack.off_hand", name=attack_name(tr, r), hit=signed(r["to_hit"])))
        if r["twf"] is not None:
            out["twf"] = cp.kind(QPushButton(tr("attack.twf")), "segment")
            out["twf"].setCheckable(True)
            out["twf"].setChecked(r["twf"])
            out["twf"].setToolTip(tr("attack.twf_tip"))
            out["twf"].clicked.connect(lambda on, rid=r["id"]: self.block.run("set_twf", rid=rid, on=bool(on)))
        if r["kind"] == "attack":          # package 79b E: the copy sign and the right mouse button
            win, rid = self.block.win, r["id"]
            copy = rc.button(win, lambda: rc.copy_attack(win, self.block.run, rid))
            copy.setEnabled(r["available"])
            rc.context(win, b, (("roll.copy", lambda: rc.copy_attack(win, self.block.run, rid)),))
            out = dict([("button", b), ("copy", copy)] + [(k, w) for k, w in out.items() if k != "button"])
        for w in out.values():
            line.addWidget(w)
        return out

    def _maneuver(self, tr, r, line):
        name = QLabel(tr("attack.maneuver", name=r["name"]))
        parts = [tr("attack.maneuver_weapon", name=n or tr("attack.unarmed"), hit=signed(h), dmg=signed(d),
                    cmb=signed(c)) for n, h, d, c in r["weapons"]]
        nums = QLabel("; ".join(parts) or tr("attack.maneuver_none"))
        acts, bal, spirit, *_rest = tuple(r["cost"]) + (0, 0, 0)
        cost = QLabel(tr("attack.maneuver_cost", actions=acts, balance=bal, spirit=spirit))
        cost.setObjectName("muted")
        tip = NL.join([tr("attack.maneuver_tip")] + [tr("maneuver.reason." + x) for x in r["reasons"]])
        for w in (name, nums, cost):
            w.setToolTip(tip)
            w.setEnabled(r["available"])
            line.addWidget(w)
        on = qm.is_favorite(self.block.session, r["id"])      # package 79: the menu "Maneuvers" shows the marked ones
        star = cp.kind(QPushButton("\u2605" if on else "\u2606"), "segment")
        star.setCheckable(True)
        star.setChecked(on)
        star.setToolTip(tr("attack.favorite_tip"))
        star.clicked.connect(lambda state, mid=r["id"]: self.block.run("set_favorite", kind="maneuver", oid=mid,
                                                                        on=bool(state)))
        line.addWidget(star)
        win, mid = self.block.win, r["id"]
        copy = rc.button(win, lambda: rc.copy_maneuver(win, mid))
        copy.setEnabled(bool(r["rows"]))
        line.addWidget(copy)
        for w in (name, nums):
            rc.context(win, w, (("roll.copy", lambda: rc.copy_maneuver(win, mid)),
                                ("roll.copy_cmb", lambda: rc.copy_maneuver(win, mid, cmb=True))))
        return {"name": name, "numbers": nums, "cost": cost, "star": star, "copy": copy}
