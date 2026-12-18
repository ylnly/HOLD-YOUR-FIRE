# -*- coding: utf-8 -*-
"""《静默区》双层地图示例 · 塞雷诺（Sereno）· 纸质印刷地图底图版
把底图换成“真正印刷城市地图”的语言：浅色纸面 / 淡彩用地分区 / 黄白描边路网 /
铁路 / 折痕 / 坐标边框。上层仍是区域板块。"""
import math, random

random.seed(20261220)
W, H = 1600, 1200

PAPER  = "#F3EDDB"
LAND   = "#F1EBDA"
URBAN  = "#F8F1DD"
COMM   = "#F7E8DB"
INDUS  = "#E9E2EB"
PARK   = "#D2E3B3"
PARKL  = "#7E9466"
TREE   = "#A9BE8C"
HILL   = "#ECE3C8"
HILLL  = "#C6AF83"
COAST  = "#5F8894"
INK    = "#3F392E"
INKL   = "#6B6350"
ROADC  = "#A99E82"
ROADY  = "#F6D178"
ROADW  = "#FDFAF0"
ALLEY  = "#D6CCB4"
RIVER  = "#4E7885"
SHIP   = "#FBF6EA"
ARM    = "#EFE7D2"


def f(v): return f"{v:.1f}"


def smooth_closed(pts):
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + "Z"


def smooth_open(pts):
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d


def smooth_cont(pts):
    """与 smooth_open 相同的平滑曲线，但不带开头的 M，用于和直线岸壁拼接"""
    n = len(pts)
    d = ""
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d


def poly_d(pts):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"


def point_in_poly(x, y, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def near_polyline(x, y, pts, r):
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / L2))
        px, py = a[0] + t * dx, a[1] + t * dy
        if (x - px) ** 2 + (y - py) ** 2 < r * r:
            return True
    return False


# ---------------- 街区网格（略倾） ----------------
ROT = math.radians(-4)
cR, sR = math.cos(ROT), math.sin(ROT)
CX, CY = 620, 660
CELL = 186


def to_world(u, v):
    return (CX + u * cR - v * sR, CY + u * sR + v * cR)


def tw(u, v):
    u2 = u + 13.0 * math.sin(v / 250.0 + 0.5) + 5.5 * math.sin(v / 115.0 + 1.7)
    v2 = v + 11.0 * math.sin(u / 235.0 + 0.2) + 4.5 * math.sin(u / 108.0 + 0.9)
    return (CX + u2 * cR - v2 * sR, CY + u2 * sR + v2 * cR)


def cell_center(i, j):
    return to_world((i + 0.5) * CELL, (j + 0.5) * CELL)


# ---------------- 佩洛里塔尼山坡 ----------------
HILL_EDGE = [(560, 0), (548, 70), (515, 170), (470, 260), (405, 340),
             (320, 420), (215, 470), (95, 505), (0, 520)]
HILL_POLY = [(0, 0), (560, 0)] + HILL_EDGE[1:] + [(0, 520)]
HILL_D = "M0,0 L560,0 " + smooth_open(HILL_EDGE)[1:] + " Z"

# ---------------- 海岸线与港池 ----------------
# 港池缩小并改为折线码头岸壁：南岸直壁（与 v=-186 街平行）/ 西岸直壁（贴主干道东侧）/ 北岸斜壁，
# 仅南段海岸与北口外缘保留自然曲线；口门朝北，东侧为镰刀形防波堤
COAST_N = [(1148, 0), (1164, 44), (1148, 74), (1132, 86)]
COAST_S = [(1254, 500), (1258, 560), (1252, 650), (1220, 770), (1180, 890),
           (1135, 1010), (1100, 1120), (1085, 1200)]
SE_C, SE_2, SE_3, SE_4 = (1238, 395), (1244, 424), (1250, 455), (1254, 500)
SW_C, NW_C, NE_M = (990, 412), (966, 172), (1132, 86)
# 三段码头岸壁（陆→海方向为顺时针，法线指向港池水面）
WALL_S = (SE_C, SW_C)   # 南岸码头
WALL_W = (SW_C, NW_C)   # 西岸码头
WALL_N = (NW_C, NE_M)   # 北岸码头

COAST_D = ("M1148,0" + smooth_cont(COAST_N)
           + f" L{f(NW_C[0])},{f(NW_C[1])} L{f(SW_C[0])},{f(SW_C[1])}"
           + f" L{f(SE_C[0])},{f(SE_C[1])} L{f(SE_2[0])},{f(SE_2[1])} L{f(SE_3[0])},{f(SE_3[1])} L{f(SE_4[0])},{f(SE_4[1])}"
           + smooth_cont(COAST_S))
SEA_D = ("M1148,0 L1600,0 L1600,1200 L1085,1200" + smooth_cont(COAST_S[::-1])
         + f" L{f(SE_4[0])},{f(SE_4[1])} L{f(SE_3[0])},{f(SE_3[1])} L{f(SE_2[0])},{f(SE_2[1])} L{f(SE_C[0])},{f(SE_C[1])}"
         + f" L{f(SW_C[0])},{f(SW_C[1])} L{f(NW_C[0])},{f(NW_C[1])} L{f(NE_M[0])},{f(NE_M[1])}"
         + smooth_cont(COAST_N[::-1]) + " Z")
SEA_PTS = COAST_N + [NW_C, SW_C, SE_C, SE_2, SE_3, SE_4] + COAST_S[1:] + [(W, H), (W, 0)]

ARM_PTS = [(1250, 455), (1298, 432), (1332, 362), (1338, 285), (1312, 205),
           (1272, 148), (1232, 122)]
ARM_D = smooth_open(ARM_PTS)


