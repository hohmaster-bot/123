"""The menu bar of the Classic window shell (package 32): Character (New demo character, Open, Save, Save as, Exit),
View (Theme: the theme list + follow the system; Language RU / EN; Scale; Editor mode, package 34; "!" notes...
without the editor mode, package 39; package 66: the read-only character sheet, F2 or the key of Settings > Keys), Settings, Rules (package 66: the
owner's rule documents of wp/app/data/rule_links.json, opened in the browser), Catalog, Help (show hints again).
Every choice goes through the Session: character files through wp/app/files.py rules (window.files), app settings
through session.settings(...). build(win) makes the actions once; retranslate(win, tr) renames them and rebuilds the
theme list (own themes may appear)."""
import os

from PySide6.QtCore import QUrl
from PySide6.QtGui import QAction, QActionGroup, QColor, QDesktopServices, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QWidgetAction

from wp.app import key_table, paths
from wp.app import rule_links as rl
from wp.ui import auto_scale as asc
from wp.ui import ns_kit as nk
from wp.ui import rule_links_ui as rlu
from wp.ui import screen_pick as sp
from wp.ui import theme_logic as thl
from wp.ui.key_edit import to_qt
from wp.ui.menu_signs import MenuSigns

SAMPLE = 14                            # px: one colour of the sample of a style
PERCENT = 100                          # the label of a scale: 1.25 -> "125 %"
LANGS = ("ru", "en")
# package 82: what the preview of a new character cannot do (files, Lite, the program folder)
NOT_IN_PREVIEW = ("screen.new", "screen.old", "new_character", "new_demo", "open", "characters", "save", "save_as", "exit", "lite",
                  "program_folder")
RULE = "rule."                         # the actions of the menu Rules: rule.0, rule.1 ... in the file order


def _act(win, menu, key, slot, checkable=False):
    a = QAction(win)
    a.setCheckable(checkable)
    a.triggered.connect(slot)
    menu.addAction(a)
    win.actions[key] = a
    return a


