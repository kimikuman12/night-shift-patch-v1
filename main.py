#!/usr/bin/env python3
"""NIGHT SHIFT OPERATOR - retro-futuristic mission patch.
Stdlib-only PNG rasterizer (zlib/struct). Writes /output/entry.png, 1024x1024.
One autonomous robot operator, 24-hour badge, 7 bright stars: the solo
night crew who never sleeps, drawn as a dense bright screen-print patch.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

# palette: mid-century screen print, bright field, navy ink
NAVY = (24, 38, 74); INK = (18, 28, 58); CREAM = (255, 243, 214)
PAPER = (255, 236, 196); CORAL = (244, 92, 62); RED = (214, 48, 49)
ORANGE = (248, 150, 48); AMBER = (252, 196, 64); TEAL = (22, 160, 158)
DEEPTEAL = (14, 110, 124); MINT = (168, 232, 196); PINK = (248, 150, 170)
SKY = (126, 206, 232); LILAC = (170, 158, 232); WHITE = (255, 252, 240)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def mix(a, b, t): return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))

def px(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i+1], buf[i+2] = c
        else:
            buf[i] = clamp(buf[i] * (1-a) + c[0] * a)
            buf[i+1] = clamp(buf[i+1] * (1-a) + c[1] * a)
            buf[i+2] = clamp(buf[i+2] * (1-a) + c[2] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    for y in range(max(0, int(cy-r)), min(H, int(cy+r)+1)):
        dy = y - cy; dx = math.sqrt(max(0.0, r*r - dy*dy))
        for x in range(max(0, int(cx-dx)), min(W, int(cx+dx)+1)):
            px(x, y, c, a)

def ring(cx, cy, r, wdt, c, a=1.0):
    for y in range(max(0, int(cy-r-wdt)), min(H, int(cy+r+wdt)+1)):
        for x in range(max(0, int(cx-r-wdt)), min(W, int(cx+r+wdt)+1)):
            d = math.hypot(x-cx, y-cy)
            if abs(d - r) <= wdt / 2:
                px(x, y, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            qx = max(x0+r-x, 0, x-(x1-r)); qy = max(y0+r-y, 0, y-(y1-r))
            if qx*qx + qy*qy <= r*r:
                px(x, y, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i+1])+1)):
                px(x, y, c, a)

def line(x1, y1, x2, y2, wdt, c, a=1.0):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for i in range(n+1):
        t = i / n
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, wdt/2, c, a)

def arc(cx, cy, r, a0, a1, wdt, c, alpha=1.0):
    n = max(8, int(abs(a1-a0) * r))
    for i in range(n+1):
        t = a0 + (a1-a0) * i / n
        circle(cx + r*math.cos(t), cy + r*math.sin(t), wdt/2, c, alpha)

def ellipse_ring(cx, cy, rx, ry, tilt, wdt, c, a0=0.0, a1=6.2832, alpha=1.0):
    ct, st = math.cos(tilt), math.sin(tilt)
    n = 900
    for i in range(n+1):
        t = a0 + (a1-a0) * i / n
        ex, ey = rx*math.cos(t), ry*math.sin(t)
        circle(cx + ex*ct - ey*st, cy + ex*st + ey*ct, wdt/2, c, alpha)

def star(cx, cy, r, c, rot=-math.pi/2, inner=0.46, a=1.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r*inner
        t = rot + i * math.pi / 5
        pts.append((cx + rr*math.cos(t), cy + rr*math.sin(t)))
    poly(pts, c, a)

def sparkle(cx, cy, r, c, a=1.0):
    poly([(cx, cy-r), (cx+r*0.22, cy-r*0.22), (cx+r, cy), (cx+r*0.22, cy+r*0.22),
          (cx, cy+r), (cx-r*0.22, cy+r*0.22), (cx-r, cy), (cx-r*0.22, cy-r*0.22)], c, a)

def gear(cx, cy, r, c, teeth=9, rot=0.0):
    for i in range(teeth):
        t = rot + i * 2*math.pi/teeth
        x, y = cx + r*0.92*math.cos(t), cy + r*0.92*math.sin(t)
        circle(x, y, r*0.23, c)
    circle(cx, cy, r*0.95, c)
    circle(cx, cy, r*0.42, PAPER)
    circle(cx, cy, r*0.42, NAVY, 0.0)

# ---- stroke font, 4x6 grid -------------------------------------------------
def _ell(cx, cy, rx, ry, n=14):
    return [(cx+rx*math.cos(2*math.pi*i/n), cy+ry*math.sin(2*math.pi*i/n)) for i in range(n+1)]
FONT = {
 'A': [[(0,6),(2,0),(4,6)],[(0.9,4),(3.1,4)]],
 'C': [[(4,1.2),(2.6,0),(1,0.7),(0,2.2),(0,3.8),(1,5.3),(2.6,6),(4,4.8)]],
 'E': [[(4,0),(0,0),(0,6),(4,6)],[(0,3),(3,3)]],
 'F': [[(4,0),(0,0),(0,6)],[(0,3),(3,3)]],
 'G': [[(4,1.2),(2.6,0),(0.9,0.8),(0,2.4),(0,4.4),(1,5.7),(3,6),(4,5),(4,3.5),(2.4,3.5)]],
 'H': [[(0,0),(0,6)],[(4,0),(4,6)],[(0,3),(4,3)]],
 'I': [[(2,0),(2,6)],[(0.7,0),(3.3,0)],[(0.7,6),(3.3,6)]],
 'L': [[(0,0),(0,6),(4,6)]],
 'M': [[(0,6),(0,0),(2,3),(4,0),(4,6)]],
 'N': [[(0,6),(0,0),(4,6),(4,0)]],
 'O': [_ell(2,3,2,3)],
 'P': [[(0,6),(0,0),(3,0),(4,1.2),(4,2.5),(3,3.6),(0,3.6)]],
 'R': [[(0,6),(0,0),(3,0),(4,1.2),(4,2.5),(3,3.6),(0,3.6)],[(2.2,3.6),(4,6)]],
 'S': [[(4,1.1),(2.7,0),(1,0.6),(0.2,1.8),(0.9,3),(3.2,3.6),(4,4.6),(3,5.8),(1,6),(0,5)]],
 'T': [[(0,0),(4,0)],[(2,0),(2,6)]],
 'U': [[(0,0),(0,4.4),(1,6),(3,6),(4,4.4),(4,0)]],
 'V': [[(0,0),(2,6),(4,0)]],
 'W': [[(0,0),(1,6),(2,2.6),(3,6),(4,0)]],
 'Y': [[(0,0),(2,2.8),(4,0)],[(2,2.8),(2,6)]],
 '0': [_ell(2,3,1.9,3)],
 '1': [[(1,1.2),(2.4,0),(2.4,6)],[(0.8,6),(3.6,6)]],
 '2': [[(0.4,1.4),(1.4,0.2),(3,0.2),(3.9,1.4),(3.4,3),(0,6),(4,6)]],
 '4': [[(2.8,6),(2.8,0),(0,4.2),(4,4.2)]],
 '7': [[(0,0),(4,0),(1.8,6)]],
 '8': [_ell(2,1.6,1.5,1.6), _ell(2,4.4,1.8,1.6)],
 '.': [[(2,5.8),(2,6)]],
 '-': [[(0.6,3),(3.4,3)]],
 ' ': [],
}
def text(s, cx, cy, size, c, tracking=0.34, wdt=None):
    """size = cap height px; centred on cx,cy."""
    u = size / 6.0
    adv = 4*u + tracking*size
    total = adv*len(s) - tracking*size
    x = cx - total/2; wdt = wdt or max(3.0, size*0.17)
    for ch in s:
        for stroke in FONT.get(ch, []):
            for i in range(len(stroke)-1):
                (ax, ay), (bx, by) = stroke[i], stroke[i+1]
                line(x+ax*u, cy-size/2+ay*u, x+bx*u, cy-size/2+by*u, wdt, c)
        x += adv
    return total

def arc_text(s, cx, cy, r, a_mid, size, c, flip=False):
    u = size/6.0; adv = (4*u + 0.30*size) / r
    start = a_mid - adv*(len(s)-1)/2 * (-1 if flip else 1)
    for k, ch in enumerate(s):
        ang = start + adv*k*(-1 if flip else 1)
        gx, gy = cx + r*math.cos(ang), cy + r*math.sin(ang)
        rot = ang + math.pi/2 + (math.pi if flip else 0)
        cr, sr = math.cos(rot), math.sin(rot)
        for stroke in FONT.get(ch, []):
            for i in range(len(stroke)-1):
                pts = []
                for (gx2, gy2) in (stroke[i], stroke[i+1]):
                    lx, ly = (gx2-2)*u, (gy2-3)*u
                    pts.append((gx + lx*cr - ly*sr, gy + lx*sr + ly*cr))
                line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], max(3.0, size*0.17), c)

# ---- background: bright dawn gradient, sunburst, halftone ------------------
CX, CY = 512, 468
for y in range(H):
    t = y / H
    base = mix((255, 214, 150), (255, 240, 205), t) if t < 0.55 else \
        mix((255, 240, 205), (178, 236, 214), (t-0.55)/0.45)
    for x in range(W):
        ang = math.atan2(y-CY, x-CX)
        ray = 0.5 + 0.5*math.sin(ang*36 + 0.6)
        c = mix(base, (255, 196, 128) if int((ang+math.pi)/(math.pi/18)) % 2 else (196, 238, 220), 0.20*ray)
        # halftone screen-print dots
        dx, dy = (x % 26)-13, (y % 26)-13
        if dx*dx + dy*dy < 14 + 26*t:
            c = mix(c, (240, 150, 90), 0.28)
        # fine diagonal weave for print texture / colour variety
        c = mix(c, (255, 255, 240), 0.05*((x+y) % 7)/6)
        i = (y*W+x)*3
        buf[i], buf[i+1], buf[i+2] = c

# scattered field: stars, sparkles, circuit traces, rivets (dense everywhere)
seed = 1234567
def rnd():
    global seed
    seed = (seed*1103515245 + 12345) & 0x7fffffff
    return seed / 0x7fffffff
field_cols = [CORAL, TEAL, ORANGE, NAVY, RED, DEEPTEAL, (210, 90, 160)]
for _ in range(150):
    x, y = 30+rnd()*964, 30+rnd()*964
    if math.hypot(x-CX, y-CY) < 430: continue
    c = field_cols[int(rnd()*len(field_cols))]
    if rnd() < 0.5: sparkle(x, y, 7+rnd()*13, c, 0.85)
    else: circle(x, y, 3+rnd()*5, c, 0.85)
for _ in range(46):  # circuit traces with pads, corners/edges
    x, y = 24+rnd()*976, 24+rnd()*976
    if math.hypot(x-CX, y-CY) < 445: continue
    c = field_cols[int(rnd()*len(field_cols))]
    x2 = x + (rnd()-0.5)*190
    line(x, y, x2, y, 5, c, 0.75); line(x2, y, x2, y+(rnd()-0.5)*130, 5, c, 0.75)
    ring(x, y, 9, 5, c, 0.9); circle(x2, y+(0), 6, c, 0.9)

# frame: navy border, checker strips, rivets
rect(0, 0, W, 26, NAVY); rect(0, H-26, W, H, NAVY)
rect(0, 0, 26, H, NAVY); rect(W-26, 0, W, H, NAVY)
for i in range(32):
    c = CREAM if i % 2 else CORAL
    rect(26+i*30, 26, 56+i*30, 44, c); rect(26+i*30, H-44, 56+i*30, H-26, c)
    c2 = TEAL if i % 2 else AMBER
    rect(26, 44+i*29, 44, 73+i*29, c2); rect(W-44, 44+i*29, W-26, 73+i*29, c2)
for i in range(16):
    for (x, y) in [(13+i*66, 13), (13+i*66, H-13), (13, 46+i*62), (W-13, 46+i*62)]:
        circle(x, y, 6, AMBER); circle(x-2, y-2, 2, WHITE)

# ---- the patch --------------------------------------------------------------
circle(CX, CY+14, 402, (120, 70, 60), 0.35)          # soft drop shadow
circle(CX, CY, 398, NAVY)                            # outer ink ring
circle(CX, CY, 372, CORAL)
circle(CX, CY, 356, AMBER)
# inner dawn sky, clipped to circle by scanline rows
for y in range(CY-342, CY+343):
    dy = y-CY; dx = math.sqrt(max(0, 342*342-dy*dy))
    t = (y-(CY-342))/684
    row = mix((255, 176, 110), (255, 226, 170), t) if t < 0.5 else \
        mix((255, 226, 170), (140, 222, 214), (t-0.5)*2)
    for x in range(int(CX-dx), int(CX+dx)+1):
        ang = math.atan2(y-CY, x-CX)
        c = mix(row, (255, 250, 225), 0.16*(0.5+0.5*math.sin(ang*28)))
        px(x, y, c)
# stitch dashes on the coral ring
for i in range(72):
    t = i*2*math.pi/72
    x, y = CX+364*math.cos(t), CY+364*math.sin(t)
    line(x-9*math.sin(t), y+9*math.cos(t), x+9*math.sin(t), y-9*math.cos(t), 6, CREAM)
# arc lettering on navy ring
arc_text("AUTONOMOUS", CX, CY, 385, -math.pi/2, 30, CREAM)
arc_text("SOLO CREW", CX, CY, 385, math.pi/2, 30, AMBER, flip=True)
star(CX-385, CY, 17, AMBER); star(CX+385, CY, 17, AMBER)

# moon disc + craters behind operator, ringed planet, 7 bright stars
circle(CX, 400, 238, (255, 248, 222))
ring(CX, 400, 238, 10, NAVY)
for (x, y, r) in [(400,300,34),(620,330,26),(452,520,22),(590,500,30),(512,255,18)]:
    circle(x, y, r, (244, 222, 170)); ring(x, y, r, 5, (222, 190, 130))
seven = [(250,215),(330,150),(700,150),(782,230),(205,420),(822,430),(512,118)]
for (x, y) in seven:
    star(x, y, 30, AMBER); star(x, y, 30, NAVY, inner=0.46, a=0.0)
    sparkle(x, y, 13, WHITE)
for _ in range(90):
    x, y = 190+rnd()*644, 140+rnd()*560
    if math.hypot(x-CX, y-CY) > 330: continue
    sparkle(x, y, 5+rnd()*9, field_cols[int(rnd()*5)], 0.8)
# ringed planet top-right, satellite top-left
circle(758, 300, 44, TEAL); ring(758, 300, 44, 7, NAVY)
arc(758, 300, 30, 2.6, 5.6, 9, MINT)
ellipse_ring(758, 300, 86, 24, -0.32, 9, CORAL)
ellipse_ring(758, 300, 86, 24, -0.32, 3, CREAM)
poly([(238,300),(292,268),(306,292),(254,326)], SKY)
poly([(238,300),(254,326),(306,292)], DEEPTEAL)
rect(258, 284, 286, 310, NAVY); circle(272, 297, 8, AMBER)
line(272, 297, 322, 352, 6, NAVY); circle(326, 356, 10, RED)
for i in range(3):
    arc(326, 356, 22+i*16, -0.7, 0.9, 6, CORAL)

# distant skyline / control towers at patch base (silhouette band, bright)
for (x, wdt, hgt, c) in [(210,54,120,DEEPTEAL),(272,40,84,TEAL),(700,46,104,DEEPTEAL),
                         (754,58,140,TEAL),(318,34,64,CORAL),(664,34,70,CORAL)]:
    rect(x, 742-hgt, x+wdt, 742, c)
    for wy in range(742-hgt+14, 730, 24):
        for wx in range(x+9, x+wdt-8, 18):
            rect(wx, wy, wx+9, wy+12, AMBER)
line(237, 622, 237, 566, 7, NAVY); circle(237, 560, 11, RED)
line(783, 602, 783, 540, 7, NAVY); circle(783, 534, 11, RED)

# ---- operator robot ----------------------------------------------------------
# torso / flight suit
poly([(372,742),(396,600),(628,600),(652,742)], TEAL)
poly([(372,742),(396,600),(628,600),(652,742)], NAVY, 0.0)
line(396, 600, 372, 742, 12, NAVY); line(628, 600, 652, 742, 12, NAVY)
poly([(452,600),(572,600),(548,668),(476,668)], CORAL)       # chest bib
ring(512, 632, 27, 8, NAVY); circle(512, 632, 20, CREAM)     # chest gauge
line(512, 632, 526, 618, 7, RED); circle(512, 632, 6, NAVY)
for i, c in enumerate([RED, AMBER, MINT, SKY]):              # suit buttons
    circle(452+i*40, 700, 13, c); ring(452+i*40, 700, 13, 5, NAVY)
rect(420, 722, 604, 742, NAVY)
for i in range(6): rect(436+i*28, 727, 452+i*28, 737, AMBER)
# arms: left holds wrench up, right holds coffee
line(404, 624, 316, 548, 52, TEAL); line(404, 624, 316, 548, 58, NAVY, 0.0)
arc(404, 624, 30, 0, 6.28, 8, NAVY)
circle(308, 540, 34, CREAM); ring(308, 540, 34, 9, NAVY)     # glove
line(308, 540, 252, 440, 26, SKY); line(308, 540, 252, 440, 26, NAVY, 0.0)
ring(244, 424, 34, 24, SKY); ring(244, 424, 34, 24, NAVY, 0.0)
poly([(244,424),(230,398),(258,396)], (255,248,222))         # wrench jaw notch
line(620, 624, 706, 668, 52, TEAL)
circle(714, 672, 32, CREAM); ring(714, 672, 32, 9, NAVY)
rrect(688, 612, 752, 676, 10, CORAL); rrect(688, 612, 752, 676, 10, NAVY, 0.0)
rect(688, 612, 752, 630, CREAM)                              # coffee lid
arc(756, 644, 20, -1.2, 1.2, 11, NAVY)                       # mug handle
star(720, 648, 15, CREAM)
for sx in (706, 734):                                        # steam curls
    arc(sx, 588, 13, 3.4, 6.0, 7, DEEPTEAL)
    arc(sx, 562, 11, 0.2, 2.8, 7, TEAL)
# neck + head
rect(478, 556, 546, 606, NAVY)
for i in range(3): rect(478, 566+i*14, 546, 572+i*14, AMBER)
rrect(356, 252, 668, 566, 96, CREAM)                         # helmet shell
rrect(356, 252, 668, 566, 96, NAVY, 0.0)
arc(512, 409, 158, math.pi, 2*math.pi, 14, NAVY)
line(356, 409, 356, 500, 14, NAVY); line(668, 409, 668, 500, 14, NAVY)
arc(512, 470, 96, 0.15, math.pi-0.15, 14, NAVY)
# helmet stripes + rivets
for i, c in enumerate([CORAL, AMBER, TEAL]):
    arc(512, 409, 140-i*20, math.pi*1.18, math.pi*1.82, 15, c)
for i in range(9):
    t = math.pi + i*math.pi/8
    circle(512+150*math.cos(t), 409+150*math.sin(t), 6, NAVY)
# visor: deep navy, glowing eyes, grin, reflections
rrect(398, 356, 626, 512, 72, NAVY)
rrect(398, 356, 626, 512, 72, SKY, 0.0)
poly([(430,492),(520,368),(566,368),(478,492)], SKY, 0.30)
poly([(500,492),(574,386),(596,386),(526,492)], WHITE, 0.22)
circle(468, 428, 21, AMBER); circle(556, 428, 21, AMBER)
circle(468, 428, 10, WHITE); circle(556, 428, 10, WHITE)
arc(512, 452, 34, 0.25, math.pi-0.25, 11, MINT)              # grin
circle(428, 468, 13, PINK, 0.9); circle(596, 468, 13, PINK, 0.9)
# headphones + mic
rrect(322, 368, 380, 500, 26, CORAL); rrect(644, 368, 702, 500, 26, CORAL)
circle(351, 434, 20, AMBER); circle(673, 434, 20, AMBER)
ring(351, 434, 20, 6, NAVY); ring(673, 434, 20, 6, NAVY)
arc(512, 400, 196, math.pi*1.08, math.pi*1.92, 16, CORAL)    # headband
arc(512, 400, 196, math.pi*1.08, math.pi*1.92, 5, CREAM)
line(673, 492, 606, 540, 12, NAVY); circle(600, 542, 15, RED); ring(600, 542, 15, 5, NAVY)
# antenna with star beacon
line(512, 258, 512, 176, 13, NAVY)
star(512, 148, 40, AMBER); sparkle(512, 148, 20, WHITE)
for i in range(2):
    arc(512, 148, 54+i*17, -2.9, -2.05, 7, CORAL)
    arc(512, 148, 54+i*17, -1.1, -0.25, 7, TEAL)
# collar badge
circle(430, 588, 24, AMBER); ring(430, 588, 24, 6, NAVY); star(430, 588, 14, RED)

# side dials / control panels inside patch
for (cx, cy, c) in [(262, 612, CORAL), (762, 612, TEAL)]:
    pass
gear(164, 616, 48, ORANGE, 9, 0.3); gear(864, 556, 44, TEAL, 9, 0.9)
gear(150, 300, 40, TEAL, 8, 0.1); gear(874, 300, 40, CORAL, 8, 0.6)
# 24H badge, top-left of frame; AI badge top-right
circle(128, 128, 74, RED); ring(128, 128, 74, 9, NAVY); ring(128, 128, 58, 5, CREAM)
text("24H", 128, 118, 42, CREAM, tracking=0.22)
text("OPEN", 128, 158, 20, AMBER, tracking=0.2)
circle(896, 128, 74, TEAL); ring(896, 128, 74, 9, NAVY); ring(896, 128, 58, 5, CREAM)
text("AI", 896, 118, 48, CREAM, tracking=0.22)
text("CREW", 896, 158, 20, AMBER, tracking=0.2)
# corner gauges bottom
for (cx, c) in [(128, AMBER), (896, PINK)]:
    circle(cx, 896, 66, CREAM); ring(cx, 896, 66, 9, NAVY)
    for i in range(9):
        t = math.pi*0.75 + i*math.pi/8
        line(cx+46*math.cos(t), 896+46*math.sin(t), cx+56*math.cos(t), 896+56*math.sin(t), 6, NAVY)
    line(cx, 896, cx+38*math.cos(-0.6 if cx < 512 else -2.2),
         896+38*math.sin(-0.6 if cx < 512 else -2.2), 9, RED)
    circle(cx, 896, 10, NAVY)
text("EST 2084", 128, 990, 0, NAVY) if False else None

# ---- banner ribbon across patch base -----------------------------------------
poly([(176,800),(848,800),(896,852),(848,912),(176,912),(128,852)], NAVY)
poly([(188,812),(836,812),(878,852),(836,900),(188,900),(146,852)], RED)
poly([(188,812),(836,812),(852,832),(172,832)], CORAL)
for x in range(220, 820, 34):                                # ribbon stitching
    line(x, 824, x+16, 824, 5, CREAM); line(x, 888, x+16, 888, 5, CREAM)
star(214, 856, 20, AMBER); star(810, 856, 20, AMBER)
text("NIGHT SHIFT", 512, 856, 62, CREAM, tracking=0.20)
text("OPERATOR", 512, 956, 56, NAVY, tracking=0.42)
line(176, 956, 258, 956, 8, CORAL); line(766, 956, 848, 956, 8, CORAL)
star(152, 956, 17, TEAL); star(872, 956, 17, TEAL)
text("EST 2084", 512, 1006, 0, NAVY) if False else None

# ---- print grain + diagonal sheen (colour variety, screen-print feel) --------
for y in range(H):
    for x in range(W):
        i = (y*W+x)*3
        bx, by = x//4, y//4  # 4x4 print blocks: texture that still compresses
        hsh = ((bx*374761393 + by*668265263) ^ ((bx+by)*2246822519)) & 0xffff
        g = (hsh % 13) - 6
        sheen = int(7*math.sin((x+y)/210.0))
        buf[i] = clamp(buf[i]+g+sheen)
        buf[i+1] = clamp(buf[i+1]+((hsh >> 4) % 11)-5+sheen)
        buf[i+2] = clamp(buf[i+2]+((hsh >> 8) % 11)-5-sheen)

def write_png(path):
    raw = bytearray()
    prev = bytes(W*3)
    for y in range(H):
        row = bytes(buf[y*W*3:(y+1)*W*3])
        # pick the PNG row filter (Sub / Up / Paeth) with smallest residual
        best = None
        for ftype in (1, 2, 4):
            out = bytearray(len(row))
            for i, v in enumerate(row):
                a = row[i-3] if i >= 3 else 0
                b = prev[i]
                c = prev[i-3] if i >= 3 else 0
                if ftype == 1: pred = a
                elif ftype == 2: pred = b
                else:
                    p = a + b - c
                    pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                    pred = a if (pa <= pb and pa <= pc) else b if pb <= pc else c
                out[i] = (v - pred) & 0xff
            score = sum(v if v < 128 else 256-v for v in out)
            if best is None or score < best[0]:
                best = (score, ftype, out)
        raw.append(best[1]); raw += best[2]
        prev = row
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    print("wrote", out, write_png(out), "bytes")
