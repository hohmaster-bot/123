"""What is left when the program is closed by a crash of Qt or Windows (package 87A2 E2), Qt-free. While the program runs
there is <data>/log/running.txt: the journal lines of this run and, at a crash, what faulthandler of Python writes there. A
normal end and a shutdown of Windows leave no such file. The next start finds it, puts its lines into the usual log (cleaned of
folder names) and says so once. Nothing is sent anywhere."""
import faulthandler
import io
import os

NAME = "running.txt"
KEEP = 60                              # the last journal lines that go into the log
CLOSING = "--- Windows is closing"
FATAL = ("Fatal Python error", "Windows fatal exception")


def path_of(folder):
    return os.path.join(folder, NAME)


def left(folder):
    """The lines of a run that did not end properly, () = it did: the journal lines last written, then the crash itself."""
    try:
        with io.open(path_of(folder), encoding="utf-8", errors="replace") as f:
            lines = [x.rstrip() for x in f if x.strip()]
    except OSError:
        return ()
    if lines and lines[-1] == CLOSING:
        return ()
    at = next((i for i, x in enumerate(lines) if x.startswith(FATAL)), len(lines))
    return tuple(lines[:at][-KEEP:] + lines[at:]) or ("nothing was written",)


class Trace:
    """The file of this run; one that cannot be written is silent (the program must not fail because of its log)."""

    def __init__(self, folder):
        self.path, self.file = path_of(folder), None
        try:
            os.makedirs(folder, exist_ok=True)
            self.file = io.open(self.path, "w", encoding="utf-8", errors="backslashreplace")
            faulthandler.enable(file=self.file, all_threads=True)
        except (OSError, ValueError, RuntimeError):
            self.end()

    def line(self, text):
        if self.file is None:
            return
        try:
            self.file.write(str(text).replace("\n", " ") + "\n")
            self.file.flush()
        except (OSError, ValueError):
            pass

    def closing(self):
        """Windows is shutting down: whatever happens now is no crash."""
        self.line(CLOSING)

    def end(self):
        """The program ends as it should."""
        if self.file is not None:
            faulthandler.disable()
            self.file.close()
            self.file = None
        try:
            os.remove(self.path)
        except OSError:
            pass
