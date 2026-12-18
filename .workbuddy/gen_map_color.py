# -*- coding: utf-8 -*-
"""《静默区》双层地图示例 · 彩色街区版（参考图二风格：街区造形 + 建筑 + 公园水域 + 白色路网）。"""
import math, random

random.seed(20261218)
W, H = 1600, 1200

# ---------------- palette（低饱和、旧城感） ----------------
LAND   = "#DCD8CD"
ROAD   = "#FAF7EE"
PARK   = "#BFCBA6"
TREE   = "#A7B58A"
WATER  = "#A2BFC3"
BANK   = "#6F9197"
BLDGS  = ["#8F8C82", "#87847A", "#99968C", "#807D73", "#8B887E"]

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

# ---------------- 变形网格 ----------------
S, T = 190, 172
OX, OY = -75, -55

def warp(x, y):
    dx = 30 * math.sin(y / 180 + 0.7) + 16 * math.sin(y / 88 + x / 230 + 2.1)
    dy = 26 * math.sin(x / 165 + 1.9) + 14 * math.sin(x / 85 + y / 270 + 0.6)
    return (x + dx, y + dy)

def gx(i): return OX + i * S
def gy(j): return OY + j * T

def P(i, j, u, v):
    """cell(i,j) 内参数点 (u,v) -> 世界坐标"""
    p00 = warp(gx(i), gy(j))
    p10 = warp(gx(i + 1), gy(j))
    p11 = warp(gx(i + 1), gy(j + 1))
    p01 = warp(gx(i), gy(j + 1))
    x = (1 - u) * (1 - v) * p00[0] + u * (1 - v) * p10[0] + u * v * p11[0] + (1 - u) * v * p01[0]
    y = (1 - u) * (1 - v) * p00[1] + u * (1 - v) * p10[1] + u * v * p11[1] + (1 - u) * v * p01[1]
    return (x, y)

NC, NR = 9, 7   # 9 x 7 个街区
park_cells = {(1, 1)}
for (i, j) in [(0, 3), (2, 5), (4, 1), (5, 4), (6, 6), (7, 2), (8, 4), (3, 6), (2, 2)]:
    if random.random() < 0.82:
        park_cells.add((i, j))

base = []

# 1. 底地
base.append(f'<rect width="{W}" height="{H}" fill="{LAND}"/>')

# 2. 公园
park_poly = {}
park_svg = ['<g id="parks">']
for (i, j) in park_cells:
    pts = [P(i, j, 0, 0), P(i, j, 1, 0), P(i, j, 1, 1), P(i, j, 0, 1)]
    park_poly[(i, j)] = pts
    park_svg.append(f'<path d="M{f(pts[0][0])},{f(pts[0][1])} L{f(pts[1][0])},{f(pts[1][1])} L{f(pts[2][0])},{f(pts[2][1])} L{f(pts[3][0])},{f(pts[3][1])}Z" fill="{PARK}"/>')

# 树点（跳开 (1,1) 池塘区域）
def in_pond(cell, u, v):
    if cell != (1, 1):
        return False
    cx0, cy0, rx, ry = 0.46, 0.50, 0.30, 0.34
    return ((u - cx0) / rx) ** 2 + ((v - cy0) / ry) ** 2 < 1.15

for cell in park_cells:
    i, j = cell
    n_tree = 8 if cell == (1, 1) else 11
    for _ in range(n_tree):
        u, v = random.uniform(0.08, 0.92), random.uniform(0.08, 0.92)
        if in_pond(cell, u, v):
            continue
        x, y = P(i, j, u, v)
        r = random.uniform(3.6, 6.4)
        park_svg.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{TREE}"/>')

# 池塘（放在 (1,1) 公园里）
blob = []
for k in range(14):
    t = 2 * math.pi * k / 14
    r = 1 + 0.16 * math.sin(3 * t + 0.6) + 0.07 * math.sin(5 * t + 1.9)
    u = 0.46 + math.cos(t) * 0.30 * r
    v = 0.50 + math.sin(t) * 0.34 * r
    blob.append(P(1, 1, u, v))
park_svg.append(f'<path d="{smooth_closed(blob)}" fill="{WATER}" stroke="{BANK}" stroke-width="4" stroke-linejoin="round"/>')
park_svg.append('</g>')
base.extend(park_svg)

# 3. 溪流（蜿蜒，自上而下；之后画的白路会成为桥）
river_pts = []
for k in range(-2, 26):
    y = -60 + k * 54
    x = 812 + 56 * math.sin(y / 128 + 0.8) + 26 * math.sin(y / 52 + 2.0)
    river_pts.append((x, y))
river_d = smooth_open(river_pts)
base.append(f'<path d="{river_d}" fill="none" stroke="{BANK}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>')
base.append(f'<path d="{river_d}" fill="none" stroke="{WATER}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>')

# 4. 白色路网
roads = []
for i in range(0, NC + 1):
    pts = [warp(gx(i), gy(-0.4) + s) for s in range(0, int((NR + 1.1) * T), 36)]
    roads.append(smooth_open(pts))
for j in range(0, NR + 1):
    pts = [warp(gx(-0.4) + s, gy(j)) for s in range(0, int((NC + 1.1) * S), 38)]
    roads.append(smooth_open(pts))
base.append(f'<g id="roads" fill="none" stroke="{ROAD}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round">')
for d in roads:
    base.append(f'<path d="{d}"/>')
base.append('</g>')

