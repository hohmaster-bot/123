"""The one thread that talks to the browser (package 86 R): a queue, so the window of the program is never blocked and
the throws keep their order. What happened stands in results; the state of the Roll20 window in state."""
import collections
import queue
import threading
import time

from wp.roll20 import client as cl
from wp.roll20 import page

THROW, OPEN, CHECK, STOP = "throw", "open", "check", "stop"
READ, TRY = "read", "try"               # package 95R: a line whose own message is read; the same for the button "Check"
FAILED = "failed"                       # the browser could not be started


class Worker(threading.Thread):
    def __init__(self, client, poll_s=None):
        super().__init__(daemon=True)
        self.client = client
        times = page.data()["times"]
        self.poll_s = times["poll_s"] if poll_s is None else poll_s
        self.stale_s = times["stale_s"]
        self.jobs = queue.Queue()
        self.results = collections.deque()       # (job, tag, Result)
        self.state = cl.CLOSED
        self.start()

    def put(self, job, lines=(), tag=None):
        self.jobs.put((job, tuple(lines), tag, time.monotonic()))

    def run(self):
        while True:
            try:
                job, lines, tag, when = self.jobs.get(timeout=self.poll_s)
            except queue.Empty:
                self._look()
                continue
            if job == STOP:
                self.client.close()
                return
            self.results.append((job, tag, self._do(job, lines, when)))
            self._look()

    def _do(self, job, lines, when):
        try:
            if job == OPEN:
                return cl.Result(cl.BUSY if self.client.open() == cl.BUSY else cl.OK, {})
            if time.monotonic() - when > self.stale_s:       # a throw of long ago is not a surprise later
                return cl.Result(cl.NO_TAB, {})
            if job in (READ, TRY):             # one line, as many rolls as there are boxes in it
                return self.client.read(lines[0], page.rolls_in(lines[0]))
            return self.client.throw(lines, look=job == CHECK)
        except Exception:                      # noqa: BLE001 - the thread never dies of a browser
            return cl.Result(FAILED if job == OPEN else cl.UNSURE, {})

    def _look(self):
        if not self.jobs.empty():
            return
        try:
            self.state = self.client.state()
        except Exception:                      # noqa: BLE001 - the thread never dies of a browser
            self.state = cl.CLOSED

    def stop(self, wait_s=2):
        self.put(STOP)
        self.join(wait_s)
