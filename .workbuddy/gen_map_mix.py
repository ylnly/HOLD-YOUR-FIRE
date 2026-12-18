# -*- coding: utf-8 -*-
"""《静默区》双层地图示例 · 融合版：黑白路网版的城市骨架（环线/放射/超街区/稠密街巷）
   + 彩色街区版的表现语言（灰地白路、建筑体块、公园/水系、环岛）。"""
import math, random

random.seed(20261219)
W, H = 1600, 1200
CX, CY = 770, 590

# palette（沿用彩色版压旧的色调）
LAND  = "#DBD7CB"
ROAD  = "#EFEADC"
PARK  = "#C1CCA7"
TREE  = "#A7B58A"
WATER = "#A3C0C4"
BANK  = "#70939A"
BLDGS = ["#908D83", "#888579", "#9A978D", "#817E74", "#8C897F", "#959287"]
INK   = "#3E3B32"
ORANGE = "#E28B2B"
RED    = "#C6473B"
BLUE   = "#4E86B8"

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

# ---------------- 主方向 / 坐标 ----------------
ROT = math.radians(-8)
cR, sR = math.cos(ROT), math.sin(ROT)
CELL = 188

def to_world(u, v):
    return (CX + u * cR - v * sR, CY + u * sR + v * cR)

def to_uv(x, y):
    px, py = x - CX, y - CY
    return (px * cR + py * sR, -px * sR + py * cR)

def tw(u, v):
    """道路专用坐标：在网格上叠正弦扰动，让街道轻微弯曲（参照萨拉热窝顺河谷弯的街道）。"""
    u2 = u + 13.0 * math.sin(v / 250.0 + 0.5) + 5.5 * math.sin(v / 115.0 + 1.7)
    v2 = v + 11.0 * math.sin(u / 235.0 + 0.2) + 4.5 * math.sin(u / 108.0 + 0.9)
    return (CX + u2 * cR - v2 * sR, CY + u2 * sR + v2 * cR)

def cell_center(i, j):
    return to_world((i + 0.5) * CELL, (j + 0.5) * CELL)

TILE_RECTS = [(300, 778, 176, 176), (556, 244, 176, 176), (884, 596, 176, 176),
              (1150, 296, 176, 176), (1118, 848, 176, 176), (428, 520, 176, 176)]

def hits_tile(x, y, pad=60):
    for (tx, ty, tw, th) in TILE_RECTS:
        if tx - pad < x < tx + tw + pad and ty - pad < y < ty + th + pad:
            return True
    return False

# ---------------- 先规划：环岛位置、公园格、水 ----------------
# 环岛：挑一个主干道路口（偶数 k, l 的交叉点），避开板块
best = None
for k in range(-4, 6):
    for l in range(-4, 5):
        x, y = to_world(2 * k * CELL, 2 * l * CELL)
        if not (130 < x < W - 130 and 130 < y < H - 130):
            continue
        if hits_tile(x, y, 96):
            continue
        dd = (x - 1230) ** 2 + (y - 650) ** 2
        if best is None or dd < best[0]:
            best = (dd, x, y)
ra_x, ra_y = best[1], best[2]

# 公园格（含左上角放池塘的一块）
park_cells = set()
for i in range(-6, 6):
    for j in range(-5, 5):
        wx, wy = cell_center(i, j)
        if -80 < wx < W + 80 and -80 < wy < H + 80 and random.random() < 0.13:
            park_cells.add((i, j))
# 找靠左上角的格子放池塘
pond_cell = None
pd = None
for i in range(-6, 6):
    for j in range(-5, 5):
        wx, wy = cell_center(i, j)
        d2 = (wx - 230) ** 2 + (wy - 200) ** 2
        if pd is None or d2 < pd[0]:
            pd = (d2, i, j)
pond_cell = (pd[1], pd[2])
park_cells.add(pond_cell)
pond_cx, pond_cy = cell_center(*pond_cell)

# 河流（自左下向右下蜿蜒）
river_ctrl = [(-140, 960), (150, 890), (420, 960), (700, 900), (980, 1000),
              (1280, 950), (1520, 1040), (1740, 1030)]
