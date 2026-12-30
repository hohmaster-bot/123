"""The background picture of the window (package 35 P3; package 67: it moved from the theme editor to Settings, the
section "Look", UI/DESIGN_SYSTEM.md 11): none by default; "Add picture..." copies a file into the image registry
(image_add kind background), its dimming (background_dim 0..100) and "keep numbers readable" (background_readable).
Every change is a settings command of the window; the result of a refused one is shown by the window."""
import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QFileDialog, QLabel, QPushButton, QSlider, QWidget

from wp.ui import popups
from wp.ui import theme_logic as tl
from wp.ui.flow_layout import FlowLayout, flow_policy

NO_IMAGE = ""


class BackgroundBox(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self._busy, self._tr = win, False, None
        lay = FlowLayout(self)
        flow_policy(self)
        self.image = popups.Combo()
        self.image.activated.connect(lambda i: self.win.set_setting("background_image", self.image.itemData(i)))
        self.add_image = QPushButton()
        self.add_image.setObjectName("small")
        self.add_image.clicked.connect(self.pick_image)
        self.dim = QSlider(Qt.Horizontal)
        self.dim.setRange(0, tl.PCT)
        self.dim.valueChanged.connect(self._dimmed)
        self.dim.sliderReleased.connect(lambda: self._dimmed(self.dim.value()))
        self.readable = QCheckBox()
        self.readable.toggled.connect(lambda on: None if self._busy else self.win.set_setting("background_readable",
                                                                                              bool(on)))
        self.dim_name = QLabel()
        for w in (self.image, self.add_image, self.dim_name, self.dim, self.readable):
            lay.addWidget(w)

    def _dimmed(self, value):
        """The keyboard and the wheel save at once, a drag when the handle is let go."""
        if not self._busy and not self.dim.isSliderDown():
            self.win.set_setting("background_dim", int(value))

    def retranslate(self, tr):
        self._tr = tr
        self.add_image.setText(tr("theme_editor.add_image"))
        self.readable.setText(tr("theme_editor.readable"))
        self.dim_name.setText(tr("settings_tab.dim"))
        self.dim.setToolTip(tr("settings.background_dim.desc"))

    def refresh(self, session):
        if self._tr is None:
            return
        self._busy = True
        try:
            self.image.clear()
            self.image.addItem(self._tr("theme_editor.no_image"), NO_IMAGE)
            for rec in session.app.images:
                if rec.get("kind") == "background":
                    self.image.addItem(rec.get("name") or rec["id"], rec["id"])
            self.image.setCurrentIndex(max(0, self.image.findData(session.setting("background_image"))))
            self.dim.setValue(int(session.setting("background_dim")))
            self.readable.setChecked(bool(session.setting("background_readable")))
        finally:
            self._busy = False

    def add_picture(self, path):
        r = self.win.session_settings("image_add", source=path, kind="background", user_folder=self.win.session.user_dir)
        if r.ok:
            self.win.set_setting("background_image", r.info["id"])
        return r

    def pick_image(self):
        if self.win.quiet:
            return None
        path, _ = QFileDialog.getOpenFileName(self, self._tr("theme_editor.add_image"),
                                              os.path.dirname(self.win.session.user_dir))     # package 80
        return self.add_picture(path) if path else None
