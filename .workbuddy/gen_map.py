# -*- coding: utf-8 -*-
"""生成《静默区》双层地图示例（底图 + 上层板块）为单文件 HTML/SVG。"""
import math, random, html

random.seed(20261217)

W, H = 1600, 1200
CX, CY = 770, 590
INK = "#1E1C18"
PAPER = "#F1EDE1"

def f(x):
    return f"{x:.1f}"

def smooth_closed(pts):
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n):
        p0 = pts[(i - 1) % n]; p1 = pts[i]; p2 = pts[(i + 1) % n]; p3 = pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + "Z"

def smooth_open(pts):
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]; p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d

def ring_points(a, b, n_exp, rot, steps=20, jit=0.02):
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

def poly_path(pts):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"

def lerp_samples(pts, steps=10):
    out = []
    for i in range(len(pts) - 1):
        for s in range(steps):
            u = s / steps
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
    out.append(pts[-1])
    return out

# ---------------------------------------------------------------- 底图
defs = []
base = []

# 底纸
base.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PAPER}"/>')

# 河流
river_ctrl = [(-120, 660), (120, 720), (330, 700), (530, 790), (760, 838),
              (960, 918), (1210, 936), (1480, 1030), (1740, 1060)]
river_d = smooth_open(river_ctrl)
base.append(f'<path d="{river_d}" fill="none" stroke="#DCE3E1" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>')
base.append(f'<path d="{river_d}" fill="none" stroke="#C3CEC9" stroke-width="46" stroke-linecap="round" stroke-linejoin="round" opacity="0.0"/>')
# 河岸细线
base.append(f'<path d="{river_d}" fill="none" stroke="#B6C2BE" stroke-width="50" stroke-linecap="round" stroke-linejoin="round" opacity="0.35"/>')
base.append(f'<path d="{river_d}" fill="none" stroke="#DCE3E1" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>')
# 河中沙洲线
base.append(f'<path d="{smooth_open([(380, 770),(470, 792),(560, 800)])}" fill="none" stroke="#B6C2BE" stroke-width="9" stroke-linecap="round" opacity="0.35"/>')

# 路网主方向
ROT = math.radians(-8)
cR, sR = math.cos(ROT), math.sin(ROT)
def to_world(u, v):
    return (CX + u * cR - v * sR, CY + u * sR + v * cR)

CELL = 148
local_paths = []   # (d, clip_id)
clips = []

# 公园 / 街区
parks = []
for i in range(-8, 8):
    for j in range(-7, 7):
        u0, u1 = i * CELL, (i + 1) * CELL
        v0, v1 = j * CELL, (j + 1) * CELL
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
        wx, wy = to_world(uc, vc)
        if wx < -100 or wx > W + 100 or wy < -100 or wy > H + 100:
            continue
        corners = [to_world(u0, v0), to_world(u1, v0), to_world(u1, v1), to_world(u0, v1)]
        is_park = random.random() < 0.06
        if is_park:
            parks.append(corners)
            continue
        cid = f"cl{i}_{j}"
        clips.append(f'<clipPath id="{cid}"><path d="{poly_path(corners)}"/></clipPath>')
        ang = random.choice([0.0, 0.42, 0.92, 1.28, -0.30, 0.70, 1.05, -0.55, 0.33, 1.45])
        g = random.uniform(11.2, 14.5)
        f1 = (math.cos(ang), math.sin(ang))
        f2 = (-math.sin(ang), math.cos(ang))
        seg = []
        k0 = int(math.ceil(-108 / g)); k1 = int(math.floor(108 / g))
        for k in range(k0, k1 + 1):
            off = k * g
            if random.random() < 0.06:
                continue
            cx0, cy0 = wx + f2[0] * off, wy + f2[1] * off
            ax, ay = cx0 - f1[0] * 120, cy0 - f1[1] * 120
            bx, by = cx0 + f1[0] * 120, cy0 + f1[1] * 120
            seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
        for k in range(k0, k1 + 1):
            off = k * g
            if random.random() < 0.06:
                continue
            cx0, cy0 = wx + f1[0] * off, wy + f1[1] * off
            ax, ay = cx0 - f2[0] * 120, cy0 - f2[1] * 120
            bx, by = cx0 + f2[0] * 120, cy0 + f2[1] * 120
            seg.append(f"M{f(ax)},{f(ay)} L{f(bx)},{f(by)}")
        local_paths.append((cid, " ".join(seg)))