river_d = smooth_open(river_ctrl)
river_samples = []
for s in range(0, 61):
    t = s / 60
    # 采样点直接沿控制点线性插值（够用来做避让）
    seg = t * (len(river_ctrl) - 1)
    k0 = min(int(seg), len(river_ctrl) - 2)
    lt = seg - k0
    river_samples.append((river_ctrl[k0][0] + (river_ctrl[k0 + 1][0] - river_ctrl[k0][0]) * lt,
                          river_ctrl[k0][1] + (river_ctrl[k0 + 1][1] - river_ctrl[k0][1]) * lt))

def near_river(x, y, r):
    rr = r * r
    for (sx, sy) in river_samples[::2]:
        if (sx - x) ** 2 + (sy - y) ** 2 < rr:
            return True
    return False

def near_pond(x, y, r=70):
    return (x - pond_cx) ** 2 + (y - pond_cy) ** 2 < r * r

# ---------------- 生成 ----------------
base = []
defs = []
base.append(f'<rect width="{W}" height="{H}" fill="{LAND}"/>')

# 公园 + 树 + 池塘
parks_svg = ['<g id="parks">']
trees_svg = []
pond_svg = []
for (i, j) in sorted(park_cells):
    u0, v0 = i * CELL, j * CELL
    u1, v1 = u0 + CELL, v0 + CELL
    q = [to_world(u0, v0), to_world(u1, v0), to_world(u1, v1), to_world(u0, v1)]
    parks_svg.append(f'<path d="{poly_d(q)}" fill="{PARK}"/>')
    # 游园小径
    cx0, cy0 = cell_center(i, j)
    for t in range(2):
        ang = random.uniform(0, math.pi)
        L = random.uniform(48, 68)
        off = random.uniform(-34, 34)
        ox = cx0 + off * math.cos(ang + 1.57); oy = cy0 + off * math.sin(ang + 1.57)
        p1 = (ox - math.cos(ang) * L, oy - math.sin(ang) * L)
        pm = (ox + random.uniform(-15, 15), oy + random.uniform(-15, 15))
        p2 = (ox + math.cos(ang) * L, oy + math.sin(ang) * L)
        base_park_trail = f'<path d="{smooth_open([p1, pm, p2])}" fill="none" stroke="{ROAD}" stroke-width="3.6" stroke-linecap="round" opacity="0.9"/>'
        trees_svg.append(base_park_trail)
    # 树点（池塘格里避开池塘）
    for _ in range(12):
        ang = random.uniform(0, 6.283); rr = random.uniform(0, 86)
        tx, ty = cx0 + rr * math.cos(ang) * 0.85, cy0 + rr * math.sin(ang) * 0.85
        tu, tv = to_uv(tx, ty)
        if not (u0 + 16 < tu < u1 - 16 and v0 + 16 < tv < v1 - 16):
            continue
        if (i, j) == pond_cell and near_pond(tx, ty, 74):
            continue
        if random.random() < 0.72:
            trees_svg.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="{f(random.uniform(4, 7))}" fill="{TREE}"/>')
parks_svg.append('</g>')

# 池塘（池塘格中心）
blob = []
for k in range(16):
    t = 2 * math.pi * k / 16
    r = 1 + 0.15 * math.sin(3 * t + 0.4) + 0.07 * math.sin(5 * t + 1.3)
    blob.append((pond_cx + math.cos(t) * 52 * r, pond_cy + math.sin(t) * 58 * r))
pond_svg.append(f'<path d="{smooth_closed(blob)}" fill="{WATER}" stroke="{BANK}" stroke-width="4" stroke-linejoin="round"/>')

base.extend(parks_svg)
base.extend(trees_svg)
base.extend(pond_svg)

# 河流
base.append(f'<path d="{river_d}" fill="none" stroke="{BANK}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>')
base.append(f'<path d="{river_d}" fill="none" stroke="{WATER}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')
# 河心浅纹
base.append(f'<path d="{river_d}" fill="none" stroke="#B4CFD2" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>')

# 街巷 + 建筑
clips = []
local_d = []
bldg_svg = ['<g id="buildings" stroke-linejoin="round" stroke-linecap="round">']
n_b = 0

