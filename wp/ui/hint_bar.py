"""The line of hints over the board: the hint of the first run ("Understood") and, for a player who arranged the former screen himself,
the news of package 94: "There is a new arrangement" [Turn on] [Keep mine]; both are asked once."""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import screen_pick as sp


class HintBar(Sheet):
    def __init__(self, win, hint_id):
        super().__init__()
        self.setObjectName("hint")
        self.win, self.hint_id = win, hint_id
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.first, self.news = QWidget(), QWidget()
        row = QHBoxLayout(self.first)
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.button = cp.by_key(QPushButton(), "understood", small=False)
        self.button.clicked.connect(lambda: win.session_settings("hint_dismiss", hint_id=hint_id))
        row.addWidget(self.text, 1)
        row.addWidget(self.button)
        row = QHBoxLayout(self.news)
        self.news_text = QLabel()
        self.news_text.setWordWrap(True)
        self.take, self.keep = cp.kind(QPushButton(), "primary"), QPushButton()
        self.take.clicked.connect(lambda _=False: sp.pick(win, sp.NEW))
        self.keep.clicked.connect(lambda _=False: sp.pick(win, sp.OLD))
        for w in (self.news_text, self.take, self.keep):
            row.addWidget(w, 1 if w is self.news_text else 0)
        for w in (self.first, self.news):
            w.setObjectName("list_inner")
            lay.addWidget(w)

    def retranslate(self, tr):
        self.text.setText(tr("hint." + self.hint_id))
        self.button.setText(tr("hint.understood"))
        self.news_text.setText(tr("screen.news"))
        self.take.setText(tr("screen.news_take"))
        self.keep.setText(tr("screen.news_keep"))
        hint, news = self.win.session.hint_visible(self.hint_id), sp.news(self.win)
        self.first.setVisible(hint)
        self.news.setVisible(news)
        self.setVisible(hint or news)
