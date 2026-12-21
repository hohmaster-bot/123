"""The Session side of the design profiles (package 75 A; wp/settings/designs.py holds the rules): every character opens with
its own design; the files of a character take its record along (duplicate, "Save as", rename, trash)."""
from wp.settings import designs
from wp.settings import store as st

SETTINGS_TOPICS = ("settings",)        # what subscribers get after an app settings change (package 32)


class Designs(object):
    def _designs(self, app):
        """The app settings after a change of whose design is live (package 75): saved at once, the window looks again."""
        before, self.app = self.app, app
        if app == before:
            return
        if app.path:
            try:
                self.app = st.save(app)
            except st.SettingsError:   # the design is shown all the same; the next change saves it
                pass
        if (app.values, app.profiles) != (before.values, before.profiles):
            for fn in self._subscribers:
                fn(SETTINGS_TOPICS)

    def designs_view(self):
        """The list of the design profiles and whose they are (wp/settings/designs.py view)."""
        return designs.view(self.app, self.list_characters())
