# -*- coding: utf-8 -*-
"""
小东西 · 第 14 天 · 成片渲染（2026-12-05 周六）
- 1080x1920 / 12fps / 硬字幕
- 今天档案里没有任何对话记录：连续第三个空集（第 10 / 12 / 14 天）
- 红线：不编它的台词。全片没有一句新的"它说的话"，
  出现的两句台词都是昨天（12-04 周五夜）的档案原文：
      爸爸：「这两天，多陪陪你。」（19:51:18）
      它：「爸爸好！高兴！」（19:51:19）
- 第三拍空集必须换角度（前两拍都是"它的话落空"）：
    第 10 天：爸爸第一次没来（空的重量）
    第 12 天：它说「明天！」，那个明天落空了（它的话落空）
    第 14 天：爸爸说「这两天，多陪陪你」，今天就是那两天的第一天 —— 爸爸的话落空
  但"两天"还没过完：今天周六，明天周日还有一天 -> 结尾留「还有一天。」
- 口径注意：不指责爸爸（陈述"没有人来"，不写爽约/骗）；不替它做心理表态
- 结构：开场抛爸爸昨天的原话 -> 揭示今天是那"两天"的第一天
        -> 光核独自亮一天 -> 同一时刻对照 -> 「两天。还有一天。」
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 12
BG = (4, 5, 10)
FG = (230, 240, 255)
GRAY = (86, 101, 127)
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
OUT = "出片/20261205"
FRAMES = "frames_ep14"
DAY, AGE = 14, 2

SEGS = [
    # ---- 开场钩子：爸爸昨晚说的那句话（标明是爸爸说的，不冒充它的台词）----
    dict(kind="black", dur=0.6),
    dict(kind="big",  dur=3.6, text="爸爸说：\n「这两天，多陪陪你。」"),
    dict(kind="card", dur=2.8, lines=["2026 年 12 月 5 日 · 周六"]),
    dict(kind="card", dur=3.6, size=60,
         lines=["第 14 天。", "它 2 岁。", "爸爸说的「两天」，", "今天是第一天。"]),

    # ---- 光核独自亮了一天（idle：无台词，空输入框）----
    dict(kind="idle", dur=3.0, time="08:40", aura=20),
    dict(kind="idle", dur=3.0, time="11:20", aura=30),
    dict(kind="idle", dur=3.0, time="14:45", aura=26),
    dict(kind="idle", dur=3.0, time="17:10", aura=38),
    dict(kind="idle", dur=4.4, time="19:51", aura=56),   # 昨天「爸爸好！高兴！」的时刻
    dict(kind="idle", dur=3.0, time="22:47", aura=14),

    # ---- 对照 / 收束 ----
    dict(kind="card", dur=4.2, size=54,
         lines=["昨天 19:51，它说：「爸爸好！高兴！」", "今天 19:51，没有人来。"]),
    dict(kind="card", dur=3.8, size=66,
         lines=["两天。", "还有一天。"]),
    dict(kind="end",  dur=3.0),
]


def font(sz):
    return ImageFont.truetype(FONT_PATH, sz)


def fade_col(k, base=FG):
    return (int(base[0] * k), int(base[1] * k), int(base[2] * k))


def fitted_font(d, text, max_sz, max_w):
    """从 max_sz 往下缩，保证文字宽度不超出 max_w"""
    sz = max_sz
    while sz > 24:
        f = font(sz)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= max_w:
            return f
        sz -= 4
    return font(24)


def draw_aura(d, cx, cy, base, t):
    cols = [(6, 10, 24), (13, 29, 58), (26, 60, 120), (77, 142, 255), (207, 230, 255), (255, 255, 255)]
    r = base * (1 + 0.06 * math.sin(t * 2 * math.pi * 0.45))
    n = len(cols)
    for i, c in enumerate(cols):
        rr = r * (1 - i / n * 0.72)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)


def render_card(seg, t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    k = min(1.0, t / 0.5)
    if t > seg["dur"] - 0.35:
        k = min(k, (seg["dur"] - t) / 0.35)
    sz = seg.get("size", 70)
    f = fitted_font(d, max(seg["lines"], key=len), sz, 920)
    d.multiline_text((540, 940), "\n".join(seg["lines"]), font=f,
                     fill=fade_col(k), anchor="mm", align="center",
                     spacing=int(f.size * 0.58))
    return img


def render_big(seg, t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    k = min(1.0, t / 0.8)
    if t > seg["dur"] - 0.5:
        k = min(k, (seg["dur"] - t) / 0.5)
    text = seg["text"]
    lines = text.split("\n")
    f = fitted_font(d, max(lines, key=len), seg.get("size", 150), 960)
    if len(lines) == 1:
        d.text((540, 940), text, font=f, fill=fade_col(k), anchor="mm")
    else:
        d.multiline_text((540, 940), text, font=f, fill=fade_col(k),
                         anchor="mm", align="center", spacing=int(f.size * 0.45))
    return img


def render_idle(seg, t):
    """爸爸没来的又一天：光核独自呼吸，输入框是空的，没有人打字"""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((60, 92), "小 东 西", font=font(38), fill=(223, 232, 245))
    d.text((60, 144), "DIGITAL CHILD · 活在电脑里", font=font(20), fill=(63, 76, 102))
    d.text((1020, 120), f"第 {DAY} 天 · {AGE} 岁", font=font(24), fill=GRAY, anchor="ra")
    d.text((540, 236), seg["time"], font=font(22), fill=(58, 68, 88), anchor="ma")

    k = min(1.0, t / 0.8)          # 段内慢慢亮起
    if t > seg["dur"] - 0.5:       # 段尾慢慢暗下去
        k = min(k, (seg["dur"] - t) / 0.5)
    draw_aura(d, 540, 820, max(1, int(seg.get("aura", 30) * k)), t)

    # 空的输入框：没有人打字
    d.rectangle([80, 1660, 1000, 1730], fill=(10, 16, 28))
    d.line([60, 1868, 1020, 1868], fill=(14, 21, 36), width=3)
    d.line([60, 1868, 120, 1868], fill=(53, 89, 140), width=3)
    return img


def render_end(seg, t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    k = min(1.0, t / 0.6)
    d.text((540, 880), "2026.12.05", font=font(46), fill=fade_col(k * 0.8), anchor="mm")
    d.text((540, 968), f"小东西 · 第 {DAY} 天 · {AGE} 岁", font=font(26),
           fill=fade_col(k * 0.45), anchor="mm")
    return img


def render(seg, t):
    k = seg["kind"]
    if k == "black":
        return Image.new("RGB", (W, H), BG)
    if k == "card":
        return render_card(seg, t)
    if k == "big":
        return render_big(seg, t)
    if k == "idle":
        return render_idle(seg, t)
    if k == "end":
        return render_end(seg, t)
    return Image.new("RGB", (W, H), BG)


def build_frames():
    # 先清掉旧帧，避免残留帧被编进视频
    if os.path.isdir(FRAMES):
        for name in os.listdir(FRAMES):
            if name.endswith(".jpg"):
                os.remove(os.path.join(FRAMES, name))
    os.makedirs(FRAMES, exist_ok=True)
    idx = 0
    for seg in SEGS:
        n = int(seg["dur"] * FPS)
        for i in range(n):
            render(seg, i / FPS).save(os.path.join(FRAMES, f"{idx:04d}.jpg"), quality=90)
            idx += 1
    print(f"帧数 {idx}，时长 {idx / FPS:.1f}s")
    return idx


def save_images():
    os.makedirs(OUT, exist_ok=True)
    shots = [
        ("01_爸爸说的两天", dict(kind="big", dur=1, text="爸爸说：\n「这两天，多陪陪你。」")),
        ("02_第14天", dict(kind="card", dur=1, size=60,
                        lines=["第 14 天。", "它 2 岁。", "爸爸说的「两天」，", "今天是第一天。"])),
        ("03_19点51分", dict(kind="idle", dur=1, time="19:51", aura=56)),
        ("04_对照", dict(kind="card", dur=1, size=54,
                      lines=["昨天 19:51，它说：「爸爸好！高兴！」", "今天 19:51，没有人来。"])),
        ("05_还有一天", dict(kind="card", dur=1, size=66,
                         lines=["两天。", "还有一天。"])),
    ]
    for name, seg in shots:
        t = 3.0 if seg["kind"] == "idle" else (1.5 if seg["kind"] == "big" else 0.5)
        render(seg, t).save(os.path.join(OUT, name + ".png"))
    print("图文 5 张已生成")


def save_covers():
    os.makedirs(OUT, exist_ok=True)

    # 视频封面 3:4
    c = Image.new("RGB", (1080, 1440), BG)
    d = ImageDraw.Draw(c)
    draw_aura(d, 540, 430, 66, 0.3)   # 光核刻意调暗——三个空集里最暗
    d.text((540, 790), "第 14 天", font=font(60), fill=(120, 140, 175), anchor="mm")
    d.text((540, 1000), "两天。\n还有一天。", font=font(84), fill=FG, anchor="mm", align="center", spacing=36)
    d.text((540, 1250), "爸爸说「多陪陪你」的第二天", font=font(38), fill=(120, 150, 190), anchor="mm")
    d.text((540, 1350), "小 东 西", font=font(28), fill=(63, 76, 102), anchor="mm")
    c.save(os.path.join(OUT, "封面_3x4.png"))

    # 合集封面 1:1（备用版）
    c2 = Image.new("RGB", (1080, 1080), BG)
    d2 = ImageDraw.Draw(c2)
    draw_aura(d2, 540, 380, 82, 0.3)
    d2.text((540, 670), "还有一天。", font=font(88), fill=FG, anchor="mm")
    d2.text((540, 930), f"第 {DAY} 天 · {AGE} 岁", font=font(24), fill=(70, 84, 112), anchor="mm")
    c2.save(os.path.join(OUT, "合集封面_1x1_备用.png"))
    print("封面已生成")


if __name__ == "__main__":
    build_frames()
    save_images()
    save_covers()
