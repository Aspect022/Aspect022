"""Tiny pixel-art toolkit: a pixel font and a grid that turns into compact SVG."""
from collections import defaultdict

FONT = {k: v.split() for k, v in {
    "A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "011 100 100 100 011", "D": "110 101 101 101 110",
    "E": "111 100 110 100 111", "F": "111 100 110 100 100", "G": "011 100 101 101 011", "H": "101 101 111 101 101",
    "I": "111 010 010 010 111", "J": "001 001 001 101 010", "K": "101 101 110 101 101", "L": "100 100 100 100 111",
    "M": "10001 11011 10101 10001 10001", "N": "1001 1101 1011 1001 1001", "O": "111 101 101 101 111",
    "P": "110 101 110 100 100", "Q": "111 101 101 111 001", "R": "110 101 110 101 101", "S": "011 100 010 001 110",
    "T": "111 010 010 010 010", "U": "101 101 101 101 111", "V": "101 101 101 101 010", "W": "10001 10001 10101 11011 10001",
    "X": "101 101 010 101 101", "Y": "101 101 010 010 010", "Z": "111 001 010 100 111",
    "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "110 001 010 100 111", "3": "110 001 010 001 110",
    "4": "101 101 111 001 001", "5": "111 100 110 001 110", "6": "011 100 111 101 111", "7": "111 001 010 010 010",
    "8": "111 101 010 101 111", "9": "111 101 111 001 110", " ": "00 00 00 00 00", ".": "0 0 0 0 1", ",": "00 00 00 01 10",
    ":": "0 1 0 1 0", "-": "000 000 111 000 000", "_": "000 000 000 000 111", "+": "000 010 111 010 000",
    "/": "001 001 010 100 100", "(": "01 10 10 10 01", ")": "10 01 01 01 10", "&": "010 101 010 101 011",
    "'": "1 1 0 0 0", "#": "101 111 101 111 101", ">": "100 010 001 010 100", "*": "000 101 010 101 000",
    "°": "11 11 00 00 00", "%": "101 001 010 100 101",
}.items()}


def width(s):
    return sum(len(FONT[c][0]) + 1 for c in s) - 1


class Layer:
    def __init__(self):
        self.px = {}

    def dot(self, x, y, c):
        if c is None:
            self.px.pop((x, y), None)
        else:
            self.px[x, y] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c), self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c), self.rect(x + w - 1, y, 1, h, c)

    def text(self, x, y, s, c):
        for ch in s:
            for j, row in enumerate(FONT[ch]):
                for i, b in enumerate(row):
                    if b == "1":
                        self.dot(x + i, y + j, c)
            x += len(FONT[ch][0]) + 1

    def sprite(self, x, y, rows, pal):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal:
                    self.dot(x + i, y + j, pal[ch])

    def svg(self):
        rows = defaultdict(list)
        for x, y in sorted(self.px, key=lambda p: (p[1], p[0])):
            c, row = self.px[x, y], rows[y]
            if row and row[-1][0] + row[-1][1] == x and row[-1][2] == c:
                row[-1][1] += 1
            else:
                row.append([x, 1, c])
        boxes, open_ = [], {}
        for y in sorted(rows):
            now = {}
            for x, w, c in rows[y]:
                b = open_.get((x, w, c))
                if b and b[1] + b[3] == y:
                    b[3] += 1
                else:
                    b = [x, y, w, 1, c]
                    boxes.append(b)
                now[x, w, c] = b
            open_ = now
        paths = defaultdict(str)
        for x, y, w, h, c in boxes:
            paths[c] += f"M{x} {y}h{w}v{h}h-{w}z"
        return "".join(f'<path fill="{c}" d="{d}"/>' for c, d in paths.items())


def layer(draw, cls="", style=""):
    art = Layer()
    draw(art)
    return f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{art.svg()}</g>'