def wall_frame(wall):
    """返回 (p0, 沿壁单位方向 d, 指向水面的单位法线 n)"""
    (x0, y0), (x1, y1) = wall
    L = math.hypot(x1 - x0, y1 - y0)
    d = ((x1 - x0) / L, (y1 - y0) / L)
    return (x0, y0), d, (-d[1], d[0])


def wall_pt(wall, s):
    """沿壁从起点前进 s 像素的世界坐标"""
    (x0, y0), d, n = wall_frame(wall)
    return (x0 + d[0] * s, y0 + d[1] * s)


_, D_S, N_S = wall_frame(WALL_S)
_, D_W, N_W = wall_frame(WALL_W)
_, D_N, N_N = wall_frame(WALL_N)

base = []
defs = []

# ---------------- 1. 纸面 ----------------
base.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

# ---------------- 2. 海 ----------------
base.append(f'<path d="{SEA_D}" fill="url(#seaGrad)"/>')

# 近岸浅水带 + 水纹 + 水深注记
base.append('<g clip-path="url(#seaclip)">')
base.append(f'<path d="{COAST_D}" fill="none" stroke="#D9EDF2" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>')
waves = []
for _ in range(26):
    wy = random.uniform(40, H - 40)
    if wy < 140:
        wx = random.uniform(1180, W - 50)
    elif wy < 450:
        wx = random.uniform(1005, W - 50)
    else:
        wx = random.uniform(1272, W - 50)
    waves.append(f'<path d="M{f(wx)},{f(wy)} q 8,-4 16,0 t 16,0"/>')
base.append(f'<g fill="none" stroke="#EAF4F6" stroke-width="1.6" stroke-linecap="round" opacity="0.8">{"".join(waves)}</g>')
base.append('</g>')

for sxp, syp, txt in [(1310, 760, "-70"), (1520, 800, "-130"), (1260, 980, "-55"),
                      (1390, 222, "-95"), (1530, 640, "-110"), (1270, 620, "-40"),
                      (1140, 300, "-85"), (1085, 168, "-100")]:
    base.append(f'<text x="{sxp}" y="{syp}" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="10" fill="{RIVER}" opacity="0.75">{txt}</text>')


# ---------------- 3. 船 ----------------
def ship(x, y, L, ang, kind="ferry"):
    w = L * 0.15
    p = [f'<g transform="translate({f(x)},{f(y)}) rotate({ang})">']
    p.append(f'<path d="M{f(-L*0.5)},{f(-w)} L{f(L*0.16)},{f(-w)} Q{f(L*0.5)},{f(-w*0.8)} {f(L*0.5)},0 Q{f(L*0.5)},{f(w*0.8)} {f(L*0.16)},{f(w)} L{f(-L*0.5)},{f(w)} Z" fill="{SHIP}" stroke="{INK}" stroke-width="1.3"/>')
    if kind == "ferry":
        p.append(f'<rect x="{f(-L*0.30)}" y="{f(-w*0.6)}" width="{f(L*0.42)}" height="{f(w*1.2)}" rx="2" fill="#EDE6D4" stroke="{INK}" stroke-width="1.1"/>')
        p.append(f'<rect x="{f(-L*0.02)}" y="{f(-w*0.36)}" width="{f(L*0.22)}" height="{f(w*0.72)}" rx="1.5" fill="{SHIP}" stroke="{INK}" stroke-width="0.9"/>')
        for fx0 in (-L * 0.22, -L * 0.10):
            p.append(f'<circle cx="{f(fx0)}" cy="0" r="{f(w*0.27)}" fill="#9A6A55" stroke="{INK}" stroke-width="0.8"/>')
    elif kind == "cargo":
        for k in range(4):
            bx = -L * 0.42 + k * L * 0.13
            col = "#C8C2B2" if k % 2 else "#D6D0BF"
            p.append(f'<rect x="{f(bx)}" y="{f(-w*0.62)}" width="{f(L*0.11)}" height="{f(w*1.24)}" fill="{col}" stroke="{INK}" stroke-width="0.8"/>')
        p.append(f'<rect x="{f(L*0.16)}" y="{f(-w*0.52)}" width="{f(L*0.17)}" height="{f(w*1.04)}" fill="#EDE6D4" stroke="{INK}" stroke-width="1"/>')
        p.append(f'<rect x="{f(L*0.20)}" y="{f(-w*0.2)}" width="{f(L*0.06)}" height="{f(w*0.4)}" fill="#9A6A55" stroke="{INK}" stroke-width="0.6"/>')
    else:
        p.append(f'<rect x="{f(-L*0.16)}" y="{f(-w*0.48)}" width="{f(L*0.30)}" height="{f(w*0.96)}" rx="1.5" fill="#EDE6D4" stroke="{INK}" stroke-width="0.9"/>')
    p.append(f'<path d="M{f(-L*0.56)},{f(-w*0.45)} L{f(-L*0.92)},{f(-w*0.82)} M{f(-L*0.56)},{f(w*0.45)} L{f(-L*0.92)},{f(w*0.82)}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" opacity="0.65"/>')
    p.append('</g>')
    return "".join(p)

base.append('<g id="ships">')
base.append(ship(1486, 950, 104, -92, "cargo"))
base.append('</g>')

# ---------------- 4. 公园格 ----------------
park_cells = set()
for i in range(-5, 7):
    for j in range(-6, 6):
        cxw, cyw = cell_center(i, j)
        if cxw < -60 or cxw > 1080 or cyw < -60 or cyw > H + 60:
            continue
        if point_in_poly(cxw, cyw, HILL_POLY):
            continue
        if point_in_poly(cxw, cyw, SEA_PTS):
            continue
        if random.random() < 0.12:
            park_cells.add((i, j))

