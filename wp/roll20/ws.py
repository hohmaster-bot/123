"""A small websocket client (RFC 6455) for one local browser (package 86 R), the standard library only: text messages,
JSON in and out, a question has a number and its answer is the message with that number."""
import base64
import json
import os
import socket
import struct

HOST = "127.0.0.1"
TEXT, CONTINUED, CLOSE, PING, PONG = 1, 0, 8, 9, 10
FINAL, MASKED = 0x80, 0x80
SHORT, MIDDLE, LONG = 126, 126, 127


class Lost(OSError):
    """The other side is gone or does not speak this language."""


class Socket:
    def __init__(self, port, path, connect_s, answer_s):
        self.sock = socket.create_connection((HOST, int(port)), timeout=connect_s)
        self.number = 0
        try:
            self.sock.settimeout(answer_s)
            key = base64.b64encode(os.urandom(16)).decode("ascii")
            self.sock.sendall(("GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                               "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
                               % (path, HOST, int(port), key)).encode("ascii"))
            self.file = self.sock.makefile("rb")
            if b" 101 " not in self.file.readline():
                raise Lost("no websocket")
            while self.file.readline() not in (b"\r\n", b""):
                pass
        except BaseException:
            self.sock.close()
            raise

    def _frame(self, opcode, body):
        mask = os.urandom(4)
        n = len(body)
        if n < SHORT:
            size = bytes([MASKED | n])
        elif n < 0x10000:
            size = bytes([MASKED | MIDDLE]) + struct.pack(">H", n)
        else:
            size = bytes([MASKED | LONG]) + struct.pack(">Q", n)
        self.sock.sendall(bytes([FINAL | opcode]) + size + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(body)))

    def _read(self, n):
        data = self.file.read(n)
        if len(data) < n:
            raise Lost("closed")
        return data

    def _message(self):
        """The next text message, whole."""
        text = b""
        while True:
            first, second = self._read(2)
            n = second & 127
            if n == MIDDLE:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == LONG:
                n = struct.unpack(">Q", self._read(8))[0]
            data = self._read(n)
            opcode = first & 15
            if opcode == CLOSE:
                raise Lost("closed by the browser")
            if opcode == PING:
                self._frame(PONG, data)
                continue
            if opcode not in (TEXT, CONTINUED):
                continue
            text += data
            if first & FINAL:
                return json.loads(text.decode("utf-8"))

    def ask(self, method, params):
        """The answer to one question; events in between are passed over."""
        self.number += 1
        self._frame(TEXT, json.dumps({"id": self.number, "method": method, "params": params}).encode("utf-8"))
        while True:
            answer = self._message()
            if answer.get("id") == self.number:
                return answer

    def close(self):
        for thing in (getattr(self, "file", None), self.sock):
            try:
                if thing is not None:
                    thing.close()
            except OSError:
                pass