for i in range(-7, 7):
    for j in range(-6, 6):
        cxw, cyw = cell_center(i, j)
        if cxw < -120 or cxw > W + 120 or cyw < -120 or cyw > H + 120:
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

        # 街巷线（裁剪到格子）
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

        # 每个街块里放建筑
        for m in range(k0, k1):
            for n in range(k0, k1):
                a_m, b_n = m * g, n * g
                corners_ab = [(a_m, b_n), (a_m + g, b_n), (a_m + g, b_n + g), (a_m, b_n + g)]
                ok = True
                for (aa, bb) in corners_ab:
                    wx = cxw + f1[0] * aa + f2[0] * bb
                    wy = cyw + f1[1] * aa + f2[1] * bb
                    tu, tv = to_uv(wx, wy)
                    if not (u0 + 17 < tu < u1 - 17 and v0 + 17 < tv < v1 - 17):
                        ok = False
                        break
                if not ok:
                    continue
                bcx = cxw + f1[0] * (a_m + g / 2) + f2[0] * (b_n + g / 2)
                bcy = cyw + f1[1] * (a_m + g / 2) + f2[1] * (b_n + g / 2)
                if near_river(bcx, bcy, 30) or near_pond(bcx, bcy, 78):
                    continue
                if (bcx - ra_x) ** 2 + (bcy - ra_y) ** 2 < 86 ** 2:
                    continue
                r = random.random()
                if r < 0.04:
                    continue

                def wp(aa, bb):
                    return (cxw + f1[0] * aa + f2[0] * bb, cyw + f1[1] * aa + f2[1] * bb)

                col = random.choice(BLDGS)
                if r < 0.25:  # 两块小楼
                    w2 = g * 0.5 - 8; h2 = g * random.uniform(0.5, 0.74)
                    for side in range(2):
                        aa0 = a_m + (g * 0.12 if side == 0 else g * 0.5 + 2)
                        bb0 = b_n + g * 0.14
                        pts = [wp(aa0, bb0), wp(aa0 + w2, bb0), wp(aa0 + w2, bb0 + h2), wp(aa0, bb0 + h2)]
                        bldg_svg.append(f'<path d="{poly_d(pts)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                        n_b += 1
                else:
                    # 主楼
                    ia = random.uniform(4.2, 9.0); ib = random.uniform(4.2, 9.0)
                    w = g * random.uniform(0.50, 0.84); h = g * random.uniform(0.46, 0.82)
                    ia = min(ia, g - w - 4.2); ib = min(ib, g - h - 4.2)
                    aa0, bb0 = a_m + ia, b_n + ib
                    aa1, bb1 = aa0 + w, bb0 + h
                    pts = [wp(aa0, bb0), wp(aa1, bb0), wp(aa1, bb1), wp(aa0, bb1)]
                    bldg_svg.append(f'<path d="{poly_d(pts)}" fill="{col}" stroke="{col}" stroke-width="3.2"/>')
                    n_b += 1
                    # 翼楼（L 形）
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

defs.append("<defs>")
defs.extend(clips)
defs.append("</defs>")

# 街巷（只当街区纹理：更细、更淡、更稀）
base.extend(bldg_svg)
base.append(f'<g id="local-streets" fill="none" stroke="{ROAD}" stroke-width="2.2" stroke-linecap="round" opacity="0.30">')
for cid, d in local_d:
    if d:
        base.append(f'<path clip-path="url(#{cid})" d="{d}"/>')
base.append('</g>')

# 次干道（奇数 k）与主干道（偶数 k）
sec_d, maj_d = [], []
for k in range(-9, 10):
    u = k * CELL
    d1 = smooth_open([tw(u, t) for t in range(-1200, 1201, 75)])
    d2 = smooth_open([tw(t, u) for t in range(-1300, 1301, 75)])
    (maj_d if k % 2 == 0 else sec_d).extend([d1, d2])

base.append(f'<g id="secondary" fill="none" stroke="#E5E0D1" stroke-width="6.4" stroke-linecap="round">')
base.append(f'<path d="{" ".join(sec_d)}"/>')
base.append('</g>')
base.append(f'<g id="major" fill="none" stroke="#F8F4E9" stroke-width="11" stroke-linecap="round">')
base.append(f'<path d="{" ".join(maj_d)}"/>')
base.append('</g>')

# 环线（超椭圆）
def ring_points(a, b, n_exp, rot, steps=22, jit=0.018):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        ct, st = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(ct) ** (2 / n_exp), ct)
        y = b * math.copysign(abs(st) ** (2 / n_exp), st)
        k = 1 + random.uniform(-jit, jit)
        x *= k; y *= k
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        pts.append((CX + xr, CY + yr))
    return pts