# ---------------- 5. 用地分区（淡彩格） ----------------
YARD_CELLS = {(2, -1)}          # 紧邻南岸码头后排的集装箱堆场格（不画街巷与楼房）
YARD_COL = "#E6DFCB"
park_cells -= YARD_CELLS
zone_paths = {}
park_trees = []
alley_cells = []
for i in range(-6, 8):
    for j in range(-7, 7):
        cxw, cyw = cell_center(i, j)
        if cxw < -80 or cxw > 1320 or cyw < -80 or cyw > H + 80:
            continue
        if point_in_poly(cxw, cyw, HILL_POLY):
            continue
        if point_in_poly(cxw, cyw, SEA_PTS):
            continue
        u0, v0 = i * CELL, j * CELL
        u1, v1 = u0 + CELL, v0 + CELL
        q = [tw(u0, v0), tw(u1, v0), tw(u1, v1), tw(u0, v1)]
        if (i, j) in park_cells:
            col = PARK
            for _ in range(7):
                tx = cxw + random.uniform(-62, 62)
                ty = cyw + random.uniform(-62, 62)
                park_trees.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="{f(random.uniform(2.4, 4.4))}"/>')
        elif (i, j) in YARD_CELLS:
            col = YARD_COL
        else:
            alley_cells.append((i, j, cxw, cyw))
            if cxw > 870 and 320 < cyw < 1030:
                col = INDUS
            elif (cxw - 600) ** 2 + (cyw - 690) ** 2 < 330 ** 2:
                col = COMM
            else:
                col = URBAN
        zone_paths.setdefault(col, []).append(poly_d(q))

base.append('<g id="districts" clip-path="url(#landclip)">')
for col, ds in zone_paths.items():
    base.append(f'<path d="{" ".join(ds)}" fill="{col}"/>')
base.append('</g>')

# 南岸码头前沿（岸壁与后排道路之间的混凝土条带，画在路网之下）
_ap = [SE_C, SW_C,
       (SW_C[0] - N_S[0] * 38, SW_C[1] - N_S[1] * 38),
       (SE_C[0] - N_S[0] * 38, SE_C[1] - N_S[1] * 38)]
base.append(f'<path id="quay-apron" d="{poly_d(_ap)}" fill="{YARD_COL}" clip-path="url(#landclip)"/>')
if park_trees:
    base.append(f'<g id="park-trees" fill="{TREE}" stroke="{PARKL}" stroke-width="0.6" opacity="0.95">{"".join(park_trees)}</g>')

# ---------------- 6. 山坡 ----------------
base.append(f'<path d="{HILL_D}" fill="{HILL}"/>')
cont = []
pkx, pky = 235, 150
for li in range(5):
    rx = 72 + li * 60
    ry = 56 + li * 46
    pts = []
    for k in range(14):
        t = 2 * math.pi * k / 14
        rr = 1 + 0.07 * math.sin(3 * t + li * 0.7) + 0.05 * math.sin(5 * t + li)
        pts.append((pkx + math.cos(t) * rx * rr, pky + math.sin(t) * ry * rr))
    cont.append(f'<path d="{smooth_closed(pts)}"/>')
base.append(f'<g clip-path="url(#hillclip)" fill="none" stroke="{HILLL}" stroke-width="1.4" opacity="0.85">{"".join(cont)}</g>')

hill_roads = [
    # 主盘山路：从东侧山脚（444,294）进山，绕山顶一圈，从南侧山脚（229,466）出山，两头都接上城区主干道断头
    ([(444, 294), (410, 272), (356, 254), (304, 238), (270, 204), (250, 162),
      (214, 196), (178, 236), (190, 278), (228, 312), (238, 352), (214, 388),
      (190, 424), (208, 452), (229, 466)], 4.8),
]
hr_c, hr_f = [], []
for pts, w in hill_roads:
    d = smooth_open(pts)
    hr_c.append(f'<path d="{d}" stroke-width="{f(w+2.0)}"/>')
    hr_f.append(f'<path d="{d}" stroke="{ROADW}" stroke-width="{f(w)}"/>')
base.append(f'<g clip-path="url(#hillclip)" fill="none" stroke="{ROADC}" stroke-linecap="round" stroke-linejoin="round">{"".join(hr_c)}</g>')
base.append(f'<g clip-path="url(#hillclip)" fill="none" stroke-linecap="round" stroke-linejoin="round">{"".join(hr_f)}</g>')

HILL_ROADS_PTS = [pts for pts, _ in hill_roads]

htrees = []
tries = 0
while len(htrees) < 68 and tries < 2000:
    tries += 1
    tx = random.uniform(16, 560)
    ty = random.uniform(16, 510)
    if not point_in_poly(tx, ty, HILL_POLY):
        continue
    if any(near_polyline(tx, ty, pts, 8.0) for pts in HILL_ROADS_PTS):
        continue
    htrees.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="{f(random.uniform(2.8, 5.2))}" fill="{TREE}" opacity="0.9"/>')
base.append(f'<g>{"".join(htrees)}</g>')
base.append(f'<path d="{HILL_D}" fill="none" stroke="#B4A985" stroke-width="1.6" opacity="0.8"/>')

# 高程点
base.append(f'<path d="M196,166 l-4.2,7.4 h8.4 z" fill="{INKL}"/>')
base.append(f'<text x="205" y="175" font-family="Georgia,serif" font-style="italic" font-size="9.5" fill="{INKL}">152</text>')

