"""The defense line of the combat tab (package 59, P6: the view fields the window never read).

From the combat view: damage reduction (defense.dr), energy resistance per damage type (defense.resist), the percent
modifiers per type (defense.percent), spell resistance (defense.spell_resistance), the state at HP below 0 and death
(negative_state, dead: RULES/resources.md "Pain", "Statuses at hp < 0"), the penalty of the next attack
(next_iterative, while the series has an attack) and the stance (stance: the stance feats and the active one; a
choice = set_active_stance, RULES/combat.md "Stances"). Every part is hidden when it is 0 / none; every hover names
the records that give the number (D-SRC: wp/app/number_tips.record_name). Nothing is computed here.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from wp.app import number_tips as nt
from wp.app import status_window as sw
from wp.ui import popups
from wp.ui import stance_pick
from wp.ui import tab_logic as tl

NL = "\n"


def type_name(tr, t):
    return tl.label(tr, "damage_type." + t, t)


def entry_lines(tr, session, entries):
    out = []
    for e in entries:
        src, value, note, *_rest = tuple(e)
        out.append(tr("defense_row.entry", name=nt.record_name(session, src), value=value,
                      note=(" (" + note + ")") if note else ""))
    return out


class DefenseRow(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block = block
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel()
        self.title.setObjectName("muted")
        lay.addWidget(self.title)
        self.parts = QHBoxLayout()
        lay.addLayout(self.parts)
        self.iterative = QLabel()
        lay.addWidget(self.iterative)
        self.state = QLabel()               # the state at HP below 0 and death (combat view negative_state, dead)
        self.state.setObjectName("overload")
        lay.addWidget(self.state)
        self.negative_label = QLabel()      # package 63 (owner Q426): the player sets the state below 0 HP
        lay.addWidget(self.negative_label)
        self.negative = popups.Combo()
        self.negative.activated.connect(self._negative_chosen)
        lay.addWidget(self.negative)
        self.stance_label = QLabel()
        self.stance_label.setObjectName("muted")
        lay.addWidget(self.stance_label)
        self.stance = popups.Combo()
        self.stance.activated.connect(self._stance_chosen)
        lay.addWidget(self.stance)
        lay.addStretch(1)
        self.labels = []

    def _clear(self):
        for w in self.labels:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.labels = []

    def _add(self, text, tip):
        w = QLabel(text)
        w.setToolTip(tip)
        self.parts.addWidget(w)
        self.labels.append(w)
        return w

    def show(self, tr, combat, session):
        """Fill the line from the combat view; hide it all when nothing applies."""
        self._clear()
        d = combat["defense"]
        if d.dr:
            self._add(tr("defense_row.dr", value=d.dr), NL.join([tr("defense_row.tip_dr", value=d.dr)] +
                                                             entry_lines(tr, session, d.dr_entries)))
        for t, v in sorted(dict(d.resist).items()):
            self._add(tr("defense_row.resist", type=type_name(tr, t), value=v),
                      NL.join([tr("defense_row.tip_resist", type=type_name(tr, t), value=v)] +
                              entry_lines(tr, session, dict(d.resist_entries).get(t, ()))))
        for t, v in d.percent:
            self._add(tr("defense_row.percent", type=type_name(tr, t), value="%+d" % v),
                      tr("defense_row.tip_percent", type=type_name(tr, t), value="%+d" % v))
        if d.spell_resistance:
            self._add(tr("defense_row.sr", value=d.spell_resistance),
                      NL.join([tr("defense_row.tip_sr", value=d.spell_resistance)] +
                              entry_lines(tr, session, d.sr_entries)))
        self.title.setText(tr("defense_row.title"))
        self.title.setVisible(bool(self.labels))
        nxt = int(combat.get("next_iterative", 0))
        self.iterative.setText(tr("defense_row.iterative", value=nxt))
        self.iterative.setToolTip(tr("defense_row.tip_iterative", n=combat.get("iterative_count", 0), value=nxt))
        shown = bool(combat.get("in_combat")) and nxt != 0
        self.iterative.setVisible(shown)
        state = "dead" if combat.get("dead") else (combat.get("negative_state") or "")
        self.state.setText(tl.label(tr, "defense_row.state." + state, state) if state else "")
        self.state.setToolTip(tl.label(tr, sw.state_tip(self.block.session.character, state), "") if state else "")
        self.state.setVisible(bool(state))
        below = self._negative(tr, combat)
        st = combat["stance"]
        self.stance_label.setText(tr("defense_row.stance"))
        self.stance.blockSignals(True)
        self.stance.clear()
        self.stance.addItem(tr("defense_row.stance_none"), "")
        for e in st.stances:
            self.stance.addItem(e.title, e.fid)
            if e.need:                     # package 87D: a stance of one weapon and one level says why not
                why = tr("maneuver.reason.no_matching_weapon") if e.need == "weapon" else tr("maneuver.reason.group_level_%d" % e.need)
                self.stance.setItemText(self.stance.count() - 1, "%s (%s)" % (e.title, why))
        self.stance.setCurrentIndex(max(0, self.stance.findData(st.active or "")))
        self.stance.blockSignals(False)
        self.stance.setToolTip(tr("defense_row.tip_stance"))
        has_stance = bool(st.stances)
        self.stance.setVisible(has_stance)
        self.stance_label.setVisible(has_stance)
        self.setVisible(bool(self.labels) or shown or has_stance or bool(state) or below)

    def _negative(self, tr, combat):
        """Package 63 (Q426): the state choice, shown only while HP < 0 (RULES/resources.md "Statuses at hp < 0")."""
        below = int(combat.get("hp_current", 0)) < 0 and not combat.get("dead")
        self.negative.blockSignals(True)
        self.negative.clear()
        if not combat.get("negative_state"):          # package 64 (Q453): only an old file has no state below 0
            self.negative.addItem(tr("defense_row.negative_none"), "")
        for s, n in dict(combat.get("negative_loss", {})).items():
            self.negative.addItem(tr("defense_row.negative_short." + s), s)     # short: the combat block is narrow
            self.negative.setItemData(self.negative.count() - 1, tr("defense_row.negative_opt." + s, n=n),
                                      Qt.ToolTipRole)
        self.negative.setCurrentIndex(max(0, self.negative.findData(combat.get("negative_state") or "")))
        self.negative.blockSignals(False)
        self.negative_label.setText(tr("defense_row.negative"))
        self.negative.setToolTip(tr("defense_row.tip_negative"))
        self.negative.setVisible(below)
        self.negative_label.setVisible(below)
        if below:                          # the chosen state is in the box (its words): no second label
            self.state.setVisible(False)
        return below

    def choose_negative(self, state):
        """The combo box choice (also the tests / the button sweep): one set_negative_state command."""
        return self.block.run("set_negative_state", state=state or "")

    def _negative_chosen(self, index):
        return self.choose_negative(self.negative.itemData(index) or "")

    def _stance_chosen(self, index):
        fid = self.stance.itemData(index) or None
        win = getattr(self.block, "win", None) or getattr(getattr(self.block, "lite", None), "win", None)
        if win is None:
            return self.block.run("set_active_stance", fid=fid)
        done = stance_pick.take(win, self.block.run, fid)
        if done is None and fid:           # the question was closed: the list shows what is active
            win.character_changed()
        return done