# 公园（铺底色 + 小径）
park_svg = ['<g id="parks">']
for corners in parks:
    xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    park_svg.append(f'<path d="{poly_path(corners)}" fill="#E2E7D6" stroke="none"/>')
    mx = sum(xs) / 4; my = sum(ys) / 4
    for t in range(2):
        ang = random.uniform(0, math.pi)
        L = random.uniform(42, 58)
        off = random.uniform(-28, 28)
        ox = mx + off * math.cos(ang + 1.57); oy = my + off * math.sin(ang + 1.57)
        p1 = (ox - math.cos(ang) * L, oy - math.sin(ang) * L)
        pm = (ox + random.uniform(-14, 14), oy + random.uniform(-14, 14))
        p2 = (ox + math.cos(ang) * L, oy + math.sin(ang) * L)
        park_svg.append(f'<path d="{smooth_open([p1, pm, p2])}" fill="none" stroke="#9AA08B" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>')
    if random.random() < 0.6:
        park_svg.append(f'<ellipse cx="{f(mx + random.uniform(-30, 30))}" cy="{f(my + random.uniform(-30, 30))}" rx="{f(random.uniform(9, 16))}" ry="{f(random.uniform(7, 12))}" fill="#CFDCDA" stroke="#A9B8B3" stroke-width="0.7"/>')
park_svg.append('</g>')

# 定义裁切
defs.append("<defs>")
defs.extend(clips)
defs.append("</defs>")

# 局部街巷
base.extend(park_svg)
base.append('<g id="local-streets" fill="none" stroke="#1C1A15" stroke-width="0.52" opacity="0.86" stroke-linecap="round">')
for cid, d in local_paths:
    if d:
        base.append(f'<path clip-path="url(#{cid})" d="{d}"/>')
base.append('</g>')

# 次干道：CELL 的网格边界
sec = []
for k in range(-7, 8):
    u = k * CELL
    x1, y1 = to_world(u, -1140); x2, y2 = to_world(u, 1140)
    sec.append(f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}")
for k in range(-6, 7):
    v = k * CELL
    x1, y1 = to_world(-1250, v); x2, y2 = to_world(1250, v)
    sec.append(f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}")
base.append('<g id="secondary" fill="none" stroke="#211F1A" stroke-width="1.0" opacity="0.9">')
base.append(f'<path d="{" ".join(sec)}"/>')
base.append('</g>')

# 主干道：每 2 个 CELL
maj = []
for k in range(-3, 4):
    u = k * 2 * CELL
    x1, y1 = to_world(u, -1140); x2, y2 = to_world(u, 1140)
    maj.append(f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}")
    if k < 3:
        u2 = (k * 2 + 1) * CELL + CELL  # 占位，不用
for k in range(-2, 2):
    v = k * 2 * CELL
    x1, y1 = to_world(-1250, v); x2, y2 = to_world(1250, v)
    maj.append(f"M{f(x1)},{f(y1)} L{f(x2)},{f(y2)}")
base.append('<g id="major" fill="none" stroke="#191713" stroke-width="2.0" stroke-linecap="round" opacity="0.92">')
base.append(f'<path d="{" ".join(maj)}"/>')
base.append('</g>')

# 环路（超椭圆，略带抖动）
ring_specs = [(232, 216, 3.4, math.radians(3), 2.6),
              (408, 372, 3.1, math.radians(3), 3.0),
              (598, 540, 3.0, math.radians(2), 3.3)]
ring_pts_all = []
ring_svg = ['<g id="rings" fill="none" stroke="#16140F" stroke-linecap="round">']
for a, b, ne, rr, sw in ring_specs:
    pts = ring_points(a, b, ne, rr)
    ring_pts_all.append(pts)
    ring_svg.append(f'<path d="{smooth_closed(pts)}" stroke-width="{sw}"/>')
ring_svg.append('</g>')
base.extend(ring_svg)