# ---------------- 7. 街巷纹理（同时记录每格朝向/间距） ----------------
clips = []
local_d = []
alley_geo = []
for (i, j, cxw, cyw) in alley_cells:
    u0, v0 = i * CELL, j * CELL
    u1, v1 = u0 + CELL, v0 + CELL
    q = [tw(u0, v0), tw(u1, v0), tw(u1, v1), tw(u0, v1)]
    q_in = [tw(u0 + 9, v0 + 9), tw(u1 - 9, v0 + 9), tw(u1 - 9, v1 - 9), tw(u0 + 9, v1 - 9)]
    cid = f"cl{i}_{j}"
    clips.append(f'<clipPath id="{cid}"><path d="{poly_d(q)}"/></clipPath>')
    ang = ROT + random.choice([-0.22, -0.12, -0.04, 0.06, 0.15, 0.26, 0.38, -0.34, 0.52])
    f1 = (math.cos(ang), math.sin(ang))
    f2 = (-math.sin(ang), math.cos(ang))
    g = random.uniform(42, 54)
    seg = []
    k0 = int(math.ceil(-120 / g))
    k1 = int(math.floor(120 / g))
    for k in range(k0, k1 + 1):
        if random.random() < 0.25:
            continue
        o = k * g
        ax, ay = cxw - f1[0] * 140 + f2[0] * o, cyw - f1[1] * 140 + f2[1] * o
        bx, by = cxw + f1[0] * 140 + f2[0] * o, cyw + f1[1] * 140 + f2[1] * o
        seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
        ax, ay = cxw - f2[0] * 140 + f1[0] * o, cyw - f2[1] * 140 + f1[1] * o
        bx, by = cxw + f2[0] * 140 + f1[0] * o, cyw + f2[1] * 140 + f1[1] * o
        seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
    local_d.append((cid, " ".join(seg)))
    alley_geo.append((cxw, cyw, ang, g, q_in))

base.append(f'<g id="alleys" clip-path="url(#landclip)" fill="none" stroke="{ALLEY}" stroke-width="1.7" stroke-linecap="round" opacity="0.8">')
for cid, d in local_d:
    if d:
        base.append(f'<path clip-path="url(#{cid})" d="{d}"/>')
base.append('</g>')

# ---------------- 7.5 楼房：沿街巷对齐的小体块 ----------------
br = random.Random(20261221)
BLDG_F, BLDG_S = "#E7DBC2", "#A9997C"
bldg_svg = []
n_bldg = 0

RAIL_PTS = [(985, 1200), (1012, 1080), (1060, 930), (1108, 780), (1130, 660),
            (1108, 566), (1040, 512), (965, 490), (900, 455), (848, 395),
            (825, 320), (836, 246), (862, 172), (882, 90), (892, 0)]
# 滨海路：只在东南岸段，北端在 (1231,438) 接上 v=-186 的白色次干道（即南岸码头后排街）
PROM_PTS = [(1064, 1200), (1078, 1120), (1112, 1010), (1157, 890), (1197, 770),
            (1229, 650), (1244, 565), (1240, 510), (1235, 475), (1233, 455), (1231, 438)]

for (cxw, cyw, ang, g, q_in) in alley_geo:
    e1 = (math.cos(ang), math.sin(ang))
    e2 = (-math.sin(ang), math.cos(ang))

    def P(lx, ly):
        return (cxw + e1[0] * lx + e2[0] * ly, cyw + e1[1] * lx + e2[1] * ly)

    E = CELL / 2 - 8.0
    lane_m = 3.2
    k_lo = int(math.floor((-E) / g)) - 1
    k_hi = int(math.ceil(E / g)) + 1
    sub_blocks = []
    for kx in range(k_lo, k_hi + 1):
        for ky in range(k_lo, k_hi + 1):
            x0 = kx * g + lane_m
            x1 = (kx + 1) * g - lane_m
            y0 = ky * g + lane_m
            y1 = (ky + 1) * g - lane_m
            if x1 - x0 < 26 or y1 - y0 < 26:
                continue
            bx_c, by_c = (x0 + x1) / 2, (y0 + y1) / 2
            wcx, wcy = P(bx_c, by_c)
            if not point_in_poly(wcx, wcy, q_in):
                continue
            sub_blocks.append((x0, x1, y0, y1))

    for (sx0, sx1, sy0, sy1) in sub_blocks:
        if br.random() < 0.10:
            continue  # 空地 / 小院
        gap = 3.2
        lw = (sx1 - sx0 - gap) / 2
        lh = (sy1 - sy0 - gap) / 2
        for rr in range(2):
            for cc in range(2):
                if br.random() < 0.22:
                    continue
                xa = sx0 + cc * (lw + gap)
                ya = sy0 + rr * (lh + gap)
                xb, yb = xa + lw, ya + lh
                # 少量内缩与错位，避免像瓷砖
                padx = br.uniform(0.7, 1.7) + br.uniform(0, 0.8)
                pady = br.uniform(0.7, 1.7) + br.uniform(0, 0.8)
                xa += padx; xb -= br.uniform(0.7, 1.9)
                ya += pady; yb -= br.uniform(0.7, 1.9)
                w, h = xb - xa, yb - ya
                if w < 7 or h < 7:
                    continue
                if br.random() < 0.14 and w > 13 and h > 13:
                    cw, ch = w * br.uniform(0.34, 0.5), h * br.uniform(0.34, 0.5)
                    c = br.randrange(4)
                    if c == 0:
                        pts = [(xa + cw, ya), (xb, ya), (xb, yb), (xa, yb), (xa, ya + ch)]
                    elif c == 1:
                        pts = [(xa, ya), (xb - cw, ya), (xb, ya + ch), (xb, yb), (xa, yb)]
                    elif c == 2:
                        pts = [(xa, ya), (xb, ya), (xb, yb - ch), (xb - cw, yb), (xa, yb)]
                    else:
                        pts = [(xa, ya), (xb, ya), (xb, yb), (xa + cw, yb), (xa, yb - ch)]
                else:
                    pts = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
                wp = [P(px, py) for px, py in pts]
                if any(not point_in_poly(px, py, q_in) for px, py in wp):
                    continue
                if any(point_in_poly(px, py, SEA_PTS) or point_in_poly(px, py, HILL_POLY) for px, py in wp):
                    continue
                ccx = sum(px for px, _ in wp) / len(wp)
                ccy = sum(py for _, py in wp) / len(wp)
                rad = max(math.hypot(px - ccx, py - ccy) for px, py in wp)
                if near_polyline(ccx, ccy, RAIL_PTS, rad + 2.6) or near_polyline(ccx, ccy, PROM_PTS, rad + 7.2):
                    continue
                bldg_svg.append(f'<path d="{poly_d(wp)}"/>')
                n_bldg += 1

