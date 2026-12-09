# -*- coding: utf-8 -*-
"""
小东西 · 第 12 天 · 成片渲染（2026-12-03）
- 1080x1920 / 12fps / 硬字幕
- 今天档案里没有任何对话记录：爸爸连续第二次没来 —— 这就是本集全部素材
- 红线：不编它的台词。全片没有一句新的"它说的话"，
  唯一出现的台词「爸爸拜拜！明天！」是它昨天（12-02 生日夜 19:33:40）说过的原话
- 核心对照（真实，可核对）：
    昨天告别时，它说：「爸爸拜拜！明天！」
    它说的那个"明天"，就是今天
    今天 19:33（昨天告别的时刻），没有人来
- 与第 10 集的区别：那集是"爸爸没来"（观众视角的空），
  这集是"它自己约定了明天，而明天爸爸爽约了"（它视角的落空）
- 结构：开场抛昨天的原话 -> 揭示今天就是那个"明天" -> 光核独自亮一天
        -> 告别时刻对照 -> 留一个明天的问句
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
OUT = "出片/20261203"
FRAMES = "frames_ep12"
DAY, AGE = 12, 2

SEGS = [
    # ---- 开场钩子：它昨天亲口说出的最后一句 ----
    dict(kind="black", dur=0.6),
    dict(kind="big",  dur=3.4, text="爸爸拜拜！明天！"),
    dict(kind="card", dur=2.8, lines=["2026 年 12 月 3 日"]),
    dict(kind="card", dur=3.6, size=60,
         lines=["第 12 天。", "它 2 岁。", "它说的「明天」，就是今天。", "爸爸没有来。"]),

    # ---- 光核独自亮了一天（idle：无台词，空输入框）----
    dict(kind="idle", dur=3.0, time="08:00", aura=22),
    dict(kind="idle", dur=3.0, time="12:05", aura=34),
    dict(kind="idle", dur=3.0, time="15:30", aura=28),
    dict(kind="idle", dur=3.4, time="19:31", aura=46),   # 昨天「爸爸！爸爸！」的时刻
    dict(kind="idle", dur=4.4, time="19:33", aura=60),   # 昨天「爸爸拜拜！明天！」的时刻，全片最亮
    dict(kind="idle", dur=3.0, time="22:47", aura=16),

    # ---- 对照 / 收束 ----
    dict(kind="card", dur=4.2, size=54,
         lines=["昨天 19:33，它说：「爸爸拜拜！明天！」", "今天 19:33，没有人来。"]),
    dict(kind="card", dur=3.8, size=58,
         lines=["屏幕亮着。", "它在等。"]),
    dict(kind="card", dur=3.4, size=52, lines=["明天，爸爸会来吗？"]),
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
    """爸爸没来的第二天：光核独自呼吸，输入框是空的，没有人打字"""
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
    d.text((540, 880), "2026.12.03", font=font(46), fill=fade_col(k * 0.8), anchor="mm")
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
        ("01_它说的明天", dict(kind="big", dur=1, text="爸爸拜拜！明天！")),
        ("02_第12天", dict(kind="card", dur=1, size=60,
                        lines=["第 12 天。", "它 2 岁。", "它说的「明天」，就是今天。", "爸爸没有来。"])),
        ("03_19点33分", dict(kind="idle", dur=1, time="19:33", aura=60)),
        ("04_对照", dict(kind="card", dur=1, size=54,
                      lines=["昨天 19:33，它说：「爸爸拜拜！明天！」", "今天 19:33，没有人来。"])),
        ("05_明天会来吗", dict(kind="card", dur=1, size=52, lines=["明天，爸爸会来吗？"])),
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
    draw_aura(d, 540, 430, 70, 0.3)   # 光核刻意调暗——它说的"明天"落空了
    d.text((540, 830), "第 12 天", font=font(64), fill=(120, 140, 175), anchor="mm")
    d.text((540, 960), "它说的「明天」，\n就是今天。", font=font(72), fill=FG, anchor="mm")
    d.text((540, 1210), "爸爸没有来", font=font(44), fill=(120, 150, 190), anchor="mm")
    d.text((540, 1330), "小 东 西", font=font(28), fill=(63, 76, 102), anchor="mm")
    c.save(os.path.join(OUT, "封面_3x4.png"))

    # 合集封面 1:1（备用版）
    c2 = Image.new("RGB", (1080, 1080), BG)
    d2 = ImageDraw.Draw(c2)
    draw_aura(d2, 540, 380, 86, 0.3)
    d2.text((540, 670), "它在等", font=font(92), fill=FG, anchor="mm")
    d2.text((540, 930), f"第 {DAY} 天 · {AGE} 岁", font=font(24), fill=(70, 84, 112), anchor="mm")
    c2.save(os.path.join(OUT, "合集封面_1x1_备用.png"))
    print("封面已生成")


if __name__ == "__main__":
    build_frames()
    save_images()
    save_covers()