ring_specs = [(96, 88, 3.2, math.radians(3), 13),
              (236, 218, 3.4, math.radians(3), 14),
              (412, 376, 3.1, math.radians(3), 14),
              (602, 544, 3.0, math.radians(2), 13)]
ring_pts_all = []
ring_svg = [f'<g id="rings" fill="none" stroke="{ROAD}" stroke-linecap="round" stroke-linejoin="round">']
for a, b, ne, rr, sw in ring_specs:
    pts = ring_points(a, b, ne, rr)
    ring_pts_all.append(pts)
    ring_svg.append(f'<path d="{smooth_closed(pts)}" stroke-width="{sw}"/>')
ring_svg.append('</g>')
# 蛛网已去除：环线不绘制（保留生成以维持随机序列）

# 放射快速路
radials = []
for k in range(11):
    theta = k * 2 * math.pi / 11 + random.uniform(-0.12, 0.12)
    w1, w2 = random.uniform(0, 6.28), random.uniform(0, 6.28)
    pts = []
    for r in [110, 150, 260, 400, 560, 740, 940, 1180, 1420]:
        phi = theta + 0.055 * math.sin(r / 230 + w1) + 0.035 * math.sin(r / 130 + w2)
        pts.append((CX + r * math.cos(phi), CY + r * math.sin(phi)))
    radials.append(pts)

rad_svg = [f'<g id="radials" fill="none" stroke="{ROAD}" stroke-linecap="round">']
for pts in radials:
    rad_svg.append(f'<path d="{smooth_open(pts)}" stroke-width="11.5"/>')
rad_svg.append('</g>')
# 蛛网已去除：放射快速路不绘制

# 立交（环 × 放射）
def lerp_samples(pts, steps=10):
    out = []
    for i in range(len(pts) - 1):
        for s in range(steps):
            u = s / steps
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
    out.append(pts[-1])
    return out

inter = [f'<g id="interchanges">']
for pts in radials:
    samples = lerp_samples(pts, 8)
    for rp in ring_pts_all:
        best2 = None
        for (sx, sy) in samples:
            for (rx, ry) in rp:
                dd = (sx - rx) ** 2 + (sy - ry) ** 2
                if best2 is None or dd < best2[0]:
                    best2 = (dd, sx, sy, rx, ry)
        dd, sx, sy, rx, ry = best2
        if dd < 70 ** 2:
            mx, my = (sx + rx) / 2, (sy + ry) / 2
            if -20 < mx < W + 20 and -20 < my < H + 20:
                inter.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="13" fill="{ROAD}"/>')
                inter.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="4" fill="{LAND}"/>')
inter.append('</g>')
# 蛛网已去除：立交小圆环不绘制

# 环岛
base.append(f'<g id="roundabout"><circle cx="{f(ra_x)}" cy="{f(ra_y)}" r="60" fill="{ROAD}"/>'
            f'<circle cx="{f(ra_x)}" cy="{f(ra_y)}" r="32" fill="{LAND}"/>'
            f'<circle cx="{f(ra_x)}" cy="{f(ra_y)}" r="10" fill="{ROAD}"/>'
            f'<circle cx="{f(ra_x)}" cy="{f(ra_y)}" r="4" fill="{LAND}"/></g>')

# 参考图同款 POI 小记号（装饰，正式规则再定）
poi = ['<g id="poi">']
for (px, py) in [(690, 880), (835, 420), (1080, 470), (1265, 790), (520, 716)]:
    poi.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{ORANGE}"/>')
for (px, py) in [(748, 520), (1352, 752)]:
    poi.append(f'<g stroke="{RED}" stroke-width="4.6" stroke-linecap="round"><path d="M{px - 9} {py} H{px + 9} M{px} {py - 9} V{py + 9}"/></g>')
for (px, py) in [(236, 330), (1020, 980), (1480, 560)]:
    poi.append(f'<rect x="{px - 10}" y="{py - 10}" width="20" height="20" rx="2.5" fill="{BLUE}"/>'
               f'<text x="{px}" y="{py + 1}" text-anchor="middle" dominant-baseline="central" font-family="Arial,Helvetica,sans-serif" font-size="13.5" font-weight="700" fill="#FFFFFF">P</text>')
poi.append('</g>')
base.extend(poi)

