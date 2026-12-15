"""The structured training purchases of the Training tab (package 42 P3, Q320; normal play, not the editor mode).

StructuredBar: one button per purchase of wp/app/purchase_forms.py (professionalism, learn a spell, a spell upgrade,
buy a maneuver, the comfort exchange, the OT removal by comfort, the attention conversions); a dry run with the
default inputs greys a button with the refusal on hover (a purchase that needs an input says so on hover).
PurchaseDialog: the generic form dialog (D40) of the purchase fields; every change re-runs the dry run: the price and
what is gained are shown, Buy is greyed with the refusal on hover. Buy runs the command (journal, undo).
"""
from PySide6.QtWidgets import QCheckBox, QComboBox, QLabel, QLineEdit, QPlainTextEdit, QPushButton, QWidget

from wp.app import forms
from wp.app import purchase_forms as pf
from wp.i18n import i18n
from wp.i18n import numbers as num
from wp.ui.flow_layout import FlowLayout, flow_policy
from wp.ui.form_dialog import FormDialog
from wp.ui.form_table import TableField


def signed(n):
    return num.signed(n)


def deltas_text(tr, deltas):
    return ", ".join(tr("purchase.delta." + f, n=signed(d)) for f, d in deltas or ())


def refusal_text(dlg_or_win, tr, lang, refusal):
    if isinstance(refusal, forms.FormError):
        return dlg_or_win.error_text(refusal) if hasattr(dlg_or_win, "error_text") else tr("purchase.choose_in_dialog")
    return i18n.text_for(refusal, lang)


class PurchaseDialog(FormDialog):
    def __init__(self, win, pid):
        self.pid = pid
        super().__init__(win, forms.PURCHASE + pid, title=pf.title(win.session, pid, win.tr),
                         texts=pf.texts(win.session, pid, win.tr))
        self.save_button.setText(win.tr("purchase.buy"))
        self.offer_label = QLabel()
        self.preview = None                # package 53: an extra line of numbers (raws -> text), e.g. a spell upgrade
        self.layout().insertWidget(self.layout().indexOf(self.message), self.offer_label)
        for w in self.widgets.values():
            if isinstance(w, TableField):
                w.changed.connect(self.update_offer)
            elif isinstance(w, QCheckBox):
                w.toggled.connect(lambda _b: self.update_offer())
            elif isinstance(w, QComboBox):
                w.currentIndexChanged.connect(lambda _i: self.update_offer())
            elif isinstance(w, (QLineEdit, QPlainTextEdit)):
                w.textChanged.connect(lambda *_a: self.update_offer())
        self.update_offer()

    def save(self):
        """Buy; package 51 (Q377): the warnings of the purchase (e.g. no professionalism spell left) are shown."""
        ok = super().save()
        if ok:
            tr = self.win.tr
            from wp.app import ui_data         # package 58 (P8): the class view warnings too, by names
            lines = [x for r in self.results for x in ui_data.warning_texts(self.session, tr,
                                                                              dict(r.info).get("warnings", ()))]
            if lines:
                self.win.info(pf.title(self.session, self.pid, tr), "\n".join(lines))
        return ok

    def update_offer(self):
        tr, lang = self.win.tr, self.win.lang()
        deltas, refusal = pf.offer(self.session, self.pid, self.raws())
        extra = self.preview(self.raws()) if self.preview is not None else ""
        self.offer_label.setText("\n".join(x for x in (deltas_text(tr, deltas) if refusal is None else "", extra)
                                           if x))
        self.save_button.setEnabled(refusal is None)
        self.save_button.setToolTip(refusal_text(self, tr, lang, refusal) if refusal is not None else "")
        return deltas, refusal


def open_purchase(win, pid):
    """The dialog of a structured purchase (normal play)."""
    if win.session.character is None:
        return None
    dlg = PurchaseDialog(win, pid)
    win.form_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


class StructuredBar(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self._tr = page, None
        lay = FlowLayout(self)             # package 60 P6: the buttons wrap by the width (was a fixed grid of
        self.buttons = {}                  # data "structured_columns" columns that cut the Russian words)
        flow_policy(self)
        for x in pf.items():
            b = QPushButton()
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, pid=x["id"]: self.press(pid))
            self.buttons[x["id"]] = b
            lay.addWidget(b)

    def show_data(self, tr):
        self._tr = tr
        s = self.page.session
        win = self.page.block.win
        lang = win.lang() if win is not None else i18n.BASE
        for pid, b in self.buttons.items():
            b.setText(tr("purchase." + pid))
            if s is None or s.character is None:
                continue
            deltas, refusal = pf.offer(s, pid)
            needs_input = isinstance(refusal, forms.FormError)
            b.setEnabled(refusal is None or needs_input)
            b.setToolTip(tr("purchase.choose_in_dialog") if needs_input else (
                refusal_text(win, tr, lang, refusal) if refusal is not None else deltas_text(tr, deltas)))

    def press(self, pid):
        win = self.page.block.win
        return None if win is None else open_purchase(win, pid)
