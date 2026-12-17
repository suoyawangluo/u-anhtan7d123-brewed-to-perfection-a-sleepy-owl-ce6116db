import math, os, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)

FONT = {
"A": ["01110","10001","10001","11111","10001","10001","10001"],
"C": ["01110","10001","10000","10000","10000","10001","01110"],
"E": ["11111","10000","10000","11110","10000","10000","11111"],
"F": ["11111","10000","10000","11110","10000","10000","10000"],
"G": ["01110","10001","10000","10111","10001","10001","01111"],
"H": ["10001","10001","10001","11111","10001","10001","10001"],
"I": ["01110","00100","00100","00100","00100","00100","01110"],
"L": ["10000","10000","10000","10000","10000","10000","11111"],
"N": ["10001","11001","10101","10011","10001","10001","10001"],
"O": ["01110","10001","10001","10001","10001","10001","01110"],
"P": ["11110","10001","10001","11110","10000","10000","10000"],
"R": ["11110","10001","10001","11110","10100","10010","10001"],
"S": ["01111","10000","10000","01110","00001","00001","11110"],
"T": ["11111","00100","00100","00100","00100","00100","00100"],
"V": ["10001","10001","10001","10001","10001","01010","00100"],
"Z": ["11111","00001","00010","00100","01000","10000","11111"],
"0": ["01110","10001","10011","10101","11001","10001","01110"],
"1": ["00100","01100","00100","00100","00100","00100","01110"],
"3": ["11110","00001","00001","01110","00001","00001","11110"],
"!": ["00100","00100","00100","00100","00100","00000","00100"],
".": ["00000","00000","00000","00000","00000","00000","00100"],
" ": ["00000"] * 7,
"-": ["00000","00000","00000","01110","00000","00000","00000"],
}

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x, y, w, h, c):
    x, y, w, h = int(x*S), int(y*S), int(w*S), int(h*S)
    row = bytes(c) * max(0, w)
    for yy in range(max(0, y), min(H, y+h)):
        i = (yy * W + max(0, x)) * 3
        buf[i:i+len(row)] = row[:max(0, (min(W, x+w)-max(0, x))*3)]

def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        t = (yy/S - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t*t)
        rect(cx-dx, yy/S, dx*2, 1/S+0.6, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a, y, b-a, 1/S+0.6, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * S))
    for i in range(n+1):
        t = i / n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c)

