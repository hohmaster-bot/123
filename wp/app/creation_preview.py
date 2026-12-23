"""The preview of a new character (package 82 C): a Session on a COPY in a temporary place inside the data folder.
What is done there is thrown away: the folder is removed on leaving and at the next start."""
import os
import shutil

from wp.app import creation as cr
from wp.app.session import Session

FOLDER = "preview-tmp"
NAME = "preview"                       # the file name of the trial character
SKIP = ("*.lock", "*.tmp")


def folder_of(session):
    """Inside the data folder, beside the settings folder."""
    return os.path.join(os.path.dirname(os.path.abspath(session.user_dir)), FOLDER)


def remove(session):
    shutil.rmtree(folder_of(session), ignore_errors=True)


def open_session(real, character, look=None):
    """A Session with copies of the settings and own catalogs, the character open in it."""
    remove(real)
    base = folder_of(real)
    user = os.path.join(base, "settings")
    if os.path.isdir(real.user_dir):
        shutil.copytree(real.user_dir, user, ignore=shutil.ignore_patterns(*SKIP))
    session = Session(os.path.join(base, "characters"), user, real.clock)
    session.settings("settings_set", key="autosave", value=False)
    session.new(NAME, cr.full(character), look)
    return session
