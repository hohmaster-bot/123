"""The two ways of talking to a browser of our own window (package 86 R): the Chromium family (Opera, Chrome, Edge:
its HTTP list of tabs and Runtime.evaluate) and Firefox (WebDriver BiDi). Both give: pages() = the tabs as (key,
address), evaluate(key, script) = the text the script returns, front(key), quit(), close(). A browser that does not
answer raises OSError or ValueError."""
import http.client
import json

from wp.roll20 import ws

CHROMIUM, FIREFOX = "chromium", "firefox"


class Chromium:
    def __init__(self, port, times):
        self.port, self.times = int(port), times

    def _get(self, path):
        conn = http.client.HTTPConnection(ws.HOST, self.port, timeout=self.times["connect_s"])
        try:
            conn.request("GET", path)
            answer = conn.getresponse()
            if answer.status != http.client.OK:
                raise ws.Lost("not a browser")
            return json.loads(answer.read().decode("utf-8"))
        except http.client.HTTPException as e:
            raise ws.Lost(str(e))
        finally:
            conn.close()

    def _path(self, address):
        return "/" + str(address).split("/", 3)[3]

    def _ask(self, address, method, params):
        sock = ws.Socket(self.port, self._path(address), self.times["connect_s"], self.times["answer_s"])
        try:
            return sock.ask(method, params)
        finally:
            sock.close()

    def pages(self):
        tabs = self._get("/json/list")
        if not isinstance(tabs, list):
            raise ws.Lost("not a browser")
        return [(t["webSocketDebuggerUrl"], str(t.get("url", ""))) for t in tabs
                if isinstance(t, dict) and t.get("type") == "page" and t.get("webSocketDebuggerUrl")]

    def evaluate(self, key, script):
        answer = self._ask(key, "Runtime.evaluate",
                           {"expression": script, "awaitPromise": True, "returnByValue": True})
        value = answer.get("result", {}).get("result", {}).get("value")
        if not isinstance(value, str):
            raise ws.Lost("no answer of the page")
        return value

    def front(self, key):
        """The window up again (a minimized one too) and the tab in front."""
        sock = ws.Socket(self.port, self._path(key), self.times["connect_s"], self.times["answer_s"])
        try:
            found = sock.ask("Browser.getWindowForTarget", {}).get("result", {}).get("windowId")
            if found is not None:
                sock.ask("Browser.setWindowBounds", {"windowId": found, "bounds": {"windowState": "normal"}})
            sock.ask("Page.bringToFront", {})
        finally:
            sock.close()

    def quit(self):
        address = self._get("/json/version")["webSocketDebuggerUrl"]
        self._ask(address, "Browser.close", {})

    def close(self):
        pass


class Firefox:
    """One session at a time: it is kept while the program runs and ended when it goes. session = the id of the last
    one, so that a program that was killed can take it up again."""

    def __init__(self, port, times, session="", keep=None):
        self.port, self.times, self.session, self.keep = int(port), times, session, keep
        self.sock = None

    def _open(self, path):
        return ws.Socket(self.port, path, self.times["connect_s"], self.times["answer_s"])

    def _connect(self):
        if self.sock is not None:
            return self.sock
        sock = self._open("/session")
        answer = sock.ask("session.new", {"capabilities": {}})
        if answer.get("type") == "success":
            self.session = str(answer.get("result", {}).get("sessionId", ""))
            if self.keep is not None:
                self.keep(self.session)
        else:                                  # the session of the last time is still there
            sock.close()
            if not self.session:
                raise ws.Lost("the browser is taken")
            sock = self._open("/session/%s" % self.session)
        self.sock = sock
        return sock

    def _ask(self, method, params):
        sock = self._connect()
        try:
            answer = sock.ask(method, params)
        except (OSError, ValueError):
            self.sock = None
            sock.close()
            raise
        if answer.get("type") != "success":
            raise ws.Lost(str(answer.get("error", "refused")))
        return answer.get("result", {})

    def pages(self):
        kept = self.sock is not None
        try:
            tree = self._ask("browsingContext.getTree", {"maxDepth": 0})
        except (OSError, ValueError):
            if not kept:
                raise
            tree = self._ask("browsingContext.getTree", {"maxDepth": 0})   # a list may be asked again, a throw never
        return [(c["context"], str(c.get("url", ""))) for c in tree.get("contexts", ())]

    def evaluate(self, key, script):
        got = self._ask("script.evaluate", {"expression": script, "target": {"context": key}, "awaitPromise": True})
        value = got.get("result", {}).get("value") if got.get("type") == "success" else None
        if not isinstance(value, str):
            raise ws.Lost("no answer of the page")
        return value

    def front(self, key):
        self._ask("browsingContext.activate", {"context": key})

    def new_window(self, address):
        """A browser that runs without a window gets one (a second Firefox of the same profile cannot be started)."""
        made = self._ask("browsingContext.create", {"type": "window"})["context"]
        self._ask("browsingContext.navigate", {"context": made, "url": address})

    def quit(self):
        self._ask("browser.close", {})
        self.close()

    def close(self):
        if self.sock is None:
            return
        try:
            self.sock.ask("session.end", {})
        except (OSError, ValueError):
            pass
        self.sock.close()
        self.sock = None
