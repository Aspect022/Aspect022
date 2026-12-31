"""Draw my pixel-art room as three SVG slices that sit side by side in the README.

update_room.py collects the data and calls build() once per slice:
    left    window with the weather, the cat, the TV
    middle  neon sign, me, the monitor scrolling my commits, the kitten
    right   trophies, and one book per public repo coloured by language
"""
import random

from pixels import FONT, layer, width

W, H = 280, 120
SLICES = {"left": (0, 92), "middle": (92, 140), "right": (232, 48)}
INK, LIT, AMB, CY, CO, GR, PU = "#0B0F1F", "#FFD27A", "#F29E4C", "#00D9FF", "#FF6B4A", "#3DFFA2", "#B08CFF"
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
WX, WY, WW, WH = 12, 12, 70, 48  # window glass
SX, SY, SW, SH = 136, 21, 90, 46  # monitor screen
BOOK = {"Python": "#3E8ED0", "TypeScript": "#B08CFF", "JavaScript": "#F2B632", "HTML": "#FF6B4A", "Java": "#D9503F", "Jupyter Notebook": "#F29E4C", "C#": "#3DBB7A"}


def view(a, weather, day):
    grey = weather in ("clouds", "fog", "rain", "storm", "snow")
    if day:
        bands = ["#6E86A6", "#8CA2BC", "#AEBED0"] if grey else ["#4AA3DF", "#7CC4EC", "#C4E6F2"]
        far, near, lit = ("#7C8DA8", "#56657F", "#8FA0B8") if grey else ("#8FB4D0", "#4F7596", "#BFE3F0")
    else:
        bands = ["#141A30", "#1E2540", "#2C3452"] if grey else ["#0D1330", "#241F52", "#6A3563"]
        far, near, lit = "#262A4C", "#14182F", LIT
    for y in range(WH):
        f = y / WH * 2
        k = min(int(f), 1)
        f = max(0, (f - k - 0.4) / 0.6)
        for x in range(WW):
            a.dot(WX + x, WY + y, bands[k + 1] if f * 16 > BAYER[y % 4][x % 4] + 0.5 else bands[k])
    r = random.Random(4)
    if not grey:
        if not day:
            for _ in range(22):
                a.dot(WX + r.randrange(WW), WY + r.randrange(26), r.choice(["#7C86B8", "#C9D2F0"]))
        c, c2 = ("#FFE58A", "#F2B632") if day else ("#F6E7C1", "#D9B98C")
        for y in range(-5, 6):
            for x in range(-5, 6):
                if x * x + y * y <= 27:
                    a.dot(WX + 15 + x, WY + 11 + y, c if (x + 2) ** 2 + (y + 1) ** 2 <= 24 else c2)
    for col, lo, hi in ((far, 14, 27), (near, 7, 19)):
        x = 0
        while x < WW:
            w, h = min(r.randint(6, 12), WW - x), r.randint(lo, hi)
            a.rect(WX + x, WY + WH - h, w, h, col)
            if col == near:
                for j in range(WY + WH - h + 2, WY + WH - 1, 3):
                    for i in range(WX + x + 1, WX + x + w - 1, 2):
                        if r.random() < 0.3:
                            a.dot(i, j, lit)
            x += w
    # Vidhana Soudha: long colonnade, corner domes, the big dome in the middle
    vx, base = WX + 5, WY + WH
    wall, shade = ("#B9C4D2" if grey else "#E6DCC4", "#8493A8" if grey else "#B3A078") if day else ("#5A5A80", "#3A3B5E")
    a.rect(vx, base - 11, 33, 11, wall), a.rect(vx - 1, base - 12, 35, 1, shade), a.rect(vx + 11, base - 16, 11, 5, wall)
    for i in range(1, 33, 3):
        a.rect(vx + i, base - 9, 1, 7, shade if day else (LIT if i % 2 else shade))
    for x0, w0 in ((vx, 5), (vx + 28, 5)):
        a.rect(x0, base - 14, w0, 2, wall), a.rect(x0 + 1, base - 16, w0 - 2, 2, wall), a.rect(x0 + w0 // 2, base - 18, 1, 2, shade)
    a.rect(vx + 11, base - 17, 11, 1, shade), a.rect(vx + 12, base - 20, 9, 3, wall), a.rect(vx + 13, base - 22, 7, 2, wall), a.rect(vx + 14, base - 23, 5, 1, wall)
    a.rect(vx + 18, base - 22, 2, 5, shade), a.rect(vx + 16, base - 27, 1, 4, shade), a.dot(vx + 16, base - 28, LIT)


def metro(a):  # Namma Metro, purple line
    for x in (0, 9, 18):
        a.rect(x, WY + 36, 8, 5, "#7B3FA0"), a.rect(x, WY + 40, 8, 1, "#C9D2F0"), a.rect(x + 1, WY + 37, 2, 2, LIT), a.rect(x + 5, WY + 37, 2, 2, LIT)
    a.rect(8, WY + 39, 1, 1, INK), a.rect(17, WY + 39, 1, 1, INK), a.dot(25, WY + 39, "#FFF3C4")


def viaduct(day):
    c, d = ("#8593A8", "#64728A") if day else ("#34385C", "#23264A")
    def draw(a):
        a.rect(WX, WY + 41, WW, 2, c), a.rect(WX, WY + 42, WW, 1, d)
        for x in range(WX + 6, WX + WW, 16):
            a.rect(x, WY + 43, 2, WH - 43, d)
    return draw


def sky_layers(weather, day):
    out = []
    r = random.Random(9)
    cloud = "#D6DFE8" if day else "#4A5578"
    if weather == "clear":
        cloud = "#EAF6FB" if day else "#3A3566"

    def puff(x, y, w):
        def d(a):
            for dy, inset in ((0, w // 3), (1, w // 5), (2, 1), (3, 0), (4, 2)):
                a.rect(x + inset, y + dy, w - 2 * inset, 1, cloud)
        return d
    for i in range(1 if weather == "clear" else 4):
        out.append(layer(puff(0, WY + 4 + i * 4 % 13, 17 + i * 4), "cl", f"animation-delay:-{i * 13 + 9}s"))
    if weather in ("rain", "storm"):
        def drops(a):
            for _ in range(46):
                x, y = WX + r.randrange(WW + 12), r.randrange(WH)
                for off in (0, WH):
                    for j in range(3):
                        a.dot(x - j // 2, WY - WH + y + off + j, "#8FB8DC")
        out += [layer(drops, "rain"), layer(drops, "rain", "animation-delay:-.37s;animation-duration:.9s")]
    if weather == "storm":
        out.append(layer(lambda a: (a.rect(WX, WY, WW, 30, "#8E97C8"), a.sprite(WX + 34, WY + 8, ["..ll", ".ll.", "llll", "..l.", ".ll.", ".l..", "l..."], {"l": "#FFF3C4"})), "bolt"))
    if weather == "snow":
        def flakes(a):
            for _ in range(34):
                x, y = WX + r.randrange(WW), r.randrange(WH)
                for off in (0, WH):
                    a.dot(x, WY - WH + y + off, "#FFFFFF")
        out += [layer(flakes, "snow"), layer(flakes, "snow", "animation-duration:9s;animation-delay:-3s")]
    if weather == "fog":
        def mist(a):
            for y in range(WY + 10, WY + WH):
                for x in range(WX - 8, WX + WW + 8):
                    if (x + y * 2) % 4 < 2 and (y // 5) % 2:
                        a.dot(x, y, "#AEBED0" if day else "#5A6488")
        out.append(layer(mist, "mist"))
    return "".join(out)


def shell(a):
    a.rect(0, 0, W, 94, "#2E2747")
    for x in range(0, W, 10):  # wallpaper
        for y in range(3 + (x // 10 % 2) * 5, 92, 10):
            a.dot(x + 4, y, "#3B3259"), a.dot(x + 5, y + 1, "#3B3259"), a.dot(x + 3, y + 1, "#3B3259")
    a.rect(0, 0, W, 2, "#1F1A33")
    a.rect(0, 90, W, 4, "#4A3F6B"), a.rect(0, 90, W, 1, "#5E5185"), a.rect(0, 94, W, 1, "#1F1A33")
    a.rect(0, 95, W, 25, "#6B4038")
    for j, y in enumerate(range(95, 120, 5)):
        a.rect(0, y + 4, W, 1, "#54302C")
        for x in range((j * 23) % 40, W, 40):
            a.rect(x, y, 1, 4, "#54302C"), a.rect(x + 9, y + 1, 12, 1, "#7A4C40")
    a.rect(96, 105, 118, 10, "#2B5A70"), a.rect(98, 106, 114, 8, "#3A7A8C")  # rug
    for x in range(101, 210, 7):
        a.sprite(x, 108, [".r.", "rrr", ".r."], {"r": LIT if (x // 7) % 2 else CO})


def window_frame(a):
    a.frame(WX - 3, WY - 3, WW + 6, WH + 6, "#8A5A48"), a.frame(WX - 2, WY - 2, WW + 4, WH + 4, "#B07A5C"), a.frame(WX - 1, WY - 1, WW + 2, WH + 2, "#5E3A34")
    a.rect(WX + WW // 2 - 1, WY, 2, WH, "#B07A5C"), a.rect(WX + WW // 2 + 1, WY, 1, WH, "#5E3A34")
    a.rect(WX - 6, 62, WW + 12, 3, "#C48E6A"), a.rect(WX - 6, 65, WW + 12, 1, "#5E3A34")
    for x0, d in ((WX - 6, 1), (WX + WW + 5, -1)):  # curtains
        for i in range(9):
            h = 53 - i * 2 if i > 4 else 54
            a.rect(x0 + i * d, 7, 1, h, ["#A8382F", "#D9503F", "#D9503F", "#B8453A"][i % 4])
    a.rect(WX - 9, 5, WW + 18, 2, "#8A6448"), a.rect(WX - 10, 4, 2, 4, LIT), a.rect(WX + WW + 8, 4, 2, 4, LIT)


PAD = [  # neon game controller: o outline, d d-pad, 1-4 buttons
    "......oooo.........oooo......",
    "....oo....ooooooooo....oo....",
    "...o.....................o...",
    "..o.....d............1....o..",
    ".o......d.................o..",
    ".o....ddddd....ss..2...3...o.",
    ".o......d..................o.",
    "o.......d............4......o",
    "o...........................o",
    "o.........ooooooooo.........o",
    "o........o.........o........o",
    "o.......o...........o.......o",
    ".o.....o.............o.....o.",
    "..oo.oo...............oo.oo..",
    "....o...................o....",
]


def neon_sign(a):
    a.rect(98, 2, 1, 6, "#5A6488"), a.rect(125, 2, 1, 6, "#5A6488")
    a.rect(93, 8, 38, 23, "#1F1A33"), a.frame(93, 8, 38, 23, "#4A3F6B")


def neon_pad(lit):
    pal = {"o": CY, "d": "#EAF6FB", "s": "#8FA6B5", "1": GR, "2": PU, "3": CO, "4": LIT}
    pal = pal if lit else {k: "#2B5A70" if k == "o" else v for k, v in pal.items()}
    return lambda a: a.sprite(97, 12, PAD, pal)


HEART = [".h.h.", "hhhhh", "hhhhh", ".hhh.", "..h.."]


def heart(x, y):
    return lambda a: a.sprite(x, y, HEART, {"h": "#FF5F7E"})


def fairy(odd):
    def d(a):
        for i, x in enumerate(range(136, 232, 6)):
            y = 4 + [0, 2, 3, 3, 2, 0][i % 6]
            if not odd:
                a.rect(x, y, 6, 1, "#1F1A33")
            if i % 2 == odd:
                a.rect(x + 2, y + 1, 2, 3, [LIT, CO, CY, PU][(i // 2) % 4])
    return d


def kitten(up):
    def d(a):  # black and white kitten riding the robot vacuum
        a.sprite(0, 103, ["k...k.....t", "kkkkk....." + ("t" if up else "."), "kekek....t.", "kwnwk...kt.", ".wwkkkkkkk.", ".wkkkkkkkk.", ".wwkkkkwkk."] if up else
                 [".k...k.....", ".kkkkk....t", ".kekek...tt", ".kwnwk..kt.", ".wwkkkkkkk.", ".wkkkkkkkk.", ".wwkkkkwkk."], {"k": "#1A1426", "e": GR, "w": "#F4F8FA", "n": "#E57A8A", "t": "#1A1426"})
        a.rect(-1, 110, 14, 2, "#C9D2F0"), a.rect(-2, 112, 16, 2, "#8FA6B5"), a.rect(-1, 114, 14, 1, INK), a.dot(12, 111, GR if up else CO)
    return d


def furniture(a):
    # plant
    a.sprite(5, 72, ["....g...g....", ".gg.gg.gg.gg.", "..gGgg.gGgg..", "gg.gGgggGg.gg", ".gGg.gGg.gGg.", "..gGggGggGg..", "...gGgGgGg...", "....gGGGg...."], {"g": "#3DBB7A", "G": "#1F7A55"})
    a.rect(6, 80, 11, 2, "#D9805A"), a.rect(7, 82, 9, 13, "#B8603F"), a.rect(7, 82, 2, 13, "#D9805A"), a.rect(8, 95, 7, 2, "#8A4430")
    # TV and console
    a.rect(30, 90, 50, 3, "#8A5A48"), a.rect(30, 93, 50, 9, "#6B4438"), a.rect(33, 95, 20, 5, "#4A2D28"), a.rect(57, 95, 20, 5, "#4A2D28"), a.rect(42, 97, 3, 1, LIT), a.rect(66, 97, 3, 1, LIT), a.rect(32, 102, 3, 3, INK), a.rect(75, 102, 3, 3, INK)
    a.rect(36, 71, 29, 19, "#4A5070"), a.rect(36, 71, 29, 1, "#6B7296"), a.rect(38, 73, 20, 15, INK), a.rect(60, 75, 3, 3, LIT), a.rect(60, 80, 3, 3, "#8FA6B5"), a.rect(60, 85, 3, 1, INK)
    a.rect(68, 87, 9, 3, "#C9D2F0"), a.dot(70, 88, CO), a.dot(72, 88, GR)
    # desk
    a.rect(90, 80, 140, 3, "#C48E6A"), a.rect(90, 83, 140, 1, "#7A4C40"), a.rect(93, 84, 4, 25, "#8A5A48"), a.rect(223, 84, 4, 25, "#8A5A48"), a.rect(96, 84, 1, 25, "#6B4438"), a.rect(226, 84, 1, 25, "#6B4438")
    # monitor
    a.rect(SX - 3, SY - 3, SW + 6, SH + 7, "#3A4060"), a.rect(SX - 2, SY - 2, SW + 4, SH + 5, "#14182A"), a.rect(SX, SY, SW, SH, "#0D1420")
    a.rect(SX + SW // 2 - 4, SY + SH + 4, 8, 7, "#3A4060"), a.rect(SX + SW // 2 - 12, 78, 24, 2, "#4A5070")
    # keyboard, mug
    a.rect(127, 78, 29, 2, "#C9D2F0"), a.rect(128, 78, 27, 1, "#8FA6B5")
    a.rect(212, 74, 6, 6, "#EAF6FB"), a.rect(218, 75, 2, 1, "#EAF6FB"), a.rect(219, 76, 1, 2, "#EAF6FB"), a.rect(218, 78, 1, 1, "#EAF6FB"), a.rect(213, 76, 4, 2, CO)
    # PC
    a.rect(198, 86, 19, 24, "#1A1D30"), a.frame(198, 86, 19, 24, "#4A5070"), a.rect(200, 88, 11, 20, "#0D1420"), a.rect(213, 89, 2, 2, GR)


def shelf(books):
    def d(a):
        x0, w = 236, 40
        a.rect(x0, 22, w, 82, "#6B4438"), a.rect(x0 + 2, 24, w - 4, 78, "#3A2430"), a.rect(x0, 20, w, 2, "#C48E6A")
        # four hackathon podiums
        for x, c, c2 in ((238, "#C3CEDC", "#7584A0"), (247, LIT, "#C98A2B"), (257, LIT, "#C98A2B"), (267, "#D98A5A", "#8A4A2C")):
            a.sprite(x, 11, ["ccccccc", "c.ccd.c", ".cccdc.", "..ccd..", "...d...", "..ddd..", "kkkkkkk", "kkkkkkk", "kkkkkkk"], {"c": c, "d": c2, "k": "#2B1A28"})
        r = random.Random(3)
        cols = [BOOK.get(k, "#8FA6B5") for k, n in sorted(books.items(), key=lambda kv: -kv[1]) for _ in range(n)]
        rows = max(5, -(-len(cols) // 13))
        gap = 78 // rows
        per = -(-len(cols) // rows)
        for i in range(rows):
            base = 24 + (i + 1) * gap - 2
            a.rect(x0 + 2, base, w - 4, 2, "#8A5A48")
            step = 2 if per > 11 else 3
            for j, c in enumerate(cols[i * per:(i + 1) * per]):
                h = r.randint(gap - 9, gap - 4)
                x = x0 + 3 + j * step + (j // 5 if step == 2 else 0)
                a.rect(x, base - h, step, h, c)
                a.rect(x + step - 1, base - h, 1, h, "#1F1426")
                a.dot(x, base - h + 2, "#F6EFDC")
    return d


def me(a, f):
    pal = {"h": "#1A1426", "H": "#33284A", "s": "#E8B48C", "S": "#C98F6B", "p": CY, "r": "#D9503F", "d": "#A8382F", "j": "#2B3A66", "c": "#1F2338", "C": CO, "w": "#F4F8FA", "e": INK}
    a.sprite(96, 63, ["CCCC.", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC", "ccccC"], pal)
    a.rect(96, 84, 22, 4, "#1F2338"), a.rect(96, 87, 22, 1, CO), a.rect(106, 88, 3, 12, "#4A5070"), a.rect(98, 100, 19, 2, "#4A5070"), a.rect(98, 102, 3, 3, INK), a.rect(114, 102, 3, 3, INK)
    a.sprite(103, 46 + f, ["...hhhhhh...", ".hhhhhHhhhh.", "hhhHhhhhhhhh", "hhhhhhhhhhhh", "hhppphhhhsh.", "hpppphssesss", "hpppphssssss", "hhppphssssS.", ".hhhhsssSs..", "...sssss....", "...sss......"], pal)
    a.rect(105, 45 + f, 6, 1, CY)
    a.sprite(101, 57, ["..rrrrrrr...", ".rrrrrrrrr..", "rrrrrrrrrrr.", "rrrrdrrrrrr.", "rrrrdrrrrrr.", "rrrrdrrrrrr.", "rrrrrdrrrrr.", "rrrrrddrrrr."], pal)
    a.rect(101, 65, 11, 19, "#D9503F"), a.rect(101, 82, 11, 2, "#A8382F")
    a.rect(107, 65, 5, 8, "#D9503F"), a.rect(106, 65, 1, 9, "#A8382F")
    a.rect(108, 73, 16, 4, "#D9503F"), a.rect(107, 77, 16, 1, "#A8382F"), a.rect(124, 74 + f, 4, 3, "#E8B48C"), a.rect(127, 76 + f, 3, 1, "#E8B48C")
    a.rect(103, 84, 20, 5, "#2B3A66"), a.rect(118, 89, 5, 15, "#2B3A66"), a.rect(118, 104, 8, 3, "#F4F8FA"), a.rect(118, 106, 8, 1, CO)


def cat(blink):
    def d(a):
        pal = {"o": "#F29E4C", "d": "#C9702F", "w": "#FFF3DC", "e": "#1F7A55" if not blink else "#C9702F", "n": "#E57A8A"}
        a.sprite(56, 45, [
            "....o....o.....", "....oo..oo.....", "....odoodo.....", "....oooooo.....", "....oeooeo.....", "....owwnwo.....", ".....wwww......",
            "....oowwoo.....", "...doowwoo.....", "..odoowwooo....", "..oodowwooo....", "..dooowwooo....", "..oodoowooo....", "..doooooooo....", "..odoooooo.....", "..oowwowwo.....", "...wwwwww......"], pal)
    return d


def tail(up):
    def d(a):
        c, e = "#F29E4C", "#C9702F"
        if up:
            a.sprite(65, 60, ["ccc...", ".ccc..", "...cc.", "....c.", "....ce", ".....e", ".....w"], {"c": c, "e": e, "w": "#FFF3DC"})
        else:
            a.sprite(65, 60, ["ccc...", ".ccc..", "..cc..", "..cc..", "..ce..", ".ce...", ".w...."], {"c": c, "e": e, "w": "#FFF3DC"})
    return d


ORANGE = {"o": "#F29E4C", "d": "#C9702F", "w": "#FFF3DC", "e": "#1F7A55", "n": "#E57A8A", "x": "#5E3A34"}
STRIDE = [
    "o..............o.o.", "oo.............ooo.", ".o............ooooo", ".oo...........ooeoo", "..o...........oowwn", "..oodoodoodoooooww.",
    "...ooodoodooooooo..", "...oooooooooooow...", "...ooowwwwwwoooo...",
]
LEGS = [["...oo.oo....oo.oo..", "..oo...oo..oo...oo.", "..w.....w..w.....w."], ["....ooo......ooo...", "....ooo......ooo...", "....w.w......w.w..."]]
CURLED = [
    ".....ooooo.......", "...oodoodoo..o.o.", "..odoodooodo.ooo.", ".oodoodoooodooooo", ".oooooooooodoxoxo", ".ooooooooooowwnww", "dddddooooooowwww.", ".wddddddooooooo..",
]
STRETCH = [
    ".o...............", ".oo..............", "..o..ooo.........", "...oodooo...o.o..", "...ooodoodo.ooo..", "...oooodoodooooo.", "...ooo.oodooooeoo",
    "...oo...ooooowwn.", "...oo....oooooww.", "...ww...oooooww..",
]


def flip(rows):
    return [row[::-1] for row in rows]


def cat_life():
    """One 48 second loop: sit, stroll, sit, hop on the warm TV, nap, stretch, stroll back.

    Each pose is a group that is only visible for its share of the loop (CSS classes c-*).
    """
    def pose(rows, x, y):
        return lambda a: a.sprite(x, y, rows, ORANGE)

    sit = layer(tail(True), "ab slow") + layer(tail(False), "ba slow") + layer(cat(False), "op") + layer(cat(True), "shut")
    left = layer(pose(flip(STRIDE + LEGS[0]), 0, 50), "ab step") + layer(pose(flip(STRIDE + LEGS[1]), 0, 50), "ba step")
    right = layer(pose(STRIDE + LEGS[0], 0, 50), "ab step") + layer(pose(STRIDE + LEGS[1], 0, 50), "ba step")
    nap = layer(pose(CURLED, 42, 63), "ab slow") + layer(pose([CURLED[0].replace("o", ".")] + CURLED[1:], 42, 63), "ba slow")
    zs = "".join(layer(lambda a, x=x, y=y: a.sprite(x, y, ["zzzz", "..z.", ".z..", "zzzz"], {"z": "#EAF6FB"}), "zz", f"animation-delay:-{i * 1.5}s") for i, (x, y) in enumerate(((61, 58), (65, 61))))
    return (
        f'<g class="c-sit">{sit}{layer(heart(66, 38), "hrt")}</g>'
        f'<g class="c-sit2"><g transform="translate(-44 0)">{sit}</g></g>'
        f'<g class="c-left"><g class="m-left">{left}</g></g>'
        f'<g class="c-right"><g class="m-right">{right}</g></g>'
        f'<g class="c-nap">{nap}{zs}</g>'
        f'<g class="c-str">{layer(pose(STRETCH, 42, 61))}</g>'
        f'<g class="c-back"><g class="m-back">{right}</g></g>'
    )


def clean(s):
    s = "".join(c if c in FONT else " " for c in s.upper().replace("`", "'"))
    return " ".join(s.split())


def commit_lines(commits):
    """Rows of (text, colour, has a prompt) for the monitor."""
    fit, rows = SW - 8, []
    for repo, msg in commits:
        name = clean(repo)
        while width(name) > fit - 5:
            name = name[:-1]
        rows.append((name, CY, True))
        row, out = "", []
        for w in clean(msg).split():
            while width(w) > fit:
                w = w[:-1]
            if width(f"{row} {w}".strip()) > fit:
                out.append(row)
                row = w
            else:
                row = f"{row} {w}".strip()
        out.append(row)
        if len(out) > 2:
            out = out[:2]
            while width(out[1] + "..") > fit:
                out[1] = out[1][:-1]
            out[1] = out[1].rstrip() + ".."
        rows += [(o, "#C9D8E4", False) for o in out] + [("", "", False)]
    return rows


CSS = """
.ab{animation:ab 1s steps(1) infinite}.ba{animation:ab 1s steps(1) -.5s infinite;opacity:0}@keyframes ab{0%{opacity:1}50%,100%{opacity:0}}
.type{animation-duration:.5s}.ba.type{animation-delay:-.25s}.slow{animation-duration:2.6s}.ba.slow{animation-delay:-1.3s}
.op{animation:op 4s steps(1) infinite}@keyframes op{0%{opacity:1}94%{opacity:0}98%{opacity:1}}
.shut{animation:sh 4s steps(1) infinite;opacity:0}@keyframes sh{0%{opacity:0}94%{opacity:1}98%{opacity:0}}
.rain{animation:rain .7s steps(16) infinite}@keyframes rain{from{transform:translate(8px,0)}to{transform:translate(0,48px)}}
.snow{animation:snow 6s steps(48) infinite}@keyframes snow{to{transform:translateY(48px)}}
.mist{animation:mist 8s steps(8) infinite alternate}@keyframes mist{to{transform:translateX(8px)}}
.bolt{animation:bolt 6s steps(1) infinite;opacity:0}@keyframes bolt{0%{opacity:0}60%{opacity:.9}61.5%{opacity:0}63%{opacity:.6}64%{opacity:0}}
.cl{animation:cl 52s steps(104) infinite}@keyframes cl{from{transform:translateX(-22px)}to{transform:translateX(82px)}}
.rgb{animation:rgb 6s steps(12) infinite}@keyframes rgb{to{filter:hue-rotate(360deg)}}
.step{animation-duration:.6s}.ba.step{animation-delay:-.3s}
.c-sit{animation:c-sit 48s steps(1) infinite}@keyframes c-sit{0%{opacity:1}22%{opacity:0}91%{opacity:1}}
.c-left{animation:c-left 48s steps(1) infinite;opacity:0}@keyframes c-left{0%{opacity:0}22%{opacity:1}34%{opacity:0}}
.c-sit2{animation:c-sit2 48s steps(1) infinite;opacity:0}@keyframes c-sit2{0%{opacity:0}34%{opacity:1}46%{opacity:0}}
.c-right{animation:c-right 48s steps(1) infinite;opacity:0}@keyframes c-right{0%{opacity:0}46%{opacity:1}56%{opacity:0}}
.c-nap{animation:c-nap 48s steps(1) infinite;opacity:0}@keyframes c-nap{0%{opacity:0}56%{opacity:1}82%{opacity:0}}
.c-str{animation:c-str 48s steps(1) infinite;opacity:0}@keyframes c-str{0%{opacity:0}82%{opacity:1}86%{opacity:0}}
.c-back{animation:c-back 48s steps(1) infinite;opacity:0}@keyframes c-back{0%{opacity:0}86%{opacity:1}91%{opacity:0}}
.m-left{animation:m-left 48s infinite}@keyframes m-left{0%,22%{transform:translateX(53px);animation-timing-function:steps(42)}34%,100%{transform:translateX(11px)}}
.m-right{animation:m-right 48s infinite}@keyframes m-right{0%,46%{transform:translate(11px,0);animation-timing-function:steps(29)}54.6%{transform:translate(40px,0);animation-timing-function:steps(3)}55.2%{transform:translate(41px,-3px);animation-timing-function:steps(6)}56%,100%{transform:translate(42px,9px)}}
.m-back{animation:m-back 48s infinite}@keyframes m-back{0%,86%{transform:translate(42px,9px);animation-timing-function:steps(6)}86.8%{transform:translate(44px,-3px);animation-timing-function:steps(3)}87.4%{transform:translate(45px,0);animation-timing-function:steps(9)}91%,100%{transform:translate(54px,0)}}
.zz{animation:zz 3s steps(8) infinite}@keyframes zz{from{transform:translate(0,0);opacity:1}to{transform:translate(4px,-10px);opacity:0}}
.hrt{animation:hrt 4s steps(12) infinite;opacity:0}@keyframes hrt{0%{transform:translateY(0);opacity:1}45%{transform:translateY(-12px);opacity:1}50%,100%{transform:translateY(-12px);opacity:0}}
.tr{animation:tr 24s infinite;transform:translateX(-30px)}@keyframes tr{0%,20%{transform:translateX(-20px);animation-timing-function:steps(110)}60%,100%{transform:translateX(90px)}}
.vac{animation:vac 26s infinite;transform:translateX(150px)}@keyframes vac{0%{transform:translateX(100px);animation-timing-function:steps(112)}46%{transform:translateX(212px)}50%{transform:translateX(212px);animation-timing-function:steps(112)}96%,100%{transform:translateX(100px)}}
.neon{animation:neon 8s steps(1) infinite}@keyframes neon{0%{opacity:1}60%{opacity:0}61%{opacity:1}63%{opacity:0}65%{opacity:1}}
.st{animation:st 2.4s steps(6) infinite}@keyframes st{from{transform:translateY(0);opacity:.7}to{transform:translateY(-6px);opacity:0}}
"""


def build(data, part):
    x0, w = SLICES[part]
    day, scene, on = data["day"], data["scene"], data["lights"]
    rows = commit_lines(data["commits"]) or [("NOTHING YET", CY, True)]
    total = len(rows) * 7

    def log(a):
        for rep in range(1 + -(-(SH + 7) // total)):
            for i, (text, colour, prompt) in enumerate(rows):
                y = SY + 10 + i * 7 + rep * total
                if prompt:
                    a.text(SX + 3, y, ">", CO)
                if text:
                    a.text(SX + (8 if prompt else 4), y, text, colour)

    def bar(a):
        a.rect(SX, SY, SW, 8, "#1C2338")
        for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            a.rect(SX + 3 + i * 4, SY + 3, 2, 2, c)
        a.text(SX + 18, SY + 2, "GIT LOG", "#8FA6B5")

    def fans(a):
        for y in (90, 99):
            a.sprite(202, y, [".ccccc.", "c..c..c", "c..c..c", "ccc.ccc", "c..c..c", "c..c..c", ".ccccc."], {"c": CY})

    def game(f):
        return lambda a: (a.sprite(42 + f * 2, 75, ["..g..g..", ".gggggg.", "gg.gg.gg", "gggggggg", "g.g..g.g"], {"g": GR}), a.rect(47 + f * 3, 85, 4, 1, CY), a.rect(48 + f * 3, 82 - f, 1, 2, CO))

    parts = [layer(shell)]
    dark = f'<path fill="#070A1C" opacity=".62" d="M{x0} 0h{w}v{H}h-{w}z"/>'
    if part == "left":
        parts += [
            layer(furniture), "" if on else dark,
            f'<g clip-path="url(#w)">{layer(lambda a: view(a, scene, day))}{layer(viaduct(day))}{layer(metro, "tr")}{sky_layers(scene, day)}</g>',
            layer(window_frame),
            layer(game(0), "ab"), layer(game(1), "ba"),
            cat_life(),
        ]
    elif part == "middle":
        parts += [
            layer(furniture),
            layer(lambda a: me(a, 0), "ab type"), layer(lambda a: me(a, 1), "ba type"),
            layer(lambda a: (a.dot(214, 72, "#C9D2F0"), a.dot(215, 70, "#C9D2F0"), a.dot(214, 68, "#C9D2F0")), "st"),
            "" if on else dark,
            layer(neon_sign), layer(neon_pad(False)), layer(neon_pad(True), "neon"),
            f'<g clip-path="url(#s)">{layer(lambda a: a.rect(SX, SY, SW, SH, "#0D1420"))}{layer(log, "log")}{layer(bar)}</g>',
            layer(fans, "rgb"), layer(fairy(0), "" if on else "ab slow"), layer(fairy(1), "" if on else "ba slow"),
            f'<g class="vac">{layer(kitten(True), "ab")}{layer(kitten(False), "ba")}</g>',
        ]
    else:
        parts += [layer(shelf(data["books"])), "" if on else dark]

    title = {
        "left": f"A pixel-art window with the weather outside right now: {data['label'].lower()}. A cat that sits, strolls and naps on the TV.",
        "middle": "Me at my desk, my latest commits scrolling on the monitor, a kitten riding the robot vacuum",
        "right": "A bookshelf with four hackathon trophies and one book for every public repo",
    }[part]
    css = CSS + f".log{{animation:log {total / 6:.0f}s steps({total}) infinite}}@keyframes log{{to{{transform:translateY(-{total}px)}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} 0 {w} {H}" width="{w * 4}" height="{H * 4}" shape-rendering="crispEdges" role="img" aria-label="{title}"><title>{title}</title><style>{css}</style>'.replace("\n", "")
        + f'<defs><clipPath id="c"><path d="M2 0H{W - 2}V1H{W - 1}V2H{W}V{H - 2}H{W - 1}V{H - 1}H{W - 2}V{H}H2V{H - 1}H1V{H - 2}H0V2H1V1H2Z"/></clipPath><clipPath id="w"><rect x="{WX}" y="{WY}" width="{WW}" height="{WH}"/></clipPath><clipPath id="s"><rect x="{SX}" y="{SY}" width="{SW}" height="{SH}"/></clipPath></defs>'
        + f'<g clip-path="url(#c)">{"".join(parts)}</g></svg>'
    )
