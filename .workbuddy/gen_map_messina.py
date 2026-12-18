# -*- coding: utf-8 -*-
"""《静默区》双层地图示例 · 墨西拿（Messina, 意大利西西里）
参照实况：城市紧贴墨西拿海峡；天然良港由一条镰刀形防波堤（Braccio di San Raineri）环抱；
1908 年地震后重建的中心城区是规整方格街区；背后是佩洛里塔尼山坡；海上轮渡/货轮穿梭。
撤离点（A-05）放在港区渡轮码头一带。"""
import math, random

random.seed(20261220)
W, H = 1600, 1200

# palette
LAND  = "#DBD7CB"
ROAD  = "#EFEADC"
SEC   = "#E5E0D1"
PARK  = "#C1CCA7"
TREE  = "#9DAE85"
WATER = "#A3C0C4"
BANK  = "#5E848B"
BLDGS = ["#908D83", "#888579", "#9A978D", "#817E74", "#8C897F", "#959287"]
INK   = "#3E3B32"
HILL  = "#CBCDB6"
HILL_L= "#B2B59B"
ARM   = "#DAD6C9"
ROADL = "#F3EFE2"


def f(x): return f"{x:.1f}"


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


# ---------------- 街区网格（略倾，贴海岸方向） ----------------
ROT = math.radians(-4)
cR, sR = math.cos(ROT), math.sin(ROT)
CX, CY = 620, 660
CELL = 186


def to_world(u, v):
    return (CX + u * cR - v * sR, CY + u * sR + v * cR)


def to_uv(x, y):
    px, py = x - CX, y - CY
    return (px * cR + py * sR, -px * sR + py * cR)


def tw(u, v):
    """道路专用坐标：叠正弦扰动，让街道顺地形轻微弯折。"""
    u2 = u + 13.0 * math.sin(v / 250.0 + 0.5) + 5.5 * math.sin(v / 115.0 + 1.7)
    v2 = v + 11.0 * math.sin(u / 235.0 + 0.2) + 4.5 * math.sin(u / 108.0 + 0.9)
    return (CX + u2 * cR - v2 * sR, CY + u2 * sR + v2 * cR)


def cell_center(i, j):
    return to_world((i + 0.5) * CELL, (j + 0.5) * CELL)


# ---------------- 佩洛里塔尼山坡（左上） ----------------
HILL_EDGE = [(560, 0), (548, 70), (515, 170), (470, 260), (405, 340),
             (320, 420), (215, 470), (95, 505), (0, 520)]
HILL_POLY = [(0, 0), (560, 0)] + HILL_EDGE[1:] + [(0, 520)]
HILL_D = "M0,0 L560,0 " + smooth_open(HILL_EDGE)[1:] + " Z"

# ---------------- 海岸线与港池（自下而上） ----------------
COAST = [
    (1085, 1200), (1100, 1120), (1135, 1010), (1180, 890), (1220, 770),
    (1252, 650), (1262, 540), (1252, 448), (1240, 432),
    # 港池（近圆形大港池）：南岸 → 西岸 → 北岸 → 北口
    (1190, 405), (1110, 398), (1030, 390), (970, 360), (945, 300),
    (952, 235), (990, 185), (1050, 164), (1120, 148), (1150, 142),
    (1168, 80), (1148, 0),
]
SEA_D = (f"M{COAST[-1][0]},{COAST[-1][1]} L{W},0 L{W},{H} L{COAST[0][0]},{COAST[0][1]} "
         + smooth_open(COAST)[1:] + " Z")

# 镰刀形防波堤（圣·莱内里臂）
ARM_PTS = [(1238, 440), (1290, 410), (1318, 340), (1320, 265), (1292, 200),
           (1255, 158), (1222, 138)]
ARM_D = smooth_open(ARM_PTS)

# ---------------- 底图组装 ----------------
base = []
defs = []
base.append(f'<rect width="{W}" height="{H}" fill="{LAND}"/>')

