# -*- coding: utf-8 -*-
"""UI 审视量测：卡片边距 / 文本对比度（WCAG 2.1）。"""
import sys, math
from collections import Counter
from PIL import Image

BASE = r"C:\Users\Administrator\WorkBuddy\20260713134526\DyXhsDL\docs\design"
DP = 3.5  # 560dpi


def bg_of(img, x, y, r=3):
    px = img.load()
    return px[x, y]


def dist(c1, c2):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1[:3], c2[:3])))


def edges(img, y, thr=10):
    """返回该行上与最左侧像素明显不同的第一段区间（卡片左右边距）。"""
    px = img.load()
    w = img.width
    ref = px[2, y]
    left = None
    for x in range(0, w // 2):
        if dist(px[x, y], ref) > thr:
            left = x
            break
    right = None
    ref2 = px[w - 3, y]
    for x in range(w - 1, w // 2, -1):
        if dist(px[x, y], ref2) > thr:
            right = x
            break
    return left, right


def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(fg, bg):
    a, b = lum(fg), lum(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def text_contrast(img, box, dark_text=True):
    """box=(x0,y0,x1,y1)；前景取最暗/最亮 3% 像素均值，背景取众数色。"""
    crop = img.crop(box).convert("RGB")
    px = list(crop.getdata())
    cnt = Counter(px)
    bg = cnt.most_common(1)[0][0]
    order = sorted(px, key=lum)
    n = max(1, len(order) // 33)
    fg = (
        tuple(sum(c[i] for c in order[:n]) // n for i in range(3))
        if dark_text else tuple(sum(c[i] for c in order[-n:]) // n for i in range(3))
    )
    return round(contrast(fg, bg), 2), fg, bg


def report(name, rows):
    img = Image.open(f"{BASE}\\{name}").convert("RGB")
    print(f"\n=== {name}  {img.width}x{img.height} ===")
    for y in rows:
        l, r = edges(img, y)
        if l is None:
            print(f"  y={y}: 未检出边界")
        else:
            print(f"  y={y}: 左缘 {l}px = {l/DP:.1f}dp | 右缘 {r}px = 右距 {(img.width-r)/DP:.1f}dp")


if __name__ == "__main__":
    report("audit-02-tasks.png", [700, 900, 1400, 1900])
    report("audit-07-dark-home.png", [1300, 2000])