# 5. 环岛（挑一个不和板块冲突的路口）
TILE_RECTS = [(300, 778, 176, 176), (556, 244, 176, 176), (884, 596, 176, 176),
              (1150, 296, 176, 176), (1118, 848, 176, 176), (428, 520, 176, 176)]

def hits_tile(x, y, pad=70):
    for (tx, ty, tw, th) in TILE_RECTS:
        if tx - pad < x < tx + tw + pad and ty - pad < y < ty + th + pad:
            return True
    return False

best = None
for i in range(1, NC):
    for j in range(1, NR):
        x, y = warp(gx(i), gy(j))
        if hits_tile(x, y):
            continue
        dd = (x - 1210) ** 2 + (y - 640) ** 2
        if best is None or dd < best[0]:
            best = (dd, x, y)
if best:
    _, rx0, ry0 = best
    base.append(f'<circle cx="{f(rx0)}" cy="{f(ry0)}" r="46" fill="{ROAD}"/>')
    base.append(f'<circle cx="{f(rx0)}" cy="{f(ry0)}" r="23" fill="{LAND}"/>')
    base.append(f'<circle cx="{f(rx0)}" cy="{f(ry0)}" r="8" fill="{ROAD}"/>')

# 6. 建筑
bld_svg = ['<g id="buildings" stroke-linejoin="round" stroke-linecap="round">']
n_bld = 0

def rect_pts(cell, u0, v0, u1, v1):
    return [P(cell[0], cell[1], u0, v0), P(cell[0], cell[1], u1, v0),
            P(cell[0], cell[1], u1, v1), P(cell[0], cell[1], u0, v1)]

def poly_d(pts):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + "Z"

for (i, j) in [(a, b) for a in range(NC) for b in range(NR)]:
    if (i, j) in park_cells:
        continue
    placed = []
    target = random.randint(2, 5)
    tries = 0
    while len(placed) < target and tries < 40:
        tries += 1
        w = random.uniform(32, 70) / S
        h = random.uniform(24, 54) / T
        u0 = random.uniform(0.14, 0.86 - w)
        v0 = random.uniform(0.14, 0.86 - h)
        u1, v1 = u0 + w, v0 + h
        if any(not (u1 + 0.018 < a0 or u0 - 0.018 > a1 or v1 + 0.018 < b0 or v0 - 0.018 > b1) for (a0, b0, a1, b1) in placed):
            continue
        is_L = random.random() < 0.3
        wing = None
        if is_L:
            ww = random.uniform(16, 30) / S
            hh = random.uniform(16, 30) / T
            side = random.choice(["r", "b"])
            if side == "r":
                wu0 = u1 - 0.015; wv0 = v0 + random.uniform(0, max(0.001, h - hh)); wu1 = wu0 + ww; wv1 = wv0 + hh
            else:
                wu0 = u0 + random.uniform(0, max(0.001, w - ww)); wv0 = v1 - 0.015; wu1 = wu0 + ww; wv1 = wv0 + hh
            if wu1 > 0.87 or wv1 > 0.87:
                is_L = False
            else:
                wing = (wu0, wv0, wu1, wv1)
                placed.append(wing)
        placed.append((u0, v0, u1, v1))
        col = random.choice(BLDGS)
        d = poly_d(rect_pts((i, j), u0, v0, u1, v1))
        bld_svg.append(f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width="4.5"/>')
        if wing:
            d2 = poly_d(rect_pts((i, j), *wing))
            bld_svg.append(f'<path d="{d2}" fill="{col}" stroke="{col}" stroke-width="4.5"/>')
        n_bld += 1
bld_svg.append('</g>')
base.extend(bld_svg)

# ---------------- 上层板块（沿用同一套板块样式） ----------------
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

# ---------------- 组装 ----------------
svg = f'''<svg id="map" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="静默区双层地图示例·彩色街区版">
<title>静默区 · 双层地图示例（彩色街区版）</title>
<desc>底层为彩色街区风城市地图：浅灰街区与建筑、白色路网、绿色公园、蓝色水系，带环岛；上层压着起点、医院、广播站、信号塔、撤离点等区域板块和一块背面朝上的板块。</desc>
<defs>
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
<title>静默区 · 双层地图示例（彩色街区版）</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{ background: #E7E3D7; color: #23211C; font-family: {SANS}; -webkit-font-smoothing: antialiased; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }}
  header {{ display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: flex-end; justify-content: space-between; margin-bottom: 16px; }}
  h1 {{ margin: 0 0 6px; font-family: {SERIF}; font-size: 22px; font-weight: 600; letter-spacing: 3px; }}
  .sub {{ margin: 0; font-size: 13px; line-height: 1.6; color: #5E5A4F; max-width: 680px; }}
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
      <h1>静默区 · 双层地图示例（彩色街区版）</h1>
      <p class="sub">参考第二张图的路子：浅灰街区里画建筑、白色路网、绿地与蓝水、一个环岛；上面再压区域板块。色调压旧了一些，往“末日旧城”靠。</p>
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
    <span><b>底图</b>：弯曲街区网格 + 建筑体块 + 公园/池塘 + 溪流 + 环岛（程序生成，看质感）</span>
    <span><b>板块</b>：起点 / 医院 / 广播站 / 信号塔 / 撤离点 + 一块背面朝上的暗置板块</span>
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

out = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\静默区-底图示例-彩色版.html"
with open(out, "w", encoding="utf-8") as fp:
    fp.write(page)
print("written", out, len(page), "chars; buildings:", n_bld, "roundabout:", best and (round(best[1]), round(best[2])))
