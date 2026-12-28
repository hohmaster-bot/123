"""One place for everything temporary of our tests and tools (package ENV 1.2): E:/WpClaude_tmp, outside of the repository.

root() -> the environment variable WP_TMP, else DRIVE's folder when that drive is there and can be written to, else "" = the folder of
the system, as always (other computers, Linux). use() -> tempfile and every child process take <root>/temp from now on; shots(name)
-> the folder of the screenshots of a package. Importing the module calls use(): _runner, run_all, break_check, the kits and
the build import it, nobody else has to."""
import os
import tempfile

VAR, DRIVE, NAME = "WP_TMP", "E:\\", "WpClaude_tmp"
TEMP, SHOTS = "temp", "shots"
CACHES = {"PYINSTALLER_CONFIG_DIR": "pyinstaller", "PIP_CACHE_DIR": "pip"}


def _made(folder):
    """The folder when files can be written there, else ""."""
    try:
        os.makedirs(folder, exist_ok=True)
        with tempfile.TemporaryFile(dir=folder):
            pass
    except OSError:
        return ""
    return folder


def root():
    asked = os.environ.get(VAR, "")
    if asked:
        return _made(os.path.abspath(asked))
    return _made(DRIVE + NAME) if os.name == "nt" and os.path.isdir(DRIVE) else ""


def use():
    base = root()
    folder = _made(os.path.join(base, TEMP)) if base else ""
    if folder:
        tempfile.tempdir = folder
        os.environ.update(TEMP=folder, TMP=folder)
    return folder or tempfile.gettempdir()


def shots(name):
    folder = os.path.join(root() or tempfile.gettempdir(), SHOTS, name)
    os.makedirs(folder, exist_ok=True)
    return folder


def caches():
    """The caches of pip and PyInstaller, for the build that calls it only."""
    base = root()
    if base:
        os.environ.update({key: os.path.join(base, name) for key, name in CACHES.items()})


use()
