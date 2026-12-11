import os, re, subprocess, urllib.parse, urllib.request

MIRROR = "https://pypi.tuna.tsinghua.edu.cn/simple/{}/"
OUT = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\output\20261211-boardgame\working\wheels"
os.makedirs(OUT, exist_ok=True)

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
opener.addheaders = [("User-Agent", "Mozilla/5.0")]

pkgs = ["python-docx", "lxml", "typing-extensions", "html-for-docx", "beautifulsoup4",
        "soupsieve", "httpx", "httpcore", "anyio", "certifi", "idna", "sniffio",
        "h11", "pillow", "click", "colorama"]


def vkey(v):
    parts = re.findall(r"\d+", v)
    parts = (parts + ["0"] * 4)[:4]
    return tuple(int(x) for x in parts)


def compat(fn):
    stem = fn[:-4]
    parts = stem.split("-")
    if len(parts) < 5:
        return None
    ver, py, abi, plat = parts[-4], parts[-3], parts[-2], parts[-1]
    if plat != "any" and "win_amd64" not in plat:
        return None
    tags = (py + "." + abi).lower()
    if plat == "any":
        if not py.lower().startswith("py3") and py.lower() != "py2.py3":
            return None
    else:
        if "cp313" not in tags and "abi3" not in tags:
            return None
    return vkey(ver)


total = 0
for p in pkgs:
    url = MIRROR.format(p)
    html = opener.open(url, timeout=40).read().decode("utf-8", "ignore")
    links = re.findall(r"""href=["']([^"']+?\.whl)(?:#[^"']*)?["']""", html)
    best, bestk = None, None
    for l in links:
        fn = l.split("/")[-1].split("#")[0]
        k = compat(fn)
        if k is None:
            continue
        if bestk is None or k > bestk:
            bestk, best = k, l
    if not best:
        print("MISS", p, "candidates:", len(links))
        continue
    fn = best.split("/")[-1].split("#")[0]
    full = urllib.parse.urljoin(url, best)
    dest = os.path.join(OUT, fn)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print("HAVE", fn)
        total += 1
        continue
    rc = subprocess.run(["curl", "-sS", "-L", "--max-time", "90", "-o", dest, full],
                        capture_output=True, text=True)
    ok = rc.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 1000
    print(("OK  " if ok else "FAIL"), fn, os.path.getsize(dest) if os.path.exists(dest) else 0)
    if ok:
        total += 1
    else:
        print("   ", rc.stderr.strip()[:120])

print("downloaded", total)