# 放射快速路
n_rad = 11
radials = []
for k in range(n_rad):
    theta = k * 2 * math.pi / n_rad + random.uniform(-0.12, 0.12)
    w1, w2 = random.uniform(0, 6.28), random.uniform(0, 6.28)
    pts = []
    for r in [28, 110, 210, 340, 500, 680, 880, 1120, 1400]:
        phi = theta + 0.055 * math.sin(r / 230 + w1) + 0.035 * math.sin(r / 130 + w2)
        pts.append((CX + r * math.cos(phi), CY + r * math.sin(phi)))
    radials.append(pts)

rad_svg = ['<g id="radials" fill="none" stroke="#16140F" stroke-linecap="round">']
for pts in radials:
    rad_svg.append(f'<path d="{smooth_open(pts)}" stroke-width="2.9"/>')
rad_svg.append('</g>')
base.extend(rad_svg)

# 立交（环 × 放射 附近画小圆环）
inter_svg = ['<g id="interchanges">']
for pts in radials:
    samples = lerp_samples(pts, 8)
    for rp in ring_pts_all:
        best = None
        for (sx, sy) in samples:
            for (rx, ry) in rp:
                dd = (sx - rx) ** 2 + (sy - ry) ** 2
                if best is None or dd < best[0]:
                    best = (dd, sx, sy, rx, ry)
        dd, sx, sy, rx, ry = best
        if dd < 70 ** 2:
            mx, my = (sx + rx) / 2, (sy + ry) / 2
            if -20 < mx < W + 20 and -20 < my < H + 20:
                inter_svg.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="8.5" fill="{PAPER}" stroke="#16140F" stroke-width="2"/>')
                inter_svg.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="2.4" fill="#16140F"/>')
inter_svg.append('</g>')
base.extend(inter_svg)

# 指北针 & 比例尺
nx, ny = W - 92, 86
base.append(f'''<g id="cartouche" fill="none" stroke="#26241E" stroke-width="1.2" opacity="0.85">
  <circle cx="{nx}" cy="{ny}" r="26"/>
  <path d="M{nx} {ny - 36} L{nx} {ny + 30}" stroke-width="0.8"/>
  <path d="M{nx - 9} {ny + 6} L{nx} {ny - 36} L{nx + 9} {ny + 6} L{nx} {ny - 2} Z" fill="#26241E" stroke="none"/>
  <text x="{nx}" y="{ny + 50}" text-anchor="middle" font-size="15" fill="#26241E" stroke="none" font-family="Georgia, 'Times New Roman', serif">N</text>
</g>''')
sx0, sy0 = 54, H - 62
base.append(f'''<g id="scale" opacity="0.85">
  <path d="M{sx0} {sy0} H{sx0 + 150} M{sx0} {sy0 - 5} V{sy0 + 5} M{sx0 + 50} {sy0 - 4} V{sy0 + 4} M{sx0 + 150} {sy0 - 5} V{sy0 + 5}" fill="none" stroke="#26241E" stroke-width="1.3"/>
  <text x="{sx0}" y="{sy0 + 22}" font-size="13" fill="#26241E" font-family="Georgia, 'Times New Roman', serif" letter-spacing="1">0</text>
  <text x="{sx0 + 50}" y="{sy0 + 22}" font-size="13" fill="#26241E" font-family="Georgia, 'Times New Roman', serif" letter-spacing="1" text-anchor="middle">250</text>
  <text x="{sx0 + 150}" y="{sy0 + 22}" font-size="13" fill="#26241E" font-family="Georgia, 'Times New Roman', serif" letter-spacing="1" text-anchor="end">750 m</text>
</g>''')

# ---------------------------------------------------------------- 上层板块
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
    p.append(f'<rect x="0" y="0" width="176" height="176" rx="6" fill="#FAF6E9" stroke="#1E1C18" stroke-width="2.4" filter="url(#tileShadow)"/>')
    p.append('<rect x="7" y="7" width="162" height="162" rx="3" fill="none" stroke="#1E1C18" stroke-width="0.9" opacity="0.5"/>')
    p.append(f'<rect x="146" y="19" width="10" height="10" fill="{accent}" opacity="0.95"/>')
    p.append(f'<text x="19" y="29" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#1E1C18" opacity="0.55">{code}</text>')
    p.append(f'<g transform="translate(56,34)" fill="none" stroke="#1E1C18" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon_key]}</g>')
    p.append(f'<text x="88" y="132" text-anchor="middle" font-family="{SERIF}" font-size="26" font-weight="600" letter-spacing="3" fill="#1E1C18">{name}</text>')
    p.append('<path d="M66 143 H110" stroke="#1E1C18" stroke-width="1" opacity="0.5"/>')
    for i in range(3):
        cx0 = 88 + (i - 1) * 15
        fill = "#1E1C18" if i < pips else "none"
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