def arc(cx, cy, r, a1, a2, w, c):
    n = 80
    prev = None
    for i in range(n+1):
        a = math.radians(a1 + (a2-a1)*i/n)
        p = (cx + r*math.cos(a), cy + r*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def text(x, y, s, scale, c, align="left"):
    w = len(s) * 6 * scale - scale
    if align == "center": x -= w/2
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    rect(x+col*scale, y+r*scale, scale, scale, c)
        x += 6 * scale
    return w

def heart(cx, cy, size, c, skew=0.45):
    # hilariously crooked: one lobe huge, the other small, tip bent sideways
    ellipse(cx-size*0.42, cy-size*0.28, size*0.46, size*0.34, c)
    ellipse(cx+size*0.38, cy-size*0.42, size*0.30, size*0.24, c)
    poly([(cx-size*0.86, cy-size*0.18), (cx+size*0.66, cy-size*0.30),
          (cx+size*skew, cy+size*0.85), (cx-size*0.15, cy+size*0.35)], c)

def scene():
    # cozy morning cafe
    rect(0, 0, 1024, 1024, (252, 226, 185))
    rect(0, 760, 1024, 264, (146, 92, 58))
    rect(0, 748, 1024, 18, (104, 62, 38))
    for x in range(0, 1024, 128):
        rect(x, 790, 4, 234, (128, 79, 49))
    # arched window with sunrise, left
    ellipse(150, 250, 118, 150, (255, 244, 205))
    rect(32, 250, 236, 300, (255, 244, 205))
    ellipse(150, 330, 62, 62, (255, 183, 84))
    rect(32, 470, 236, 80, (255, 205, 140))
    arc(150, 250, 118, 180, 360, 12, (146, 92, 58))
    line(32, 250, 32, 550, 12, (146, 92, 58)); line(268, 250, 268, 550, 12, (146, 92, 58))
    line(150, 105, 150, 550, 8, (146, 92, 58)); line(32, 400, 268, 400, 8, (146, 92, 58))
    # shelf with cups, right top
    rect(760, 210, 230, 14, (146, 92, 58))
    for i, col in enumerate([(214,84,74),(74,144,164),(240,180,70)]):
        x = 785 + i*70
        rect(x, 168, 46, 42, col); arc(x+52, 188, 14, -80, 80, 7, col)
    # sign
    line(760, 0, 760, 52, 6, (90, 60, 40))
    rect(600, 52, 320, 86, (104, 62, 38))
    rect(612, 64, 296, 62, (255, 244, 205))
    text(760, 84, "FIRST LATTE!", 3.4, (146, 62, 44), "center")

    # ---- tiny sleepy owl barista ----
    # ear tufts, ruffled
    poly([(300, 300), (255, 175), (360, 235), (330, 320)], (122, 78, 48))
    poly([(520, 300), (575, 180), (465, 235), (495, 320)], (122, 78, 48))
    poly([(330, 255), (310, 185), (380, 230)], (146, 96, 58))
    poly([(500, 255), (525, 190), (450, 230)], (146, 96, 58))
    # body and head
    ellipse(415, 555, 215, 265, (146, 96, 58))
    ellipse(415, 390, 185, 165, (160, 108, 66))
    ellipse(415, 650, 140, 165, (250, 230, 195))  # belly
    # ruffled feather scallops on belly
    for row in range(4):
        for col in range(3):
            arc(350+col*65, 585+row*55, 26, 15, 165, 5, (222, 190, 145))
    # face discs
    ellipse(345, 385, 78, 82, (250, 230, 195))
    ellipse(490, 385, 78, 82, (250, 230, 195))
    # left eye half-shut (sleepy), right eye wide, watching the pour
    ellipse(345, 390, 34, 36, (255, 255, 255))
    ellipse(345, 398, 15, 17, (43, 32, 28))
    ellipse(350, 390, 5, 5, (255, 255, 255))
    poly([(305, 345), (388, 338), (390, 392), (308, 398)], (146, 96, 58))  # heavy lid
    arc(345, 392, 38, 10, 170, 7, (90, 58, 36))
    ellipse(490, 390, 36, 38, (255, 255, 255))
    ellipse(505, 398, 16, 18, (43, 32, 28))  # pupil toward mug
    ellipse(511, 390, 6, 6, (255, 255, 255))
    arc(490, 382, 42, 190, 335, 7, (90, 58, 36))
    # droopy brow + beak + cheeks
    line(300, 330, 385, 318, 9, (90, 58, 36))
    poly([(415, 425), (392, 448), (438, 448)], (242, 150, 52))
    ellipse(300, 465, 30, 16, (244, 154, 140))
    ellipse(535, 465, 30, 16, (244, 154, 140))
    # sleepy Zzz
    text(185, 225, "Z", 5, (120, 110, 160))
    text(225, 175, "Z", 7, (120, 110, 160))
    # apron
    poly([(335, 530), (500, 530), (545, 800), (290, 800)], (64, 140, 138))
    poly([(335, 530), (500, 530), (508, 585), (327, 585)], (52, 118, 116))
    line(355, 530, 380, 478, 13, (64, 140, 138)); line(480, 530, 455, 478, 13, (64, 140, 138))
    line(312, 640, 523, 640, 10, (52, 118, 116))
    rect(375, 690, 85, 70, (52, 118, 116))
    heart(417, 718, 26, (255, 244, 205), skew=0.1)
    # left wing resting, right wing reaching under the pitcher
    ellipse(235, 620, 55, 130, (122, 78, 48))
    poly([(545, 545), (665, 455), (745, 500), (700, 565), (585, 660), (540, 620)], (122, 78, 48))
    ellipse(705, 520, 52, 34, (122, 78, 48))
    for i in range(3):
        line(685+i*18, 505+i*10, 720+i*16, 540+i*8, 6, (90, 58, 36))
    # feet on counter
    ellipse(345, 828, 48, 16, (242, 150, 52))
    ellipse(490, 828, 48, 16, (242, 150, 52))

    # ---- milk pitcher, tilted, pouring ----
    poly([(700, 400), (800, 370), (825, 480), (725, 515)], (196, 205, 212))
    poly([(700, 400), (800, 370), (810, 415), (712, 445)], (226, 233, 238))
    poly([(700, 400), (665, 425), (705, 450)], (170, 182, 192))  # spout
    arc(822, 440, 42, -75, 85, 13, (160, 172, 182))
    ellipse(752, 398, 52, 14, (255, 252, 245))  # milk surface
    # milk stream down to mug
    line(672, 432, 700, 640, 11, (255, 252, 245))
    line(672, 432, 700, 640, 5, (255, 255, 255))
    ellipse(702, 648, 20, 8, (255, 252, 245))

    # ---- big ceramic mug with crooked heart ----
    ellipse(735, 905, 190, 34, (104, 62, 38))  # saucer shadow
    ellipse(735, 892, 180, 30, (250, 240, 220))
    poly([(575, 665), (895, 665), (865, 880), (605, 880)], (214, 84, 74))
    ellipse(735, 880, 130, 24, (190, 66, 58))
    arc(905, 765, 62, -80, 80, 26, (214, 84, 74))
    ellipse(735, 665, 162, 46, (255, 240, 220))
    ellipse(735, 665, 145, 38, (122, 72, 42))  # coffee
    heart(725, 662, 62, (255, 244, 220), skew=0.55)  # crooked heart
    ellipse(640, 640, 26, 10, (255, 244, 220))
    # steam wisps
    for sx in (640, 825):
        prev = None
        for i in range(41):
            t = i / 40
            p = (sx + 22 * math.sin(t * 5.2), 625 - t * 105)
            if prev: line(prev[0], prev[1], p[0], p[1], 7, (255, 255, 255))
            prev = p
    # scattered coffee beans
    for (x, y) in [(540, 905), (575, 925), (920, 915), (950, 890)]:
        ellipse(x, y, 20, 13, (104, 62, 38))
        line(x-14, y, x+14, y, 4, (70, 42, 26))

def save(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y*S+dy) * W + x*S) * 3
                for dx in range(S):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            raw += bytes((r//4, g//4, b//4))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save(os.path.join(out_dir, "entry.png"))

if __name__ == "__main__":
    main()