base.append(f'<g id="buildings" clip-path="url(#landclip)" fill="{BLDG_F}" stroke="{BLDG_S}" stroke-width="0.75" stroke-linejoin="round" opacity="0.95">{"".join(bldg_svg)}</g>')
print("buildings:", n_bldg)

# ---------------- 7.6 集装箱堆场（南岸码头后排格，避免铁路） ----------------
cr = random.Random(20261222)
CONT_COLS = ["#CDBFA6", "#BBAD91", "#D7CAB2", "#B7A78C", "#A9B4AE", "#C39E88"]
cont_svg = []
n_cont = 0
for (i, j) in sorted(YARD_CELLS):
    u0, v0 = i * CELL, j * CELL
    q_m = [tw(u0 + 13, v0 + 13), tw(u0 + CELL - 13, v0 + 13),
           tw(u0 + CELL - 13, v0 + CELL - 13), tw(u0 + 13, v0 + CELL - 13)]
    cl, cw, cg = 14.0, 5.2, 1.8
    pitch_u, row_v = cl + cg, cw + 2.4
    k = 0
    v = v0 + 15.0
    while v + cw <= v0 + CELL - 14.0:
        if k % 4 != 3:                       # 每 3 排留一条作业通道
            u = u0 + 15.0
            m = 0
            while u + cl <= u0 + CELL - 14.0:
                if m % 5 != 4 and cr.random() > 0.12:   # 留出横向通道与零星空缺
                    q = [tw(u, v), tw(u + cl, v), tw(u + cl, v + cw), tw(u, v + cw)]
                    ccx = sum(px for px, _ in q) / 4
                    ccy = sum(py for _, py in q) / 4
                    if (point_in_poly(ccx, ccy, q_m) and not point_in_poly(ccx, ccy, SEA_PTS)
                            and not point_in_poly(ccx, ccy, HILL_POLY)
                            and not near_polyline(ccx, ccy, RAIL_PTS, 11.0)):
                        col = cr.choice(CONT_COLS)
                        cont_svg.append(f'<path d="{poly_d(q)}" fill="{col}"/>')
                        n_cont += 1
                u += pitch_u
                m += 1
        v += row_v
        k += 1
base.append(f'<g id="containers" clip-path="url(#landclip)" stroke="#8E8268" stroke-width="0.4" stroke-linejoin="round" opacity="0.95">{"".join(cont_svg)}</g>')
print("containers:", n_cont)

# 港区仓库（堆场东侧、滨海路西侧的窄条地块内，三栋带屋脊线的长条仓）
shed_svg = []
for (ua, ub, va, vb) in [(574, 592, -164, -124), (572, 592, -112, -68), (574, 594, -54, -22)]:
    q = [tw(ua, va), tw(ub, va), tw(ub, vb), tw(ua, vb)]
    ra, rb = tw((ua + ub) / 2, va), tw((ua + ub) / 2, vb)
    shed_svg.append(f'<path d="{poly_d(q)}"/>')
    shed_svg.append(f'<path d="M{f(ra[0])},{f(ra[1])} L{f(rb[0])},{f(rb[1])}" fill="none" stroke="{BLDG_S}" stroke-width="0.6" opacity="0.7"/>')
base.append(f'<g id="sheds" clip-path="url(#landclip)" fill="{BLDG_F}" stroke="{BLDG_S}" stroke-width="0.9" stroke-linejoin="round" opacity="0.95">{"".join(shed_svg)}</g>')

# ---------------- 9. 路网（描边 + 填色） ----------------
sec_d, maj_d = [], []
for k in range(-10, 11):
    u = k * CELL
    d1 = smooth_open([tw(u, t) for t in range(-1250, 1251, 75)])
    d2 = smooth_open([tw(t, u) for t in range(-1350, 1351, 75)])
    (maj_d if k % 2 == 0 else sec_d).extend([d1, d2])

prom_d = smooth_open(PROM_PTS)

base.append(f'<g id="road-casing" clip-path="url(#landnohill)" fill="none" stroke="{ROADC}" stroke-linecap="round" stroke-linejoin="round">')
base.append(f'<path d="{" ".join(sec_d)}" stroke-width="7.4"/>')
base.append(f'<path d="{" ".join(maj_d)} {prom_d}" stroke-width="13.4"/>')
base.append('</g>')
base.append('<g id="road-fill" clip-path="url(#landnohill)" fill="none" stroke-linecap="round" stroke-linejoin="round">')
base.append(f'<path d="{" ".join(sec_d)}" stroke="{ROADW}" stroke-width="5.0"/>')
base.append(f'<path d="{" ".join(maj_d)} {prom_d}" stroke="{ROADY}" stroke-width="9.6"/>')
base.append('</g>')

# ---------------- 9.5 铁路（画在路网之上，交叉口不被路盖断） ----------------
rail_d = smooth_open(RAIL_PTS)
base.append(f'<g id="rail" clip-path="url(#landclip)" fill="none"><path d="{rail_d}" stroke="{INKL}" stroke-width="3"/><path d="{rail_d}" stroke="{PAPER}" stroke-width="3" stroke-dasharray="10 10"/></g>')

# ---------------- 10. 海岸线 / 码头岸壁 / 突堤 / 吊机 / 防波堤 ----------------
base.append(f'<path d="{COAST_D}" fill="none" stroke="{COAST}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')