# ---------------------------------------------------------------- 组装 HTML
svg_open = f'''<svg id="map" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="静默区双层地图示例">
<title>静默区 · 双层地图示例</title>
<desc>底层为一张印有环线、放射快速路、街区支路与河流的城市路网底图；上层压着起点、医院、广播站、信号塔、撤离点等区域板块，以及一块背面朝上的暗置板块。</desc>
<defs>
{chr(10).join(defs)}
<filter id="tileShadow" x="-25%" y="-25%" width="150%" height="150%">
  <feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#2A2620" flood-opacity="0.3"/>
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
<title>静默区 · 双层地图示例</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{
    background: #E7E3D7;
    color: #23211C;
    font-family: {SANS};
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }}
  header {{
    display: flex; flex-wrap: wrap; gap: 14px 24px;
    align-items: flex-end; justify-content: space-between;
    margin-bottom: 16px;
  }}
  h1 {{
    margin: 0 0 6px; font-family: {SERIF};
    font-size: 22px; font-weight: 600; letter-spacing: 3px;
  }}
  .sub {{ margin: 0; font-size: 13px; line-height: 1.6; color: #5E5A4F; }}
  .seg {{
    display: inline-flex; background: #D8D3C4; border-radius: 8px; padding: 3px; gap: 2px;
  }}
  .seg button {{
    appearance: none; border: 0; background: transparent; cursor: pointer;
    font-family: inherit; font-size: 13px; color: #4A463C;
    padding: 7px 14px; border-radius: 6px; letter-spacing: 1px;
    transition: background .2s ease, color .2s ease;
  }}
  .seg button:hover {{ color: #1E1C18; }}
  .seg button.on {{ background: #F7F3E8; color: #1E1C18; box-shadow: 0 1px 2px rgba(30,26,20,.18); }}
  .board {{
    border-radius: 10px; overflow: hidden; background: {PAPER};
    box-shadow: 0 10px 30px rgba(40,34,24,.22), 0 1px 0 rgba(255,255,255,.6) inset;
    border: 1px solid #CFC9B8;
    line-height: 0;
  }}
  #map {{ display: block; width: 100%; height: auto; }}
  #basemap, #tiles {{ transition: opacity .35s ease; }}
  .board[data-view="base"] #tiles {{ opacity: 0; }}
  .board[data-view="top"] #basemap {{ opacity: 0; }}
  footer {{
    display: flex; flex-wrap: wrap; gap: 6px 28px;
    margin-top: 14px; font-size: 12.5px; line-height: 1.6; color: #5E5A4F;
  }}
  footer b {{ font-weight: 600; color: #35322A; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>静默区 · 双层地图示例</h1>
      <p class="sub">底层是一整张城市路网底图；上层是压在图上的区域板块。示例看的是这套实物结构的手感，不是最终版式。</p>
    </div>
    <div class="seg" role="group" aria-label="图层切换">
      <button data-view="stack" class="on">叠合</button>
      <button data-view="base">只看底图</button>
      <button data-view="top">只看上层板块</button>
    </div>
  </header>
  <div class="board" id="board" data-view="stack">
    {svg_open}
  </div>
  <footer>
    <span><b>底图</b>：环线 + 放射快速路 + 主干道 + 街区支路 + 河流（程序生成，用来看质感）</span>
    <span><b>板块</b>：起点 / 医院 / 广播站 / 信号塔 / 撤离点，另加一块背面朝上的暗置板块</span>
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

out = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\静默区-底图示例.html"
with open(out, "w", encoding="utf-8") as fp:
    fp.write(page)
print("written", out, len(page), "chars; cells:", len(local_paths), "parks:", len(parks))
