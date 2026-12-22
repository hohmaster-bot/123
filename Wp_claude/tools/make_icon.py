"""Package 80 part B: the program's own simple icon (a round flask with a red liquid), drawn here and written as an ICO
file with PNG pictures of several sizes. Not a known brand.
  python Wp_claude/tools/make_icon.py <out.ico>   (needs PySide6)"""
import os
import struct
import sys

SIZES = (16, 24, 32, 48, 64, 128, 256)


def picture(size):
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
    from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 64.0, size / 64.0)
    flask = QPainterPath()
    flask.moveTo(26, 6)
    flask.lineTo(26, 22)
    flask.cubicTo(14, 27, 8, 35, 8, 43)
    flask.cubicTo(8, 54, 19, 61, 32, 61)
    flask.cubicTo(45, 61, 56, 54, 56, 43)
    flask.cubicTo(56, 35, 50, 27, 38, 22)
    flask.lineTo(38, 6)
    p.fillPath(flask, QColor("#e9eef5"))
    p.save()
    p.setClipPath(flask)
    p.fillRect(QRectF(0, 37, 64, 30), QColor("#c0392b"))        # the liquid
    p.fillRect(QRectF(0, 37, 64, 3), QColor("#e05a4a"))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 90))
    p.drawEllipse(QPointF(20, 46), 4, 6)
    p.restore()
    pen = QPen(QColor("#2b3a4f"), 4)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.drawPath(flask)
    pen.setWidth(5)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    p.drawLine(QPointF(22, 6), QPointF(42, 6))                  # the rim
    p.end()
    data = QByteArray()
    buf = QBuffer(data)
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    buf.close()
    return bytes(data)


def write(path, pictures):
    """ICO: a header, one 16-byte entry per picture, then the PNG data."""
    head = struct.pack("<HHH", 0, 1, len(pictures))
    offset = len(head) + 16 * len(pictures)
    entries, blob = b"", b""
    for size, data in pictures:
        side = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(data), offset + len(blob))
        blob += data
    with open(path, "wb") as f:
        f.write(head + entries + blob)


def main(out):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication.instance() or QGuiApplication([])
    write(out, [(s, picture(s)) for s in SIZES])
    del app


if __name__ == "__main__":
    main(sys.argv[1])