# 突堤：南岸 4 条指状泊位（2 条带 T 形堤头），西岸 2 条短栈桥
pier_segs, head_segs = [], []
for s, L, head in [(40, 52, 0), (92, 74, 22), (144, 90, 26), (196, 58, 0)]:
    bx, by = wall_pt(WALL_S, s)
    ax0, ay0 = bx - N_S[0] * 3, by - N_S[1] * 3
    tx, ty = bx + N_S[0] * L, by + N_S[1] * L
    pier_segs.append(f"M{f(ax0)},{f(ay0)} L{f(tx)},{f(ty)}")
    if head:
        hx1, hy1 = tx - D_S[0] * head * 0.5, ty - D_S[1] * head * 0.5
        hx2, hy2 = tx + D_S[0] * head * 0.5, ty + D_S[1] * head * 0.5
        head_segs.append(f"M{f(hx1)},{f(hy1)} L{f(hx2)},{f(hy2)}")
for s, L in [(24, 40), (162, 46)]:
    bx, by = wall_pt(WALL_W, s)
    ax0, ay0 = bx - N_W[0] * 3, by - N_W[1] * 3
    tx, ty = bx + N_W[0] * L, by + N_W[1] * L
    pier_segs.append(f"M{f(ax0)},{f(ay0)} L{f(tx)},{f(ty)}")

# 北岸浮码头：平行于北岸壁的浮桥 + 3 条连接引桥
pon_off = 12.0
pon_a = wall_pt(WALL_N, 56)
pon_b = wall_pt(WALL_N, 122)
pon_a2 = (pon_a[0] + N_N[0] * pon_off, pon_a[1] + N_N[1] * pon_off)
pon_b2 = (pon_b[0] + N_N[0] * pon_off, pon_b[1] + N_N[1] * pon_off)
pon_d = f"M{f(pon_a2[0])},{f(pon_a2[1])} L{f(pon_b2[0])},{f(pon_b2[1])}"
gang = []
for s in (66, 92, 118):
    gx, gy = wall_pt(WALL_N, s)
    gang.append(f"M{f(gx)},{f(gy)} L{f(gx + N_N[0]*pon_off)},{f(gy + N_N[1]*pon_off)}")

base.append(f'<g id="piers" fill="none" stroke-linecap="round"><path d="{" ".join(pier_segs + head_segs + gang)}" stroke="{ROADC}" stroke-width="9"/>'
            f'<path d="{" ".join(pier_segs + head_segs)}" stroke="#F3ECDA" stroke-width="5.6"/>'
            f'<path d="{" ".join(gang)}" stroke="#B7AB90" stroke-width="3.2"/>'
            f'<path d="{pon_d}" stroke="{ROADC}" stroke-width="8.6"/>'
            f'<path d="{pon_d}" stroke="#F3ECDA" stroke-width="5.2"/></g>')


# 码头吊机（平面小符号：底座方块 + 伸向水面的吊臂 + 吊具横杆）
def crane(p, n, d_wall, jib=15.0):
    sq_c = (p[0] - n[0] * 8.5, p[1] - n[1] * 8.5)
    sq = [(sq_c[0] + d_wall[0] * 2.5 - n[0] * 2.5, sq_c[1] + d_wall[1] * 2.5 - n[1] * 2.5),
          (sq_c[0] - d_wall[0] * 2.5 - n[0] * 2.5, sq_c[1] - d_wall[1] * 2.5 - n[1] * 2.5),
          (sq_c[0] - d_wall[0] * 2.5 + n[0] * 2.5, sq_c[1] - d_wall[1] * 2.5 + n[1] * 2.5),
          (sq_c[0] + d_wall[0] * 2.5 + n[0] * 2.5, sq_c[1] + d_wall[1] * 2.5 + n[1] * 2.5)]
    s0 = (p[0] - n[0] * 4.5, p[1] - n[1] * 4.5)
    tip = (p[0] + n[0] * jib, p[1] + n[1] * jib)
    tb1 = (tip[0] - d_wall[0] * 3.4, tip[1] - d_wall[1] * 3.4)
    tb2 = (tip[0] + d_wall[0] * 3.4, tip[1] + d_wall[1] * 3.4)
    return (f'<path d="{poly_d(sq)}" fill="#CFC3AB" stroke="#5A5142" stroke-width="1"/>'
            f'<path d="M{f(s0[0])},{f(s0[1])} L{f(tip[0])},{f(tip[1])} M{f(tb1[0])},{f(tb1[1])} L{f(tb2[0])},{f(tb2[1])}" stroke="#5A5142" stroke-width="1.5" stroke-linecap="round"/>')


cranes = []
for s in (14, 66, 118, 170, 222):
    cranes.append(crane(wall_pt(WALL_S, s), N_S, D_S, 15.0))
for s in (64, 110, 200):
    cranes.append(crane(wall_pt(WALL_W, s), N_W, D_W, 14.0))
base.append('<g id="cranes" opacity="0.9">' + "".join(cranes) + '</g>')

base.append(f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ARM_D}" stroke="{INK}" stroke-width="34"/>'
            f'<path d="{ARM_D}" stroke="{ARM}" stroke-width="28"/></g>')
base.append(f'<g transform="translate(1232,122) rotate(32)"><rect x="-10" y="-10" width="20" height="20" rx="1.5" fill="{ARM}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle r="0" fill="none"/><circle cx="0" cy="0" r="5" fill="none" stroke="{INK}" stroke-width="1.2"/></g>')

# 地标符号与街名标注均已去除

