# -*- coding: utf-8 -*-
"""文本对比度量测 v2：给宽松 y 带，自动找出与背景色差异明显的像素当前景，
不依赖精确框选。WCAG 2.1 AA：小字 4.5:1 / 大字(>=18.66sp bold 或 24sp) 3:1。
"""
import math
from collections import Counter
from PIL import Image

BASE = r"C:\Users\Administrator\WorkBuddy\20260713134526\DyXhsDL\docs\design"
S = 1440 / 486  # 缩略图 → 原图


def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def ratio(a, b):
    hi, lo = max(lum(a), lum(b)), min(lum(a), lum(b))
    return (hi + 0.05) / (lo + 0.05)


def measure(path, y0s, y1s, x0=56, x1=1384, thr=45):
    img = Image.open(f"{BASE}\\{path}").convert("RGB")
    bb = (x0, int(y0s * S), x1, int(y1s * S))
    px = list(img.crop(bb).getdata())
    bg = Counter(px).most_common(1)[0][0]
    cand = [p for p in px if math.dist(p, bg) > thr]
    if len(cand) < 60:
        return None, bg, len(cand)
    # 前景 = 候选像素里与背景差异最大的那批（墨芯）
    cand.sort(key=lambda p: -math.dist(p, bg))
    core = cand[: max(30, len(cand) // 4)]
    fg = tuple(sum(c[i] for c in core) // len(core) for i in range(3))
    return round(ratio(fg, bg), 2), fg, bg


CASES = [
    ("audit-02-tasks.png", "亮·任务卡 元信息+时间（11.5sp 灰）", 286, 306),
    ("audit-02-tasks.png", "亮·分段未选 小红书 80（13sp）", 122, 145),
    ("audit-01-ready-xhs.png", "亮·登录态行（11.5sp accent）", 171, 192),
    ("audit-01-ready-xhs.png", "亮·确认下载（禁用态）", 896, 929),
    ("audit-01-ready-xhs.png", "亮·支持行（11.5sp，onSurface@48%）", 669, 690),
    ("audit-01-ready-xhs.png", "亮·作品预览 已下角标", 792, 812),
    ("audit-04-settings-top.png", "亮·主题色卡标签（11sp 灰）", 371, 393),
    ("audit-07-dark-home.png", "暗·支持行（11.5sp，onSurface@48%）", 683, 705),
    ("audit-07-dark-home.png", "暗·placeholder（13sp）", 186, 214),
    ("audit-07-dark-home.png", "暗·上次解析副标题（12sp）", 372, 394),
    ("audit-07-dark-home.png", "暗·怎么用 正文（12.5sp）", 575, 668),
    ("audit-09-dark-settings.png", "暗·主题色卡标签 石墨（11sp）", 371, 393),
    ("audit-09-dark-settings.png", "暗·副标题 已登录·作者主页批量下载可用", 205, 228),
    ("audit-10-failed.png", "亮·失败卡 元信息（11.5sp）", 346, 368),
    ("audit-10-failed.png", "亮·失败卡 重试按钮文字", 397, 430),
    ("audit-03-detail.png", "亮·详情 InfoLine 标签 总大小（12sp）", 490, 512),
    ("audit-03-detail.png", "亮·删除任务（中性按钮）", 748, 787),
]

for f, name, y0, y1 in CASES:
    r, fg, bg = measure(f, y0, y1)
    if r is None:
        print(f"  ??     未找到文字  {name}  (bg={bg}, 候选={fg})")
        continue
    tag = "OK  " if r >= 4.5 else ("大字" if r >= 3.0 else "LOW ")
    print(f"{tag} {r:5.2f}:1  {name}\n            fg={fg} bg={bg}")
