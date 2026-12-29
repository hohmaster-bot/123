# Skins: handoff of the Дизайнер to the Архитектор (2026-12-26, 22:50)

Owner: mood of all three skins accepted 22:29 («даю добро, стиль устраивает»), 22:32 («стиль принят»). The sheets, the icons and the second form of «Тёмное золото» (no rectangles): accepted 22:38 («сойдёт»). Places, sizes and words of the Эргономист are unchanged. Log: `claude/skins_design.md`.

## 1. Files (`claude/skins/`)
| File | What |
|---|---|
| `tokens.json` | per skin: all 93 tokens + 18 new ones (purpose, old token for the other themes) |
| `icons.json` | 25 new icons, format of `slot_icons.json`, stroke 1.9, own work, no licence |
| `gold/`, `neon/`, `parchment/`: `approved.html` | pictures: main window and «Лайт» at 100 % |
| `gold/v2.html` | «Тёмное золото» without rectangles; `src/gold.py` and the sheet follow THIS one, accepted 22:38; `gold/approved.html` is the older form |
| the same folders: `sheet.html` | sheet of all parts and states, wheels, small windows |
| the same folders: `full.html` | the whole window 1366x698 with «Навыки»; to the right the block of tabs with «Магия» and with «Вещи: Кукла» |
| `src/*.py` | the drawings as QPainter code: exact shapes, gradients, sizes |

There are no SVG sources: everything is painted by QPainter, so the code can be taken over almost as it is. Run (folder with fonts `f/`, `weapons.json` = `wp/app/data/weapon_icons.json`): `gold.py 2`, `neon2.py 2`, `parch2.py 2`, `future.py 2 n|p`, `sheet.py gold|neon|parch`, `full.py gold|neon|parch` (needs `save/icons.json` = `icons.json`).
Classes: main window `G` (gold.py), `N2` (neon2.py over neon.py), `A2` (parch2.py over parch.py); «Лайт» `GL`, `NL`, `ML` (future.py). Common: `K` (kit.py). Every class has the same methods: `panel button cell bar thin tab arrow status sign weapon you portrait title div glass jewel key`. `layout.py` calls them with the grid of the Эргономист. Proposal: a `SkinPainter` with these methods in the program, one class per skin; the calm theme keeps the present style sheets.

## 2. Shapes
| Part | «Тёмное золото» | «Неон» | «Пергамент» |
|---|---|---|---|
| Block | gold line, concave corners r 5, gem in each corner | bent line cyan to pink, one round and one cut corner | sheet with a torn edge (-1.8 to +3.4 px), light from under it, thin ink line inside |
| Button 26 | stone: ends cut by 0.34 of the height | slanted by 0.33 of the height, at most 9 | capsule with a small ring at each end |
| Switched on | amber, gem at both ends | pink, solid stripe at the left | dark, glows, two signs |
| Main | solid gold | solid cyan | solid red, glows |
| Cannot be pressed | flat, hatched, reason beside it | same | same |
| «Подтвердить?» | red, white text, light line | same | same |
| Keyboard focus | line 2 px, 2.5 px outside | same | same |
| Can be thrown (saves) | button shape | filled hexagon | dark glowing cell |
| Plain number | cell with concave corners | hexagon of two brackets | light cell r 9 |
| Bar 12 | pointed ends, diamond at the value | slanted, thin mark 1, thick mark 5 | tube of light, bright point at the value |
| КД | astrolabe round «Вы» | radar | circle of a spell |
| Action / spent / reaction («Лайт») | blue octagon / empty / violet diamond | chevron / outline / pink diamond | planet with orbit / dark / violet crystal |
| Plate of «Лайт» | narrows by 4.5 px above and below to the middle of the screen; a line in the free 8 px margin joins the parts | same | same |

## 3. What to change in the program
1. `theme_schema.json`: add the 18 tokens. The pair `text / background_overlay` becomes `overlay_text / background_overlay`: in «Пергамент» the text of the window is dark, that of «Лайт» light.
2. A bar of «Лайт» is 9 high, of the main window 12; the bright mark stands at the value.
3. Digits: `QFont.setFeature("tnum", 1)`, otherwise numbers jump.
4. Textures, made once with `src`: wood and parchment (`wood()`, `paper()` in parch.py, need numpy and opencv: ship them as PNG), weave of the gold skin (`texture()` in kit.py). The torn edge is a path with a fixed seed: cache it per block and size.
5. Glow = QRadialGradient or 3-4 strokes of growing width; no blur needed. Cache a block as a pixmap, paint again only when it changes.
6. No permanent animation.

## 4. Fonts (all SIL OFL 1.1, from github.com/google/fonts, Cyrillic checked)
Text and digits: Inter 400/600/700. Titles from 14 px: Philosopher Bold (gold), Tektur 600 (neon), Marck Script (parchment; NOT for the name of the hero: Inter Bold). Ship each OFL.txt. Weapon icons stay game-icons.net, CC BY 3.0.

## 5. Contrast
- All pairs of `theme_schema.json` and the new pairs pass in the three skins (WCAG, `tokens.py`), a plate of «Лайт» checked over black and white.
- Every text of the drawings was measured against the real pixels under it: 4.5 : 1 is kept. Exceptions, both small: «КД» on the plate in the state «насквозь» (about 4.1-4.5) and the number of a spent action in «Пергамент» (4.3).
- Smallest text 12 px. All words fit.

## 6. Open points
- «Лайт» at 1366 with the chat of the VTT open and 4 resources: the two upper plates touch (gap 1 px), because the right plate with «Раунд» is about 451 wide, not 353. Proposal: gaps inside it 8 instead of 12. No answer of the owner.
- «Агрессивная» does not fit in one line of the wheel at 12 px: drawn «Агрес-/сивная».
- **NEW, owner 26.12, 22:42: the list of spells must show the distance of EVERY spell.** Drawn as the column «дист.» between the name and «бросок»: x 134, width 60, text 12, a finished number in feet for the level of the hero («150 фт») or a word («касание», «на себя»). It changes the drawing of the Эргономист and the prompt of the screen (package 95, magic): add it there.
- The arrow ▾ stands only at a weapon that has techniques (rule of the owner, 20:58). In the pictures only the sword has them.
- Colour blindness (method of `wp/theme/vision.py`, CIEDE2000 below 10 = close): mana / class resource, balance / comfort, class resource / pain, good / bad come close in all skins. Every one of them has its own sign or arrow and a word, so nothing depends on the colour alone: keep these signs. Not repainted.
- 1024 and 1920: no separate pictures. The blocks and parts are the same, only the columns change (sizes of the Эргономист).
- Other windows (creatures, training, creation, sheet, bag, pouch, base) are built from the parts of the sheet; no separate pictures.
- The whole windows were drawn 22:45 and are not yet confirmed by the owner.
- Checked only with PySide6 6.12.1 on Linux, not on Windows and not inside the program.