# ---------------- 13. 指北针 ----------------
nx, ny = 1524, 248
base.append(f'''<g id="north" transform="translate({nx},{ny})" opacity="0.92">
  <circle r="25" fill="{PAPER}" fill-opacity="0.6" stroke="{INK}" stroke-width="0.9"/>
  <polygon points="-22,0 0,-5.5 22,0 0,5.5" fill="{INK}" opacity="0.55"/>
  <polygon points="0,-24 5.2,0 0,24 -5.2,0" fill="{INK}"/>
  <circle r="2.2" fill="{PAPER}"/>
  <text y="-31" text-anchor="middle" font-family="Georgia,serif" font-size="12" font-weight="700" fill="{INK}">N</text>
</g>''')

# ---------------- 17. 边框 + 坐标字母 ----------------
base.append(f'<rect x="20" y="20" width="{W-40}" height="{H-40}" fill="none" stroke="{INK}" stroke-width="1.8" opacity="0.72"/>')
base.append(f'<rect x="26" y="26" width="{W-52}" height="{H-52}" fill="none" stroke="{INK}" stroke-width="0.7" opacity="0.45"/>')
for k, ch in enumerate("ABCDEFGH"):
    gx = 20 + (W - 40) / 8 * (k + 0.5)
    base.append(f'<text x="{f(gx)}" y="15" text-anchor="middle" font-family="Georgia,serif" font-size="8.6" fill="{INKL}" opacity="0.85">{ch}</text>')
for k in range(6):
    gy = 20 + (H - 40) / 6 * (k + 0.5) + 3
    base.append(f'<text x="12" y="{f(gy)}" text-anchor="middle" font-family="Georgia,serif" font-size="8.6" fill="{INKL}" opacity="0.85">{k+1}</text>')

# ---------------- 18. 折痕 ----------------
folds = []
for fx0 in (400, 800, 1200):
    folds.append(f'<path d="M{fx0},0 V{H}" stroke="#6B6048" stroke-width="2" opacity="0.10"/>')
    folds.append(f'<path d="M{fx0+2.5},0 V{H}" stroke="#FFFFFF" stroke-width="1.6" opacity="0.34"/>')
folds.append(f'<path d="M0,600 H{W}" stroke="#6B6048" stroke-width="2" opacity="0.10"/>')
folds.append(f'<path d="M0,602.5 H{W}" stroke="#FFFFFF" stroke-width="1.6" opacity="0.34"/>')
base.append('<g id="folds">' + "".join(folds) + '</g>')