# 指北针 & 比例尺
nx, ny = W - 92, 86
base.append(f'''<g id="cartouche" fill="none" stroke="{INK}" stroke-width="1.3" opacity="0.9">
  <circle cx="{nx}" cy="{ny}" r="26"/>
  <path d="M{nx} {ny - 36} L{nx} {ny + 30}" stroke-width="0.9"/>
  <path d="M{nx - 9} {ny + 6} L{nx} {ny - 36} L{nx + 9} {ny + 6} L{nx} {ny - 2} Z" fill="{INK}" stroke="none"/>
  <text x="{nx}" y="{ny + 50}" text-anchor="middle" font-size="15" fill="{INK}" stroke="none" font-family="Georgia,'Times New Roman',serif">N</text>
</g>''')
sx0, sy0 = 54, H - 60
base.append(f'''<g id="scale" opacity="0.9">
  <path d="M{sx0} {sy0} H{sx0 + 150} M{sx0} {sy0 - 5} V{sy0 + 5} M{sx0 + 50} {sy0 - 4} V{sy0 + 4} M{sx0 + 150} {sy0 - 5} V{sy0 + 5}" fill="none" stroke="{INK}" stroke-width="1.4"/>
  <text x="{sx0}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1">0</text>
  <text x="{sx0 + 50}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1" text-anchor="middle">250</text>
  <text x="{sx0 + 150}" y="{sy0 + 22}" font-size="13" fill="{INK}" font-family="Georgia,'Times New Roman',serif" letter-spacing="1" text-anchor="end">750 m</text>
</g>''')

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

TILES = [
    ("A-01", "起点", "#3E7A63", 0, 300, 778, -5, "start"),
    ("A-02", "医院", "#A64B3C", 2, 556, 244, 3, "hospital"),
    ("A-03", "广播站", "#3F5E7A", 1, 884, 596, -2, "broadcast"),
    ("A-04", "信号塔", "#9A7327", 2, 1150, 296, 4, "signal"),
    ("A-05", "撤离点", "#5E5177", 0, 1118, 848, -4, "evac"),
]
tiles_svg = ['<g id="tiles">']
for t in TILES:
    tiles_svg.append(tile(*t))
tiles_svg.append(dark_tile("A-06", 428, 520, 6))
tiles_svg.append('</g>')

# ---------------- 组装 ----------------
svg = f'''<svg id="map" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="静默区双层地图示例·融合版">
<title>静默区 · 双层地图示例（融合版）</title>
<desc>底层是城市街区路网（主干道、次干道、淡街巷）与建筑体块、公园、池塘、河流、环岛；上层压着区域板块。</desc>
<defs>
{chr(10).join(defs)}
<filter id="tileShadow" x="-25%" y="-25%" width="150%" height="150%">
  <feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#2A2620" flood-opacity="0.32"/>
</filter>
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
<title>静默区 · 双层地图示例（融合版）</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{ background: #E7E3D7; color: #23211C; font-family: {SANS}; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }}
  header {{ display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }}
  h1 {{ margin: 0 0 6px; font-family: {SERIF}; font-size: 22px; font-weight: 600; letter-spacing: 3px; }}
  .sub {{ margin: 0; font-size: 13px; line-height: 1.6; color: #5E5A4F; max-width: 700px; }}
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
      <h1>静默区 · 双层地图示例（融合版）</h1>
      <p class="sub">参照萨拉热窝的城市形态：街道不追求笔直，顺地形微微弯折（主干道 + 次干道 + 淡街巷纹理），配上彩色街区版的表现（绿地、水系、建筑体块、环岛）。</p>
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
    <span><b>底图</b>：主干道 + 次干道 + 淡街巷纹理 + {n_b} 栋建筑 + 公园与河流（程序生成）</span>
    <span><b>上层</b>：起点 / 医院 / 广播站 / 信号塔 / 撤离点 + 一块背面朝上的暗置板块</span>
    <span><b>小图标</b>：橙点、红十字、P 是照参考图放的 POI 记号，只作装饰，不代表规则</span>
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

out = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\静默区-底图示例-融合版.html"
with open(out, "w", encoding="utf-8") as fp:
    fp.write(page)
print("written", out, len(page), "chars; buildings:", n_b, "roundabout:", round(ra_x), round(ra_y), "pond cell:", pond_cell, "parks:", len(park_cells))
