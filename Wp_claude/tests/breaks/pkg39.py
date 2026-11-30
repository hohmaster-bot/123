"""Break registry: package 39 (P1 small fixes; later parts add their entries below)."""
M1 = ("model/test_pkg39a.py",)
UI1 = ("ui/test_p39a.py",)
RAN = "wp/catalog/data/races/ranniag.json"

ENTRIES = [
    # ------------------------------------------------------------ P1 Banner of Blood (decision 7), notes menu (6)
    dict(id="p39-banner-minus", file=RAN,
         old='"note": "-"\n      },\n      {\n       "target": "const:comfort.fight_minus",\n       "value": 1',
         new='"note": "-"\n      },\n      {\n       "target": "const:comfort.fight_minus",\n       "value": 0',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight 1 less"),
    dict(id="p39-banner-max", file=RAN,
         old='"value": -1\n      }\n     ],\n     "auto": false\n    },\n    {\n     "id": "banner_of_blood_buyout"',
         new='"value": 0\n      }\n     ],\n     "auto": false\n    },\n    {\n     "id": "banner_of_blood_buyout"',
         suites=M1, rule="decision 7: Banner of Blood comfort per fight at most 3"),
    dict(id="p39-banner-buyout", file=RAN,
         old='"Buy-out: Banner of Blood",\n     "text": "The drawback is bought out.",\n     "effects": [',
         new='"Buy-out: Banner of Blood",\n     "text": "The drawback is bought out.",\n     "effects_x": [',
         suites=M1, rule="decision 7: the Banner buy-out gives the normal comfort per fight"),
    dict(id="p39-notes-menu", file="wp/ui/menus.py",
         old='    _act(win, v, "notes", lambda: __import__("wp.ui.notes_dialog", fromlist=["x"]).open_notes(win))',
         new='    _act(win, v, "notes", lambda: None)', suites=UI1,
         rule="decision 6: View > notes opens the notes part without the editor mode"),
]