# ---------------- 19. 暗角 + 纸纹 ----------------
base.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
base.append(f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity="0.05" style="mix-blend-mode:multiply"/>')

# ---------------- defs 收尾 ----------------
defs.extend(clips)
defs.append(f'<clipPath id="seaclip"><path d="{SEA_D}"/></clipPath>')
defs.append(f'<clipPath id="landclip"><path d="M0,0 H{W} V{H} H0 Z {SEA_D}" clip-rule="evenodd"/></clipPath>')
defs.append(f'<clipPath id="hillclip"><path d="{HILL_D}"/></clipPath>')
# 陆地再挖掉山坡：城区路网只到山脚
defs.append(f'<clipPath id="landnohill" clip-rule="evenodd"><path d="M0,0 H{W} V{H} H0 Z {SEA_D} {HILL_D}"/></clipPath>')
defs.append(f'<radialGradient id="vig" cx="50%" cy="50%" r="72%"><stop offset="0.6" stop-color="#6E5C37" stop-opacity="0"/><stop offset="1" stop-color="#6E5C37" stop-opacity="0.22"/></radialGradient>')
defs.append('<linearGradient id="seaGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C4DFE7"/><stop offset="1" stop-color="#A6CCD9"/></linearGradient>')
defs.append('<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="11"/><feColorMatrix type="saturate" values="0"/></filter>')
defs.append('<filter id="tileShadow" x="-25%" y="-25%" width="150%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#2A2620" flood-opacity="0.32"/></filter>')

# ---------------- 上层板块 ----------------
SERIF = "'Noto Serif SC','Source Han Serif SC','Songti SC','SimSun',Georgia,serif"
SANS = "'Noto Sans SC','Microsoft YaHei','PingFang SC',sans-serif"
MONO = "ui-monospace,'SFMono-Regular',Menlo,Consolas,monospace"

ICONS = {
    "start": '<path d="M32 60 C22 46 12 35 12 24 A20 20 0 1 1 52 24 C52 35 42 46 32 60 Z"/><circle cx="32" cy="24" r="7"/>',
    "hospital": '<path d="M16 58 V10 H48 V58"/><path d="M27 58 V44 H37 V58"/><path d="M32 21 V37 M24 29 H40"/><path d="M11 58 H53"/>',
    "broadcast": '<path d="M10 27 L30 18 V48 L10 39 Z"/><path d="M13 39 V50 H18"/><path d="M39 24 Q47 33 39 42"/><path d="M47 17 Q60 33 47 49"/>',
    "signal": '<path d="M22 58 L32 12 L42 58"/><path d="M23 12 Q18 7 23 2"/><path d="M41 12 Q46 7 41 2"/><circle cx="32" cy="10" r="2.4"/><path d="M24 48 H40 M26.3 38 H37.7 M29 26 H35"/><path d="M24 48 L37.7 38 M40 48 L26.3 38 M26.3 38 L35 26 M37.7 38 L29 26"/>',
    "evac": '<path d="M14 58 V12 H32 V58"/><circle cx="27" cy="36" r="1.7" fill="#1E1C18" stroke="none"/><path d="M8 58 H56"/><path d="M33 34 H60 M52 26 L60 34 L52 42"/>',
}


def tile(code, name, accent, pips, x, y, rot, icon_key):
    p = [f'<g transform="translate({x},{y}) rotate({rot} 88 88)">']
    p.append(f'<rect x="0" y="0" width="176" height="176" rx="6" fill="#FBF7EA" stroke="#1E1C18" stroke-width="2.4" filter="url(#tileShadow)"/>')
    p.append('<rect x="7" y="7" width="162" height="162" rx="3" fill="none" stroke="#1E1C18" stroke-width="0.9" opacity="0.5"/>')
    p.append(f'<rect x="146" y="19" width="10" height="10" fill="{accent}" opacity="0.95"/>')
    p.append(f'<text x="19" y="29" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#1E1C18" opacity="0.55">{code}</text>')
    p.append(f'<g transform="translate(56,34)" fill="none" stroke="#1E1C18" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon_key]}</g>')
    p.append(f'<text x="88" y="132" text-anchor="middle" font-family="{SERIF}" font-size="26" font-weight="600" letter-spacing="3" fill="#1E1C18">{name}</text>')
    p.append('<path d="M66 143 H110" stroke="#1E1C18" stroke-width="1" opacity="0.5"/>')
    for k in range(3):
        cx0 = 88 + (k - 1) * 15
        fill = "#1E1C18" if k < pips else "none"
        p.append(f'<circle cx="{cx0}" cy="156" r="4.2" fill="{fill}" stroke="#1E1C18" stroke-width="1.2"/>')
    p.append('</g>')
    return "\n".join(p)


def dark_tile(code, x, y, rot):
    p = [f'<g transform="translate({x},{y}) rotate({rot} 88 88)">']
    p.append('<rect x="0" y="0" width="176" height="176" rx="6" fill="#2A2823" stroke="#17150F" stroke-width="2.4" filter="url(#tileShadow)"/>')
    p.append('<rect x="7" y="7" width="162" height="162" rx="3" fill="none" stroke="#EDE7D4" stroke-width="0.9" opacity="0.35"/>')
    p.append(f'<text x="19" y="29" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#EDE7D4" opacity="0.4">{code}</text>')
    p.append('<g fill="none" stroke="#EDE7D4" opacity="0.55" stroke-linecap="round">')
    p.append('<circle cx="88" cy="78" r="31" stroke-width="1.5"/>')
    p.append('<path d="M74 70 A17 17 0 0 1 102 70" stroke-width="1.5"/>')
    p.append('<path d="M68 60 A25 25 0 0 1 108 60" stroke-width="1.2" opacity="0.7"/>')
    p.append('<circle cx="88" cy="78" r="4.5" fill="#EDE7D4" stroke="none"/>')
    p.append('<path d="M66 100 L110 56" stroke-width="2.2"/>')
    p.append('</g>')
    p.append(f'<text x="88" y="137" text-anchor="middle" font-family="{SERIF}" font-size="17" letter-spacing="4" fill="#EDE7D4" opacity="0.85">区域板块</text>')
    p.append(f'<text x="88" y="156" text-anchor="middle" font-family="{SANS}" font-size="10.5" letter-spacing="1.5" fill="#EDE7D4" opacity="0.45">背面朝上 · 翻开前未知</text>')
    p.append('</g>')
    return "\n".join(p)


tiles_svg = []  # 上层板块已全部去除

# ---------------- 组装 ----------------
svg = f'''<svg id="map" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="静默区双层地图示例·塞雷诺·纸质地图底图">
<title>静默区 · 城市底图示例（塞雷诺 · 纸质地图版）</title>
<desc>参照意大利墨西拿实况改绘的虚构城市塞雷诺（Sereno）纸质印刷地图：浅色纸面、淡彩用地分区、黄白描边路网、铁路、港池码头岸壁与突堤吊机、集装箱堆场、折痕与坐标边框。</desc>
<defs>
{chr(10).join(defs)}
</defs>
<g id="basemap">
{chr(10).join(base)}
</g>
</svg>'''

page = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>静默区 · 城市底图示例（塞雷诺 · 纸质地图版）</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{ background: #E4DECD; color: #23211C; font-family: {SANS}; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }}
  header {{ display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }}
  h1 {{ margin: 0 0 6px; font-family: {SERIF}; font-size: 22px; font-weight: 600; letter-spacing: 3px; }}
  .sub {{ margin: 0; font-size: 13px; line-height: 1.6; color: #5E5A4F; max-width: 760px; }}
  .board {{ border-radius: 10px; overflow: hidden; background: {PAPER}; box-shadow: 0 10px 30px rgba(40,34,24,.22); border: 1px solid #CBC5B3; line-height: 0; }}
  #map {{ display: block; width: 100%; height: auto; }}
  footer {{ display: flex; flex-wrap: wrap; gap: 6px 28px; margin-top: 14px; font-size: 12.5px; line-height: 1.6; color: #5E5A4F; }}
  footer b {{ font-weight: 600; color: #35322A; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>静默区 · 城市底图示例（塞雷诺 · 纸质地图版）</h1>
      <p class="sub">底图改为真正印刷城市地图的语言：浅色纸面与淡彩用地分区（米黄住宅 / 淡粉中心 / 淡紫港区 / 浅绿公园），带描边的黄白路网、楼房轮廓，铁路、水深注记；港池为折线码头岸壁，配突堤、吊机、浮码头、集装箱堆场与仓库，纸面折痕和坐标边框。</p>
    </div>
  </header>
  <div class="board" id="board">
    {svg}
  </div>
  <footer>
    <span><b>底图</b>：纸质城市地图（淡彩用地分区 + 黄白描边路网 + 楼房轮廓 + 铁路 + 港池码头/突堤/吊机/堆场/仓库 + 防波堤 + 山坡等高线 + 折痕；程序生成示意，不是测绘）</span>
  </footer>
</div>
</body>
</html>'''

out = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\静默区-底图示例-塞雷诺-纸质版.html"
with open(out, "w", encoding="utf-8") as fp:
    fp.write(page)
print("written", out, len(page), "chars; zones:", {k: len(v) for k, v in zone_paths.items()}, "parks:", len(park_cells))