# ---- 公园格 ----
park_cells = set()
for i in range(-5, 7):
    for j in range(-6, 6):
        cxw, cyw = cell_center(i, j)
        if cxw < -60 or cxw > 1080 or cyw < -60 or cyw > H + 60:
            continue
        if point_in_poly(cxw, cyw, HILL_POLY):
            continue
        if random.random() < 0.12:
            park_cells.add((i, j))

parks_svg = ['<g id="parks">']
trees_svg = []
for (i, j) in sorted(park_cells):
    u0, v0 = i * CELL, j * CELL
    u1, v1 = u0 + CELL, v0 + CELL
    q = [to_world(u0, v0), to_world(u1, v0), to_world(u1, v1), to_world(u0, v1)]
    parks_svg.append(f'<path d="{poly_d(q)}" fill="{PARK}"/>')
    cx0, cy0 = cell_center(i, j)
    for t in range(2):
        ang = random.uniform(0, math.pi)
        L = random.uniform(48, 68)
        off = random.uniform(-34, 34)
        ox = cx0 + off * math.cos(ang + 1.57)
        oy = cy0 + off * math.sin(ang + 1.57)
        p1 = (ox - math.cos(ang) * L, oy - math.sin(ang) * L)
        pm = (ox + random.uniform(-15, 15), oy + random.uniform(-15, 15))
        p2 = (ox + math.cos(ang) * L, oy + math.sin(ang) * L)
        trees_svg.append(f'<path d="{smooth_open([p1, pm, p2])}" fill="none" stroke="{ROADL}" stroke-width="3.6" stroke-linecap="round" opacity="0.9"/>')
    for _ in range(11):
        ang = random.uniform(0, 6.283)
        rr = random.uniform(0, 82)
        tx, ty = cx0 + rr * math.cos(ang) * 0.85, cy0 + rr * math.sin(ang) * 0.85
        tu, tv = to_uv(tx, ty)
        if not (u0 + 14 < tu < u1 - 14 and v0 + 14 < tv < v1 - 14):
            continue
        if random.random() < 0.7:
            trees_svg.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="{f(random.uniform(4, 7))}" fill="{TREE}"/>')
parks_svg.append('</g>')
base.extend(parks_svg)
base.extend(trees_svg)