def build(win):
    bar = win.menuBar()
    win.menu_signs = MenuSigns(bar)
    win.actions, win.menus = {}, {}
    m = win.menus["character"] = bar.addMenu("")
    _act(win, m, "new_character",                                               # package 82: the creation window
         lambda: __import__("wp.ui.creation_start", fromlist=["x"]).new_character(win))
    _act(win, m, "new_demo", lambda: win.files.new_demo())
    _act(win, m, "open", lambda: win.files.open_dialog())
    _act(win, m, "characters",                                                  # package 78: the list of characters
         lambda: __import__("wp.ui.characters_dialog", fromlist=["x"]).open_characters(win))
    _act(win, m, "save", lambda: win.files.save())
    _act(win, m, "save_as", lambda: win.files.save_as_dialog())
    _act(win, m, "sheet_editor", lambda: __import__("wp.ui.form_dialog", fromlist=["x"]).open_form(
        win, "sheet", title=win.tr("menu.sheet_editor")))                     # package 41 P1: editor mode only
    _act(win, m, "records_editor", lambda: __import__("wp.ui.records_dialog", fromlist=["x"]).open_records(win))
    _act(win, m, "class_card", lambda: __import__("wp.ui.form_dialog", fromlist=["x"]).open_form(
        win, "class", title=win.tr("menu.class_card")))                         # package 51 (Q380): editor mode
    _act(win, m, "hp_rolls", lambda: __import__("wp.ui.dialogs", fromlist=["x"]).open_hp_rolls(win))   # pkg 51 (G2)
    _act(win, m, "choices", lambda: __import__("wp.ui.dialogs", fromlist=["x"]).open_choices(win))     # pkg 51 (G3)
    _act(win, m, "statuses", lambda: __import__("wp.ui.page_window", fromlist=["x"]).open_page(win, "statuses"))  # p56
    m.addSeparator()
    _act(win, m, "exit", win.close)
    v = win.menus["view"] = bar.addMenu("")
    _act(win, v, "next_creature", lambda: win.creatures.next())      # package 89A A0
    a = _act(win, v, "character_sheet", lambda: __import__("wp.ui.sheet_window", fromlist=["x"]).open_sheet(win))
    _act(win, v, "lite", lambda: __import__("wp.ui.lite_mode", fromlist=["x"]).of(win).enter())      # package 75 (D20)
    v.addSeparator()
    win.menus["theme"] = v.addMenu("")
    win.theme_group = None
    win.menus["language"] = v.addMenu("")
    group = QActionGroup(win)
    for lang in LANGS:
        a = _act(win, win.menus["language"], "lang." + lang, lambda _=False, lg=lang: win.set_setting("language", lg),
                 True)
        group.addAction(a)
    win.menus["scale"] = v.addMenu("")
    group = QActionGroup(win)
    group.addAction(_act(win, win.menus["scale"], "scale.auto", lambda _=False: win.session_settings("settings_reset", key=asc.KEY), True))
    for s in win.shell["scales"]:
        a = _act(win, win.menus["scale"], "scale.%s" % s, lambda _=False, sc=s: win.set_setting("ui_scale", sc), True)
        a.setText("%d %%" % round(s * PERCENT))
        group.addAction(a)
    v.addSeparator()
    _act(win, v, "second_strip", lambda: __import__("wp.ui.bottom_strip", fromlist=["x"]).toggle_second(win), True)
    _act(win, v, "setup", lambda: __import__("wp.ui.setup_window", fromlist=["x"]).open_setup(win))      # package 97 B
    _act(win, v, "theme_editor", lambda: __import__("wp.ui.theme_editor", fromlist=["open_editor"]).open_editor(win))
    _act(win, v, "editor", lambda on: win.session.set_editor_mode(bool(on)), True)   # package 34
    group = QActionGroup(win)                      # package 94: the two main screens
    for screen in (sp.NEW, sp.OLD):
        group.addAction(_act(win, v, "screen." + screen, lambda _=False, x=screen: sp.pick(win, x), True))
    _act(win, v, "layout_editor", lambda: __import__("wp.ui.layout_editor", fromlist=["x"]).open_layout_editor(win))
    _act(win, v, "designs", lambda: __import__("wp.ui.design_dialog", fromlist=["x"]).open_designs(win))   # package 75
    _act(win, v, "design_load", lambda: __import__("wp.ui.design_dialog", fromlist=["x"]).load(win))
    _act(win, v, "notes", lambda: __import__("wp.ui.notes_dialog", fromlist=["x"]).open_notes(win))   # package 39
    for key, page in (("settings", "settings"), ("catalog", "catalogs"), ("own", "own")):     # package 36 P1.3: top menus
        a = QAction(win)
        a.triggered.connect(lambda _=False, pg=page: __import__("wp.ui.page_window", fromlist=["x"]).open_page(win, pg))
        bar.addAction(a)
        win.actions["top." + key] = a
        if key == "settings":
            _rules_menu(win, bar)
    h = win.menus["help"] = bar.addMenu("")
    _act(win, h, "hints_reset", lambda: win.session_settings("hints_reset"))
    _act(win, h, "program_folder", lambda: open_program_folder(win))             # package 80: the log is there
    _act(win, h, "about",                                                       # package 78: authors and licenses
         lambda: __import__("wp.ui.about_dialog", fromlist=["x"]).open_about(win))


def open_program_folder(win):
    """Package 80: the folder of the program (the built one: the exe, data/ and the log are in it; from the source: the
    data folder) in the file manager; tests read win.opened_folder."""
    folder = paths.program_dir() if paths.installed() else os.path.dirname(win.session.user_dir)
    win.opened_folder = folder
    if not win.quiet:
        QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
    return folder


def _rules_menu(win, bar):
    """Package 66 (owner answer 8): the menu Rules beside Settings: every link of the owner's list opens in the browser.
    The titles are the owner's data; an empty list hides the menu. The buttons of the tabs keep working."""
    m = win.menus["rules"] = bar.addMenu("")
    m.setToolTipsVisible(True)
    _act(win, m, "rules_brands", lambda: __import__("wp.ui.rules_brands", fromlist=["x"]).open_window(win))          # package 102, B9
    m.addSeparator()
    links = rl.load()
    for i, link in enumerate(links):
        a = _act(win, m, RULE + str(i), lambda _=False, u=link.url: rlu.open_url(u))
        a.setText(link.title.replace("&", "&&"))
        a.setProperty(rlu.URL, link.url)


def _sample(session, tid):
    """The colours of a style as a small picture: the ground, the block, the accent."""
    colors = thl.colors(session, tid)
    p = QPixmap(SAMPLE * 3, SAMPLE)
    q = QPainter(p)
    for i, name in enumerate(("background", "surface", "accent")):
        q.fillRect(i * SAMPLE, 0, SAMPLE, SAMPLE, QColor(colors.get(name, "#808080")))
    q.end()
    return QIcon(p)


