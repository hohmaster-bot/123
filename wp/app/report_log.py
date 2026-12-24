"""The log file (package 80 part A; owner: "the program saves a log when it closes, and it can be sent to me"), Qt-free.
<data>/log/WipeFinder-<date>.log, plain text: the version, Windows, the screen, the rule set, the last journal lines of
the session, refusals, warnings and errors with their place in the code. Written when the program closes and at once at
an unexpected error. No names of Windows folders, nothing of the clipboard. The newest KEEP files stay; no window."""
import collections
import io
import os
import platform
import re
import time
import traceback

from wp import version
from wp.app import about

KEEP = 10
LINES = 300
PREFIX, SUFFIX = "WipeFinder-", ".log"
_PATH = re.compile(r"(?:[A-Za-z]:|\\\\)[\\/][^'\"<>|\r\n]*")


def scrub(text, roots=()):
    """The text without folder names: the known folders (the program, the home, the data) by their names, any other
    full path by its last part."""
    out = str(text)
    for root, name in roots:
        for form in (root, root.replace("\\", "/"), root.replace("\\", "\\\\")):
            if len(form) > 3:
                out = re.sub(re.escape(form), name, out, flags=re.IGNORECASE)
    return _PATH.sub(lambda m: "<path>/" + re.split(r"[\\/]+", m.group(0).rstrip("\\/"))[-1], out)


def place(tb):
    """The frames of a traceback as "wp/ui/x.py:12 in name" lines: inside the program the path from wp/, else the file."""
    out = []
    for f in traceback.extract_tb(tb):
        parts = re.split(r"[\\/]+", f.filename)
        rel = "/".join(parts[parts.index("wp"):]) if "wp" in parts else parts[-1]
        out.append("%s:%d in %s" % (rel, f.lineno or 0, f.name))
    return out


class Report:
    def __init__(self, roots=(), clock=time.time):
        self.clock = clock
        self.roots = tuple(roots)
        self.events = []                                   # refusals, warnings, errors of the session
        self.journal = collections.deque(maxlen=LINES)     # the journal lines of the session
        self.seen = 0                                      # the last journal seq taken
        self.written = 0                                   # events already in the file
        self.trace = None                                  # package 87A2 E2: the file of this run (crash_trace.py)

    def _now(self):
        return time.strftime("%H:%M:%S", time.localtime(self.clock()))

    def add(self, kind, text):
        self.events.append("%s %s: %s" % (self._now(), kind, scrub(text, self.roots)))

    def error(self, kind, value, tb):
        self.add("error", "%s: %s\n    %s" % (kind.__name__, value, "\n    ".join(place(tb))))

    def note_journal(self, character):
        """The new journal lines of the open character."""
        for e in (character.log if character is not None else ()):
            if e.seq > self.seen:
                self.seen = e.seq
                self.journal.append("%s %s %s %s" % (e.at or self._now(), e.command, dict(e.params), dict(e.result)))
                if self.trace is not None:
                    self.trace.line(self.journal[-1])

    def crashed(self, lines, folder):
        """The last run was closed by a crash: its lines go into the log at once. Returns the name of the log or ""."""
        self.add("crash", "the last run did not end properly\n    " + "\n    ".join(scrub(x, self.roots) for x in lines))
        return os.path.basename(self.write(folder))

    def watch(self, session):
        """Every command of the session goes through here: refusals and warnings are kept, the journal lines too."""
        self.seen = max((e.seq for e in session.character.log), default=0) if session.character else 0
        for name in ("dispatch", "settings", "catalog_command", "run_quick"):
            setattr(session, name, self._watched(session, name, getattr(session, name)))
        real_open = session.open

        def opened(who):
            got = real_open(who)
            self.seen = max((e.seq for e in got.log), default=0)
            return got

        session.open = opened

    def _watched(self, session, name, real):
        def call(*args, **kwargs):
            result = real(*args, **kwargs)
            what = args[0] if args and isinstance(args[0], str) else name
            if not result.ok:
                self.add("refused", "%s %s %s" % (what, result.reason, dict(result.params)))
            elif result.info.get("warnings"):
                self.add("warning", "%s %s" % (what, result.info["warnings"]))
            self.note_journal(session.character)
            return result
        return call

    def _head(self, facts):
        lines = ["%s (%s)" % (about.app_name(), version.VERSION), "Windows %s (%s)" % (platform.release(), platform.version()),
                 "written %s" % time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.clock()))]
        return lines + ["%s: %s" % (k, scrub(v, self.roots)) for k, v in facts]

    def write(self, folder, facts=()):
        """Append to the file of today; the older files past KEEP are removed. A log that cannot be written is silent
        (the program must not fail because of its log)."""
        fresh, self.written = self.events[self.written:], len(self.events)
        lines = ["=" * 60] + self._head(facts) + ["--- journal (%d)" % len(self.journal)]
        lines += [scrub(x, self.roots) for x in self.journal]
        lines += ["--- refusals, warnings, errors (%d new)" % len(fresh)] + fresh
        path = os.path.join(folder, PREFIX + time.strftime("%Y-%m-%d", time.localtime(self.clock())) + SUFFIX)
        try:
            os.makedirs(folder, exist_ok=True)
            with io.open(path, "a", encoding="utf-8", newline="\r\n", errors="backslashreplace") as f:
                f.write("\n".join(lines) + "\n\n")
            old = sorted(n for n in os.listdir(folder) if n.startswith(PREFIX) and n.endswith(SUFFIX))
            for name in old[:-KEEP]:
                os.remove(os.path.join(folder, name))
        except OSError:
            return ""
        return path
