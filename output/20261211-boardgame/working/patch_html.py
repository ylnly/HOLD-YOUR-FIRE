import io

p = r"C:\Users\user\WorkBuddy\2026-12-11-10-45-35\output\20261211-boardgame\stage2\formatted-静默区企划书.html"
s = io.open(p, encoding="utf-8").read()

reps = [
    ("  --spacing-block: 0.9em;",
     "  --spacing-block: 0.9em;\n  --spacing-xs: 0.3em;\n  --spacing-sm: 0.45em;\n  --spacing-md: 0.6em;\n  --spacing-lg: 0.8em;\n  --spacing-indent: 1.6em;\n  --spacing-cell-y: 0.45em;\n  --spacing-cell-x: 0.6em;"),
    ("ul, ol { margin-bottom: var(--spacing-paragraph); padding-left: 1.6em; }",
     "ul, ol { margin-bottom: var(--spacing-paragraph); padding-left: var(--spacing-indent); }"),
    ("li { margin-bottom: 0.35em; text-align: justify; }",
     "li { margin-bottom: var(--spacing-xs); text-align: justify; }"),
    (".cover-meta p { text-align: center; margin-bottom: 0.2em; }",
     ".cover-meta p { text-align: center; margin-bottom: var(--spacing-xs); }"),
    (".toc-list li { margin-bottom: 0.3em;", ".toc-list li { margin-bottom: var(--spacing-xs);"),
    ("letter-spacing: 0.1em; margin-bottom: 0.6em; }", "letter-spacing: 0.1em; margin-bottom: var(--spacing-md); }"),
    ("text-align: left; padding-bottom: 0.4em; }", "text-align: left; padding-bottom: var(--spacing-sm); }"),
    ("th, td { border: 1px solid var(--color-border); padding: 0.45em 0.6em;",
     "th, td { border: 1px solid var(--color-border); padding: var(--spacing-cell-y) var(--spacing-cell-x);"),
    (".note { border-left: 3px solid var(--color-primary); background: var(--color-highlight); padding: 0.6em 0.8em;",
     ".note { border-left: 3px solid var(--color-primary); background: var(--color-highlight); padding: var(--spacing-md) var(--spacing-lg);"),
    (".warn { border-left: 3px solid var(--color-danger); background: var(--color-highlight); padding: 0.6em 0.8em;",
     ".warn { border-left: 3px solid var(--color-danger); background: var(--color-highlight); padding: var(--spacing-md) var(--spacing-lg);"),
    (".summary-box {", ".executive-summary {"),
    ('<div class="summary-box">', '<div class="executive-summary">'),
]

intros = {
    "section-2": "本章回答三个问题：这个盘子有多大、竞争有多挤、我们要抢谁的客户。",
    "section-3": "产品定义只锁定一件事：这是一个什么档次、什么时长、卖给谁的游戏。",
    "section-4": "玩法部分只讲机制，不讲故事。所有机制都为同一个核心决策服务。",
    "section-5": "成本结构是本项目能否成立的地基，这一章的数字比其他章节更需要被逐条核对。",
    "section-9": "众筹不是上线就有人买，它是一次提前三周就开始的预售。",
    "section-10": "以下测算均为估算，用于判断量级与风险区间，不作为对外承诺。",
}

for a, b in reps:
    assert a in s, a[:40]
    s = s.replace(a, b)

for sid, txt in intros.items():
    pat = '<h2 id="%s">' % sid
    assert pat in s, sid
    i = s.index(pat)
    j = s.index("</h2>", i) + len("</h2>")
    s = s[:j] + "\n\n<p>" + txt + "</p>" + s[j:]

io.open(p, "w", encoding="utf-8").write(s)
print("patched ok")