# ---- 街巷 + 建筑 ----
clips = []
local_d = []
bldg_svg = ['<g id="buildings" stroke-linejoin="round" stroke-linecap="round">']
n_b = 0
for i in range(-6, 8):
    for j in range(-7, 7):
        cxw, cyw = cell_center(i, j)
        if cxw < -140 or cxw > 1340 or cyw < -140 or cyw > H + 140:
            continue
        if point_in_poly(cxw, cyw, HILL_POLY):
            continue
        if (i, j) in park_cells:
            continue
        u0, v0 = i * CELL, j * CELL
        u1, v1 = u0 + CELL, v0 + CELL
        q = [to_world(u0, v0), to_world(u1, v0), to_world(u1, v1), to_world(u0, v1)]
        cid = f"cl{i}_{j}"
        clips.append(f'<clipPath id="{cid}"><path d="{poly_d(q)}"/></clipPath>')

        ang = random.choice([0.0, 0.42, 0.92, 1.28, -0.30, 0.70, 1.05, -0.55, 0.33, 1.45, 1.75])
        f1 = (math.cos(ang), math.sin(ang))
        f2 = (-math.sin(ang), math.cos(ang))
        g = random.uniform(38, 50)

        seg = []
        k0 = int(math.ceil(-142 / g)); k1 = int(math.floor(142 / g))
        for k in range(k0, k1 + 1):
            if random.random() < 0.20:
                continue
            o = k * g
            ax, ay = cxw - f1[0] * 150 + f2[0] * o, cyw - f1[1] * 150 + f2[1] * o
            bx, by = cxw + f1[0] * 150 + f2[0] * o, cyw + f1[1] * 150 + f2[1] * o
            seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
            ax, ay = cxw - f2[0] * 150 + f1[0] * o, cyw - f2[1] * 150 + f1[1] * o
            bx, by = cxw + f2[0] * 150 + f1[0] * o, cyw + f2[1] * 150 + f1[1] * o
            seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
        local_d.append((cid, " ".join(seg)))

        for m in range(k0, k1):
            for n in range(k0, k1):
                a_m, b_n = m * g, n * g
                corners_ab = [(a_m, b_n), (a_m + g, b_n), (a_m + g, b_n + g), (a_m, b_n + g)]
                ok = True
                for (aa, bb) in corners_ab:
                    wx = cxw + f1[0] * aa + f2[0] * bb
                    wy = cyw + f1[1] * aa + f2[1] * bb
                    tu, tv = to_uv(wx, wy)
                    if not (u0 + 14 < tu < u1 - 14 and v0 + 14 < tv < v1 - 14):
                        ok = False
                        break
                if not ok:
                    continue
                r = random.random()
                if r < 0.04:
                    continue

                def wp(aa, bb):
                    return (cxw + f1[0] * aa + f2[0] * bb, cyw + f1[1] * aa + f2[1] * bb)

                col = random.choice(BLDGS)
                if r < 0.25:
                    w2 = g * 0.5 - 8
                    h2 = g * random.uniform(0.5, 0.74)
                    for side in range(2):
                        aa0 = a_m + (g * 0.12 if side == 0 else g * 0.5 + 2)
                        bb0 = b_n + g * 0.14
                        pts = [wp(aa0, bb0), wp(aa0 + w2, bb0), wp(aa0 + w2, bb0 + h2), wp(aa0, bb0 + h2)]
                        bldg_svg.append(f'<path d="{poly_d(pts)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                        n_b += 1
                else:
                    ia = random.uniform(4.2, 9.0); ib = random.uniform(4.2, 9.0)
                    w = g * random.uniform(0.50, 0.84); h = g * random.uniform(0.46, 0.82)
                    ia = min(ia, g - w - 4.2); ib = min(ib, g - h - 4.2)
                    aa0, bb0 = a_m + ia, b_n + ib
                    aa1, bb1 = aa0 + w, bb0 + h
                    pts = [wp(aa0, bb0), wp(aa1, bb0), wp(aa1, bb1), wp(aa0, bb1)]
                    bldg_svg.append(f'<path d="{poly_d(pts)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                    n_b += 1
                    if random.random() < 0.30:
                        if random.random() < 0.5:
                            ww = g * random.uniform(0.20, 0.34); wh = h * random.uniform(0.45, 0.75)
                            if aa1 + ww < a_m + g - 5.0:
                                pts2 = [wp(aa1 - 2, bb0), wp(aa1 + ww, bb0), wp(aa1 + ww, bb0 + wh), wp(aa1 - 2, bb0 + wh)]
                                bldg_svg.append(f'<path d="{poly_d(pts2)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                                n_b += 1
                        else:
                            hh = g * random.uniform(0.20, 0.32); ww = w * random.uniform(0.45, 0.75)
                            if bb1 + hh < b_n + g - 5.0:
                                pts2 = [wp(aa0, bb1 - 2), wp(aa0 + ww, bb1 - 2), wp(aa0 + ww, bb1 + hh), wp(aa0, bb1 + hh)]
                                bldg_svg.append(f'<path d="{poly_d(pts2)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                                n_b += 1
bldg_svg.append('</g>')

defs.append('<defs>')
defs.extend(clips)
defs.append('</defs>')

base.extend(bldg_svg)
base.append(f'<g id="local-streets" fill="none" stroke="{ROAD}" stroke-width="2.2" stroke-linecap="round" opacity="0.30">')
for cid, d in local_d:
    if d:
        base.append(f'<path clip-path="url(#{cid})" d="{d}"/>')
base.append('</g>')

# ---- 主干道（偶数 k） / 次干道（奇数 k），弯曲 ----
sec_d, maj_d = [], []
for k in range(-10, 11):
    u = k * CELL
    d1 = smooth_open([tw(u, t) for t in range(-1250, 1251, 75)])
    d2 = smooth_open([tw(t, u) for t in range(-1350, 1351, 75)])
    (maj_d if k % 2 == 0 else sec_d).extend([d1, d2])

base.append(f'<g id="secondary" fill="none" stroke="{SEC}" stroke-width="6.4" stroke-linecap="round">')
base.append(f'<path d="{" ".join(sec_d)}"/>')
base.append('</g>')
base.append(f'<g id="major" fill="none" stroke="{ROAD}" stroke-width="11" stroke-linecap="round">')
base.append(f'<path d="{" ".join(maj_d)}"/>')
base.append('</g>')

# ---- 海（墨西拿海峡）+ 海岸线 ----
base.append(f'<path d="{SEA_D}" fill="url(#seaGrad)"/>')

# 水纹
waves = []
for _ in range(26):
    wy = random.uniform(50, H - 50)
    wx = random.uniform(1330, W - 60) if wy < 450 else random.uniform(1260, W - 60)
    waves.append(f'<path d="M{f(wx)},{f(wy)} q 9,-4.5 18,0 t 18,0" opacity="0.4"/>')
base.append(f'<g fill="none" stroke="#EAF2F1" stroke-width="2" stroke-linecap="round">{"".join(waves)}</g>')

base.append(f'<path d="{smooth_open(COAST)}" fill="none" stroke="{BANK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')

# 港内小突堤
base.append(f'<g fill="none" stroke="{ROADL}" stroke-width="9" stroke-linecap="round">'
            f'<path d="M1058,388 L1058,350"/><path d="M1116,394 L1116,358"/>'
            f'<path d="M950,272 L992,272"/><path d="M948,238 L984,238"/>'
            f'<path d="M1160,400 L1160,372"/></g>')

# 镰刀形防波堤
base.append(f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ARM_D}" stroke="{INK}" stroke-width="38"/>'
            f'<path d="{ARM_D}" stroke="{ARM}" stroke-width="32"/>'
            f'<path d="{ARM_D}" stroke="{ROADL}" stroke-width="7"/></g>')
# 堤头的小堡（圣·萨尔瓦托雷堡）
base.append(f'<g transform="translate(1214,138) rotate(32)"><rect x="-13" y="-13" width="26" height="26" rx="2" fill="{ARM}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="0" cy="0" r="5.5" fill="none" stroke="{INK}" stroke-width="1.4"/></g>')

# ---- 船 ----
def ship(x, y, L, ang, kind="ferry"):
    w = L * 0.155
    p = [f'<g transform="translate({f(x)},{f(y)}) rotate({ang})">']
    p.append(f'<path d="M{f(-L*0.5)},{f(-w)} L{f(L*0.16)},{f(-w)} Q{f(L*0.5)},{f(-w*0.8)} {f(L*0.5)},0 Q{f(L*0.5)},{f(w*0.8)} {f(L*0.16)},{f(w)} L{f(-L*0.5)},{f(w)} Z" fill="#F8F4E8" stroke="{INK}" stroke-width="1.5"/>')
    if kind == "ferry":
        p.append(f'<rect x="{f(-L*0.30)}" y="{f(-w*0.62)}" width="{f(L*0.42)}" height="{f(w*1.24)}" rx="2" fill="#EAE5D6" stroke="{INK}" stroke-width="1.3"/>')
        p.append(f'<rect x="{f(-L*0.02)}" y="{f(-w*0.38)}" width="{f(L*0.22)}" height="{f(w*0.76)}" rx="1.5" fill="#F8F4E8" stroke="{INK}" stroke-width="1.1"/>')
        for fx in (-L * 0.22, -L * 0.10):
            p.append(f'<circle cx="{f(fx)}" cy="0" r="{f(w*0.28)}" fill="#8A6A5C" stroke="{INK}" stroke-width="1"/>')
    elif kind == "cargo":
        for k in range(4):
            bx = -L * 0.42 + k * L * 0.13
            col = "#B9B3A4" if k % 2 else "#A8A294"
            p.append(f'<rect x="{f(bx)}" y="{f(-w*0.66)}" width="{f(L*0.11)}" height="{f(w*1.32)}" fill="{col}" stroke="{INK}" stroke-width="0.9" opacity="0.92"/>')
        p.append(f'<rect x="{f(L*0.16)}" y="{f(-w*0.55)}" width="{f(L*0.17)}" height="{f(w*1.1)}" fill="#EAE5D6" stroke="{INK}" stroke-width="1.1"/>')
        p.append(f'<rect x="{f(L*0.20)}" y="{f(-w*0.22)}" width="{f(L*0.06)}" height="{f(w*0.44)}" fill="#8A6A5C" stroke="{INK}" stroke-width="0.8"/>')
    else:
        p.append(f'<rect x="{f(-L*0.16)}" y="{f(-w*0.5)}" width="{f(L*0.30)}" height="{f(w)}" rx="1.5" fill="#EAE5D6" stroke="{INK}" stroke-width="1"/>')
    p.append(f'<path d="M{f(-L*0.56)},{f(-w*0.5)} L{f(-L*0.9)},{f(-w*0.9)} M{f(-L*0.56)},{f(w*0.5)} L{f(-L*0.9)},{f(w*0.9)}" stroke="#F5F2E8" stroke-width="2.2" stroke-linecap="round" opacity="0.6"/>')
    p.append('</g>')
    return "".join(p)

ships_svg = ['<g id="ships">']
ships_svg.append(ship(1350, 96, 100, 152, "ferry"))
ships_svg.append(ship(1480, 950, 124, -92, "cargo"))
ships_svg.append(ship(1048, 300, 36, -30, "boat"))
ships_svg.append('</g>')
base.extend(ships_svg)

# 渡轮航线（自港池出海，向东出图）
route_d = smooth_open([(1196, 150), (1280, 120), (1420, 82), (1600, 20)])
base.append(f'<path d="{route_d}" fill="none" stroke="#F5F2E8" stroke-width="3" stroke-dasharray="10 10" opacity="0.65"/>')

# 海名
base.append(f'<text x="1444" y="462" text-anchor="middle" transform="rotate(-20 1444 462)" font-family="Georgia,\'Times New Roman\',serif" font-style="italic" font-size="20" letter-spacing="5" fill="#4C7178" opacity="0.85">STRETTO DI MESSINA</text>')

# ---- 滨海大道（海岸内侧） ----
prom = smooth_open([(1064, 1200), (1078, 1120), (1112, 1010), (1157, 890), (1197, 770),
                    (1229, 650), (1239, 540), (1226, 458)])
base.append(f'<path d="{prom}" fill="none" stroke="{ROAD}" stroke-width="11" stroke-linecap="round"/>')

# ---- 山坡（佩洛里塔尼） ----
base.append(f'<path d="{HILL_D}" fill="{HILL}"/>')
defs.append(f'<clipPath id="hillclip"><path d="{HILL_D}"/></clipPath>')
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
base.append(f'<g clip-path="url(#hillclip)" fill="none" stroke="{HILL_L}" stroke-width="1.7" opacity="0.8">{"".join(cont)}</g>')

# 山坡弯路
hill_roads = [
    ([(20, 430), (150, 390), (260, 320), (360, 230), (440, 120), (470, 20)], 9),
    ([(260, 320), (200, 240), (120, 170), (40, 100)], 6.5),
    ([(200, 240), (285, 182), (325, 88)], 6.5),
]
hr = []
for pts, w in hill_roads:
    hr.append(f'<path d="{smooth_open(pts)}" stroke-width="{w}"/>')
base.append(f'<g fill="none" stroke="{ROAD}" stroke-linecap="round">{"".join(hr)}</g>')

# 山坡树
htrees = []
tries = 0
while len(htrees) < 85 and tries < 2000:
    tries += 1
    tx = random.uniform(16, 560)
    ty = random.uniform(16, 510)
    if not point_in_poly(tx, ty, HILL_POLY):
        continue
    htrees.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="{f(random.uniform(4, 7))}" fill="{TREE}" opacity="0.85"/>')
base.append(f'<g>{"".join(htrees)}</g>')
base.append(f'<path d="{HILL_D}" fill="none" stroke="#A9AB92" stroke-width="2" opacity="0.7"/>')
base.append(f'<text x="150" y="395" text-anchor="middle" transform="rotate(-24 150 395)" font-family="Georgia,\'Times New Roman\',serif" font-style="italic" font-size="17" letter-spacing="4" fill="#7E8169" opacity="0.85">MONTI PELORITANI</text>')

# ---- 指北针 & 比例尺 ----
nx, ny = W - 92, 86
base.append(f'''<g id="cartouche" fill="none" stroke="{INK}" stroke-width="1.3" opacity="0.85">
  <circle cx="{nx}" cy="{ny}" r="26"/>
  <path d="M{nx} {ny - 36} L{nx} {ny + 30}" stroke-width="0.9"/>
  <path d="M{nx - 9} {ny + 6} L{nx} {ny - 36} L{nx + 9} {ny + 6} L{nx} {ny - 2} Z" fill="{INK}" stroke="none"/>
  <text x="{nx}" y="{ny + 50}" text-anchor="middle" font-size="15" fill="{INK}" stroke="none" font-family="Georgia,'Times New Roman',serif">N</text>
</g>''')
sx0, sy0 = 54, H - 60
base.append(f'''<g id="scale" opacity="0.85">
  <path d="M{sx0} {sy0} H{sx0 + 150} M{sx0} {sy0 - 5} V{sy0 + 5} M{sx0 + 50} {sy0 - 4} V{sy0 + 4} M{sx0 + 150} {sy0 - 5} V{sy0 + 5}" fill="none" stroke="{INK}" stroke-width="1.4"/>
  <text x="{sx0}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1">0</text>
  <text x="{sx0 + 50}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1" text-anchor="middle">250</text>
  <text x="{sx0 + 150}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1" text-anchor="end">750 m</text>
</g>''')

# ---------------- 上层板块（同前一版） ----------------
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


TILES = [
    ("A-01", "起点", "#3E7A63", 0, 560, 800, -4, "start"),
    ("A-02", "医院", "#A64B3C", 2, 690, 495, 3, "hospital"),
    ("A-03", "广播站", "#3F5E7A", 1, 350, 580, -2, "broadcast"),
    ("A-04", "信号塔", "#9A7327", 2, 150, 150, 4, "signal"),
    ("A-05", "撤离点", "#5E5177", 0, 1000, 455, -4, "evac"),
]
tiles_svg = ['<g id="tiles">']
for t in TILES:
    tiles_svg.append(tile(*t))
tiles_svg.append(dark_tile("A-06", 736, 250, 5))
tiles_svg.append('</g>')

# ---------------- 组装 ----------------
svg = f'''<svg id="map" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="静默区双层地图示例·墨西拿">
<title>静默区 · 双层地图示例（墨西拿）</title>
<desc>参照意大利墨西拿实况：东南侧是墨西拿海峡，城边是镰刀形防波堤环抱的港池，中心为方格街区，左上是佩洛里塔尼山坡；上层压着区域板块，撤离点在港区渡轮码头一带。</desc>
<defs>
<linearGradient id="seaGrad" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#AEC8CB"/>
  <stop offset="0.55" stop-color="#9FBDC2"/>
  <stop offset="1" stop-color="#8FB2B9"/>
</linearGradient>
<filter id="tileShadow" x="-25%" y="-25%" width="150%" height="150%">
  <feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#2A2620" flood-opacity="0.32"/>
</filter>
{chr(10).join(defs)}
</defs>
<g id="basemap">
{chr(10).join(base)}
</g>
{chr(10).join(tiles_svg)}
</svg>'''

page = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>静默区 · 双层地图示例（墨西拿）</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{ background: #E7E3D7; color: #23211C; font-family: {SANS}; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }}
  header {{ display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }}
  h1 {{ margin: 0 0 6px; font-family: {SERIF}; font-size: 22px; font-weight: 600; letter-spacing: 3px; }}
  .sub {{ margin: 0; font-size: 13px; line-height: 1.6; color: #5E5A4F; max-width: 720px; }}
  .seg {{ display: inline-flex; background: #D8D3C4; border-radius: 8px; padding: 3px; gap: 2px; }}
  .seg button {{ appearance: none; border: 0; background: transparent; cursor: pointer; font-family: inherit; font-size: 13px; color: #4A463C; padding: 7px 14px; border-radius: 6px; letter-spacing: 1px; transition: background .2s ease, color .2s ease; }}
  .seg button:hover {{ color: #1E1C18; }}
  .seg button.on {{ background: #F7F3E8; color: #1E1C18; box-shadow: 0 1px 2px rgba(30,26,20,.18); }}
  .board {{ border-radius: 10px; overflow: hidden; background: {LAND}; box-shadow: 0 10px 30px rgba(40,34,24,.22); border: 1px solid #CFC9B8; line-height: 0; }}
  #map {{ display: block; width: 100%; height: auto; }}
  #basemap, #tiles {{ transition: opacity .35s ease; }}
  .board[data-view="base"] #tiles {{ opacity: 0; }}
  .board[data-view="top"] #basemap {{ opacity: 0; }}
  footer {{ display: flex; flex-wrap: wrap; gap: 6px 28px; margin-top: 14px; font-size: 12.5px; line-height: 1.6; color: #5E5A4F; }}
  footer b {{ font-weight: 600; color: #35322A; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>静默区 · 双层地图示例（墨西拿）</h1>
      <p class="sub">参照意大利墨西拿（Messina）：城市贴着墨西拿海峡，一条镰刀形防波堤环抱出天然良港；1908 年地震后重建的中心是规整方格街区，后面是佩洛里塔尼山坡。撤离点在港区渡轮码头一带。</p>
    </div>
    <div class="seg" role="group" aria-label="图层切换">
      <button data-view="stack" class="on">叠合</button>
      <button data-view="base">只看底图</button>
      <button data-view="top">只看上层板块</button>
    </div>
  </header>
  <div class="board" id="board" data-view="stack">
    {svg}
  </div>
  <footer>
    <span><b>底图</b>：方格街区（主干道 + 次干道 + 淡街巷，{n_b} 栋建筑）+ 港池与防波堤 + 山坡 + 海峡（程序生成的示意，不是测绘）</span>
    <span><b>上层</b>：起点 / 医院 / 广播站 / 信号塔 / 撤离点 + 一块背面朝上的暗置板块</span>
  </footer>
</div>
<script>
  var board = document.getElementById('board');
  var btns = document.querySelectorAll('.seg button');
  btns.forEach(function (b) {{
    b.addEventListener('click', function () {{
      btns.forEach(function (x) {{ x.classList.remove('on'); }});
      b.classList.add('on');
      board.setAttribute('data-view', b.getAttribute('data-view'));
    }});
  }});
</script>
</body>
</html>'''

out = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\静默区-底图示例-墨西拿.html"
with open(out, "w", encoding="utf-8") as fp:
    fp.write(page)
print("written", out, len(page), "chars; buildings:", n_b, "parks:", len(park_cells))