def _theme_menu(win, tr):
    menu = win.menus["theme"]
    menu.clear()
    group = QActionGroup(win)
    view = win.session.themes_view(win.system_dark())
    follow = bool(win.session.setting("theme_follow_system"))
    for head, found in thl.names(tr, view["themes"]):       # package 97: one list, in groups
        menu.addSeparator()
        words = QWidgetAction(menu)                        # package 101, B14: a heading looks like a heading, not like an entry that does nothing
        words.setDefaultWidget(nk.section(head))
        words.setText(head)
        words.setEnabled(False)
        menu.addAction(words)
        for tid, name in found:
            a = QAction(win)
            a.setCheckable(True)
            a.setText(name)
            a.setChecked(tid == view["active"] and not follow)
            a.setIcon(_sample(win.session, tid))
            a.triggered.connect(lambda _=False, t=tid: win.choose_theme(t))
            group.addAction(a)
            menu.addAction(a)
            win.actions["theme." + tid] = a
    menu.addSeparator()
    a = QAction(win)
    a.setCheckable(True)
    a.setChecked(follow)
    a.setText(tr("menu.theme_follow_system"))
    a.triggered.connect(lambda on: win.set_setting("theme_follow_system", bool(on)))
    menu.addAction(a)
    win.actions["theme_follow_system"] = a
    win.theme_group = group


def retranslate(win, tr):
    win.actions["character_sheet"].setShortcut(to_qt(key_table.key_of(win.session, key_table.SHEET)))      # package 76
    win.actions["next_creature"].setShortcut(to_qt(key_table.key_of(win.session, key_table.NEXT)))
    for key in ("character", "view", "theme", "language", "scale", "rules", "help"):
        win.menus[key].setTitle(tr("menu." + key))
    rlu.retranslate([a for key, a in win.actions.items() if key.startswith(RULE)], tr)
    win.actions["second_strip"].setChecked(bool(win.session.profile("classic").get("strips")))
    win.actions["second_strip"].setToolTip(tr("menu.second_strip_hint"))
    win.actions["editor"].setChecked(bool(getattr(win.session, "editor_mode", False)))
    win.actions["top.settings"].setText(tr("menu.settings"))
    win.actions["top.catalog"].setText(tr("menu.catalog"))
    win.actions["top.own"].setText(tr("menu.own"))
    for screen in (sp.NEW, sp.OLD):
        win.actions["screen." + screen].setText(tr("menu.screen." + screen))
        win.actions["screen." + screen].setChecked(sp.shown(win) == screen)
    for key in ("new_character", "new_demo", "open", "characters", "save", "save_as", "exit", "hints_reset", "editor", "theme_editor", "setup",
                "layout_editor", "notes", "sheet_editor", "records_editor", "class_card", "hp_rolls", "choices",
                "statuses", "character_sheet", "next_creature", "second_strip", "designs", "design_load", "rules_brands", "lite", "about", "program_folder"):
        win.actions[key].setText(tr("menu." + key))
    lang = win.session.setting("language")
    for lg in LANGS:
        win.actions["lang." + lg].setText(tr("lang." + lg))
        win.actions["lang." + lg].setChecked(lg == lang)
    scale, auto = asc.number(win.session), asc.is_auto(win.session)
    win.actions["scale.auto"].setText(tr("scale.auto", n=round(scale * PERCENT)) if auto else tr("scale.auto_word"))
    win.actions["scale.auto"].setChecked(auto)
    for s in win.shell["scales"]:
        win.actions["scale.%s" % s].setChecked(not auto and float(s) == scale)
    update_enabled(win)
    _theme_menu(win, tr)


def update_enabled(win):
    """Which Character menu entries can be used now (also after every command: package 51, a class taken through the
    catalog enables the class card at once)."""
    win.actions["layout_editor"].setEnabled(bool(getattr(win.session, "editor_mode", False)))   # package 35 P5
    for key in ("sheet_editor", "records_editor"):                # package 41 (owner decision 2): editor mode only
        win.actions[key].setEnabled(bool(getattr(win.session, "editor_mode", False))
                                    and win.session.character is not None)
    ch = win.session.character
    win.actions["class_card"].setEnabled(bool(getattr(win.session, "editor_mode", False)) and ch is not None
                                         and ch.class_info is not None)     # package 51 (Q380)
    win.actions["hp_rolls"].setEnabled(ch is not None)
    win.actions["choices"].setEnabled(ch is not None)
    win.actions["statuses"].setEnabled(ch is not None)             # package 56: the status window
    win.actions["character_sheet"].setEnabled(ch is not None)      # package 66
    win.actions["design_load"].setEnabled(ch is not None)          # package 75
    win.actions["lite"].setEnabled(ch is not None)
    win.actions["save"].setEnabled(win.session.character is not None)
    win.actions["save_as"].setEnabled(win.session.character is not None)
    if getattr(win, "preview", False):                             # package 82: the trial of a new character
        for key in NOT_IN_PREVIEW:
            win.actions[key].setEnabled(False)
