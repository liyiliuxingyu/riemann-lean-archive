"""Render the Chinese, open-captioned video with: python render.py

Requires Python 3.10+, Pillow, matplotlib, ffmpeg (libx264), fontconfig, and
Noto Sans CJK SC (including Bold). Output goes beside this script. Pass a file
path to write elsewhere. Only temporary PNG frames are needed to rebuild it.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import subprocess
import tempfile

from matplotlib import mathtext
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
PAPER, INK, MUTED = "#f8f7f3", "#182b3c", "#3f5662"
TEAL, AMBER, LIGHT, WHITE = "#096e74", "#b66c24", "#d9eae4", "#ffffff"

# Each scene has two successive states. In addition to the diagram, each state
# specifies the reading time and exact burned-in subtitles (two lines maximum).
SCENES = [
    ("素数的分布", "从几个素数说起", [
        (6, ["2、3、5、7 都是素数。把它们标在数轴上，", "会发现相邻素数之间的距离时大时小。"]),
        (6, ["黎曼用一个复变量函数来研究素数分布。", "这个函数写作 ζ(s)，读作“泽塔函数”。"]),
    ]),
    ("复平面", "黎曼猜想说的是哪条线？", [
        (7, ["把复数 s 画成一个点，横轴表示实部，纵轴表示虚部。", "若 ζ(s) 等于零，就称 s 是它的一个零点。"]),
        (8, ["黎曼猜想断言，实部在 0 和 1 之间的每一个零点，", "都落在实部等于 1/2 的直线上。"]),
    ]),
    ("四次幂取样", "怎样从素数和得到一串数？", [
        (8, ["对给定的容许素数 d，把特定的加权素数幂和扣除", "主项与常数，就得到图中所记的余量。"]),
        (7, ["让 y 依次取 1、16、81、256 等四次幂。", "第 j 个余量乘上 4j³，再把这些结果累加。"]),
    ]),
    ("定理 1.1", "怎样的上界足以推出黎曼猜想？", [
        (8, ["固定任意 ε > 0 和任意容许素数 d。若能找到一个常数 C，", "使图上的不等式对每个 T ≥ 2 都成立，就满足了判据。"]),
        (7, ["注意不等号的方向。左边允许出现负值，各项可以抵消。", "判据要求控制的是总和的上界。"]),
    ]),
    ("反证法", "为什么这个上界能排除零点？", [
        (8, ["假设临界线右侧的临界带中有一个零点。选取合适的扭曲后，", "这个假设会让一个梅林变换出现极点。"]),
        (8, ["四次幂取样会保留这个极点。结合兰道定理与非负性，", "上述单侧上界会导致矛盾，从而排除这个零点。"]),
    ]),
    ("算术条件", "真正需要补上的一步", [
        (8, ["有限处可以按素数 p 来理解。例如 12 = 2² × 3，", "从 2 和从 3 来看，它所含的素因子次数不同。"]),
        (9, ["估计（A）要求控制汇集各素数、各尺度贡献的带符号总和。", "Holtz 的推论证明它足以推出黎曼猜想，文中未证明该估计。"]),
    ]),
    ("形式验证", "Lean 检查的是什么？", [
        (8, ["Lean 内核检查形式化命题的证明项。要判断证明了什么，", "还须查看实际声明、前提以及依赖的公理。"]),
        (8, ["以（A）为前提证明一个蕴含式，仍须给出（A）的证明，", "才能沿这条路线得到无条件的黎曼猜想。"]),
    ]),
]


@lru_cache
def font(size: int, bold: bool = False):
    pattern = "Noto Sans CJK SC" + (":style=Bold" if bold else ":style=Regular")
    match = subprocess.check_output(["fc-match", "-f", "%{file}\n%{index}\n%{family}", pattern], text=True)
    path, index, family = match.split("\n", 2)
    if "Noto Sans CJK SC" not in family:
        raise RuntimeError("Install Noto Sans CJK SC including its bold face.")
    return ImageFont.truetype(path, size, index=int(index))


def text(draw, x, y, value, size=32, color=INK, bold=False, anchor="lt"):
    face = font(size, bold)
    box = draw.textbbox((x, y), value, font=face, anchor=anchor)
    if box[0] < 0 or box[1] < 0 or box[2] > WIDTH or box[3] > HEIGHT:
        raise ValueError(f"Text clipped: {value} {box}")
    draw.text((x, y), value, font=face, fill=color, anchor=anchor)


@lru_cache
def math_mask(expr: str):
    stream = BytesIO()
    mathtext.math_to_image(f"${expr}$", stream, format="png", dpi=260, color="black")
    stream.seek(0)
    original = Image.open(stream).convert("RGBA")
    white = Image.new("RGBA", original.size, "white")
    white.alpha_composite(original)
    ink = ImageChops.invert(white.convert("L"))
    return ink.crop(ink.getbbox())


def formula(im, cx, cy, expr, max_w, max_h, color=INK):
    mask = math_mask(expr)
    ratio = min(max_w / mask.width, max_h / mask.height)
    mask = mask.resize((round(mask.width * ratio), round(mask.height * ratio)), Image.Resampling.LANCZOS)
    im.paste(color, (round(cx - mask.width / 2), round(cy - mask.height / 2)), mask)


def card(draw, coords, fill=WHITE):
    draw.rounded_rectangle(coords, radius=14, fill=fill, outline="#ccd8d6", width=2)


def chart(im, which, stage):
    d = ImageDraw.Draw(im)
    if which == 0:
        text(d, 88, 186, "从 1 到 20，找出所有素数", 30, MUTED)
        origin, step = 110, 54
        d.line((origin, 340, origin+19*step, 340), fill=MUTED, width=3)
        for n in range(1, 21):
            xx = origin+(n-1)*step
            d.line((xx, 331, xx, 349), fill=MUTED, width=2)
            if n in (2,3,5,7,11,13,17,19):
                d.ellipse((xx-8,332,xx+8,348), fill=TEAL)
                text(d, xx, 296, str(n), 26, TEAL, True, "mt")
        if stage:
            for a,b in ((7,11),(11,13)):
                x1,x2 = origin+(a-1)*step,origin+(b-1)*step
                d.line((x1,365,x2,365),fill=AMBER,width=3)
                for xx in (x1,x2): d.line((xx,359,xx,371),fill=AMBER,width=3)
                text(d,(x1+x2)//2,383,f"相距 {b-a}",24,AMBER,False,"mt")
    elif which == 1:
        left, right, axis = 170, 680, 474
        low, high = 10, 28
        y = lambda value: round(axis-(value-low)*15.5)
        d.rectangle((left, y(high), right, axis),fill="#e9f2ed")
        d.line((left,y(high)-12,left,axis),fill=MUTED,width=3)
        d.line((left,axis,right+34,axis),fill=MUTED,width=3)
        d.line((right,y(high),right,axis),fill="#b3c7c1",width=2)
        for value in (10,15,20,25):
            yp=y(value); text(d,left-12,yp,str(value),22,MUTED,False,"rm")
            d.line((left-5,yp,left+6,yp),fill=MUTED,width=2)
        for xx, label in ((left,"0"),((left+right)//2,"1/2"),(right,"1")):
            text(d,xx,axis+14,label,23,MUTED,False,"mt")
        cx=(left+right)//2
        d.line((cx,y(high),cx,axis),fill=TEAL,width=4)
        for v in (14.134725,21.022040,25.010858):
            yp=y(v);d.ellipse((cx-8,yp-8,cx+8,yp+8),fill=AMBER)
        text(d, 80, 168, "虚部", 23, MUTED)
        text(d, 704, 478, "实部", 23, MUTED)
        text(d,816,223,"三个零点的虚部约为",33,INK,True)
        for i,s in enumerate(("14.1347","21.0220","25.0109")): text(d,825,280+i*49,s,30,MUTED)
        if stage: text(d,810,455,"临界线：实部 = 1/2",29,TEAL,True)
    elif which == 2:
        text(d,94,187,"取样序号",28,MUTED)
        for k,x in enumerate((112,378,644,910),start=1):
            card(d,(x,246,x+198,411),LIGHT if stage else WHITE)
            text(d,x+99,270,f"j = {k}",28,MUTED,False,"mt")
            formula(im,x+99,356,rf"{k}^4={k**4}",157,53,TEAL)
        if stage: formula(im,640,463,r"R_d(1),\quad R_d(16),\quad R_d(81),\quad R_d(256),\quad\ldots",915,46)
        else: formula(im,640,463,r"R_d(y)",195,52)
    elif which == 3:
        card(d,(80,200,1200,425),WHITE)
        formula(im,640,307,r"\sum_{j\leq T}4j^3 R_d(j^4)\ \leq\ C_{d,\epsilon}\,T^{2+\epsilon}",965,126,TEAL)
        if stage: text(d,640,463,"只控制上方；常数可以依赖 d 和 ε。",32,INK,True,"mt")
        else: text(d,640,463,"容许素数满足 d ≡ 9239（模 18480）。",29,MUTED,False,"mt")
    elif which == 4:
        entries=[("假设", "临界线右侧有零点"),("推得", "梅林变换出现极点")]
        if stage: entries.append(("矛盾", "上界与该极点不相容"))
        for i,(label,desc) in enumerate(entries):
            yy=187+i*103
            d.ellipse((110,yy+10,130,yy+30),fill=TEAL if i<2 else AMBER)
            if i: d.line((120,yy-72,120,yy+10),fill="#bdcbc5",width=3)
            text(d,160,yy,label,30,TEAL if i<2 else AMBER,True)
            text(d,336,yy,desc,38,INK,True)
    elif which == 5:
        if not stage:
            text(d,94,196,"用素因子出现的次数说明“局部”",30,MUTED)
            formula(im,640,320,r"12 = 2^2\times 3^1",570,83,TEAL)
            text(d,640,438,"从素数 2 看是 2 次，从素数 3 看是 1 次。",32,INK,False,"mt")
        else:
            card(d,(77,186,1202,418))
            formula(im,640,300,r"\sum_{j_0\leq j\leq T}4j^3\,\frac{\mathcal{R}_{n_x}}{n_x m a B_0}\ \leq\ C_{d,\alpha}T^{2+20\alpha},\quad x=j^4",1000,133,TEAL)
            text(d,640,456,"（A）是文中明确提出的算术估计。",32,INK,True,"mt")
    else:
        card(d,(86,195,1194,426))
        text(d,135,231,"条件",29,TEAL,True)
        text(d,135,305,"估计（A）成立",43,INK,True)
        formula(im,635,335,r"\Longrightarrow",130,57,TEAL)
        text(d,808,231,"结论",29,TEAL,True)
        text(d,808,305,"黎曼猜想成立",43,INK,True)
        if stage: text(d,640,456,"本文证明了箭头所表示的推论。",33,TEAL,True,"mt")
        else: text(d,640,456,"先读清楚形式化定理的前提和结论。",30,MUTED,False,"mt")


def render(scene, stage):
    im=Image.new("RGB",(WIDTH,HEIGHT),PAPER)
    d=ImageDraw.Draw(im)
    label,title,states=SCENES[scene]
    text(d,74,48,label,25,TEAL,True)
    text(d,73,91,title,49,INK,True)
    d.line((75,157,1205,157),fill="#c8d2ce",width=2)
    chart(im,scene,stage)
    d.rectangle((0,538,WIDTH,HEIGHT),fill=INK)
    for i,line in enumerate(states[stage][1]):
        text(d,74,565+i*47,line,34,WHITE)
    text(d,75,676,"Olga Holtz  ·  arXiv:2612.03144v1  ·  原作 CC BY 4.0，中文改编",18,"#b8cbd0")
    text(d,1202,676,f"{scene+1} / {len(SCENES)}",18,"#b8cbd0",False,"rt")
    return im


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",nargs="?",type=Path,default=Path(__file__).with_name("holtz-rh-zh.mp4"))
    target=parser.parse_args().output.resolve()
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        playlist=["ffconcat version 1.0"]
        duration=0
        for i,(_,_,states) in enumerate(SCENES):
            for j,(seconds,_) in enumerate(states):
                fname=f"frame-{i}-{j}.png"
                render(i,j).save(work/fname)
                playlist.extend([f"file {fname}",f"duration {seconds}"])
                duration+=seconds
        playlist.append(f"file {fname}")
        (work/"edit.txt").write_text("\n".join(playlist)+"\n",encoding="ascii")
        subprocess.run([
            "ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-i","edit.txt",
            "-t",str(duration),"-vf","fps=12","-an","-c:v","libx264","-crf","21",
            "-preset","slow","-threads","3","-pix_fmt","yuv420p","-movflags","+faststart",
            "-metadata","title=从四次幂取样到黎曼猜想",
            "-metadata","comment=中文教学改编自 Olga Holtz, The Riemann Hypothesis for humans, https://arxiv.org/abs/2612.03144v1 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).",
            str(target)
        ],cwd=work,check=True)


if __name__ == "__main__":
    main()
