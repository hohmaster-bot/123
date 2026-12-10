"""Break registry: package 50 P5 (the small fixes of the player walkthrough, Wp_claude/tests/GAPS_50.md)."""
U = ("ui/test_p50.py",)

ENTRIES = [
    dict(id="p50-comfort-click", file="wp/ui/resources_block.py",
         old='            self.session.view("sources", number=number)\n        except Exception:',
         new='            pass\n        except Exception:', suites=U,
         rule="GP10: a click on a number without Sources (comfort) opens nothing and raises nothing"),
    dict(id="p50-editor-add-empty", file="wp/ui/tab_pages.py",
         old="not self.NEEDS_ROW or key in self.EDITOR_ACTIONS)", new="not self.NEEDS_ROW)", suites=U,
         rule="GP11: the editor Add of an empty table is enabled"),
    dict(id="p50-training-taken", file="wp/ui/tab_training.py", old="if (ok or show or units)",
         new="if (ok or show)", suites=U, rule="GP12: a taken training is always listed"),
    dict(id="p50-training-remove", file="wp/ui/tab_training.py",
         old="            self.buttons[REMOVE].setEnabled(bool(cat))", new="            pass", suites=U,
         rule="GP12: the Training tab Remove follows the catalog list"),
    dict(id="p50-mechanics-grey", file="wp/app/ui_data.py",
         old="        if not session.editor_mode and mechanics_cmds.needs_editor(",
         new="        if False and mechanics_cmds.needs_editor(", suites=U,
         rule="GP16: a chosen rule set switch is grey outside the editor mode"),
    dict(id="p50-skill-name", file="wp/ui/tab_logic.py", old='    base = label(tr, "skill." + family, family)',
         new="    base = family", suites=U, rule="GP63: a catalog skill by its locale name"),
    dict(id="p50-form-choice", file="wp/ui/form_dialog.py",
         old='or tl.label(self.win.tr, "choice.%s.%s" % (f.key, c), c)', new="or c", suites=U,
         rule="GP61: a form choice by its locale text"),
    dict(id="p50-source-prefix", file="wp/app/number_tips.py",       # package 59: moved to number_tips.row_name
         old='    return _label(tr, "attack.line." + rest, rest)', new="    return raw", suites=U, rule="GP64: no raw 'source.' in the Sources rows"),
    dict(id="p50-injury-reason", file="wp/commands/resource_cmds.py",
         old='raise CommandError("not enough OT", "not_enough_ot", values=(need, ch.trauma))',
         new='raise ValueError("not enough OT")', suites=U, rule="GP68: an injury at OT 0 gives the reason not_enough_ot"),
]
