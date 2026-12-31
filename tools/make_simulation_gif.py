#!/usr/bin/env python3
"""Regenerate the animated simulation figure from the committed run data."""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
ROOT=pathlib.Path(__file__).resolve().parent.parent
plt.rcParams.update({"figure.facecolor":"#111318","axes.facecolor":"#111318","text.color":"#f2f2f2","axes.edgecolor":"#555","axes.labelcolor":"#f2f2f2","xtick.color":"#bbb","ytick.color":"#bbb","font.size":10})
RED="#e63946"; TEAL="#2ec4b6"; AMBER="#f4a261"; SKY="#6cb4ee"
def save(fig,update,frames,out,fps=12):
    anim=FuncAnimation(fig,update,frames=frames,interval=1000//fps)
    out.parent.mkdir(parents=True,exist_ok=True)
    anim.save(out,writer=PillowWriter(fps=fps)); print("wrote",out)
def idx(n,frames): return max(2,int(n*(frames+1)/FRAMES))
FRAMES=44

import csv
rows=list(csv.DictReader(open(ROOT/"reports/power_thermal.csv")))
fig,ax=plt.subplots(figsize=(8,3.6))
fig.suptitle("Rev B driver board thermal calculation: junction temperature")
ax.grid(alpha=.25); ax.set(xlabel="phase current (A)",ylabel="estimated Tj (C)",xlim=(0,32),ylim=(0,200))
ax.axhline(175,color=RED,ls="--",lw=1.2); ax.text(1,180,"175 C limit",color=RED)
duties=sorted(set(float(r["duty_high"]) for r in rows)); lines=[]
for d,col in zip(duties,[SKY,TEAL,AMBER,RED]):
    pts=[r for r in rows if float(r["duty_high"])==d]
    lines.append((ax.plot([],[],color=col,lw=2,marker="o",ms=3,label=f"duty {d}")[0],
                  [float(r["phase_current_A"]) for r in pts],[float(r["tj_est_C"]) for r in pts]))
ax.legend(loc="upper left",fontsize=8)
def update(f):
    out=[]
    for line,xs,ys in lines:
        i=idx(len(xs),f); line.set_data(xs[:i],ys[:i]); out.append(line)
    return out
save(fig,update,FRAMES,ROOT/"docs/simulation.gif")
# Board render crossfade from the committed KiCad renders.
from PIL import Image
top=Image.open(ROOT/"docs/render_top.png").convert("RGB"); bot=Image.open(ROOT/"docs/render_bottom.png").convert("RGB")
size=(480,int(480*top.height/top.width)); top=top.resize(size); bot=bot.resize(size)
frames=[]
for i in range(24):
    k=i/23; frames.append(Image.blend(top,bot,k if k<0.5 else 1-k) if False else Image.blend(top,bot,abs(1-2*k)))
frames=[f.quantize(colors=128) for f in frames]
frames[0].save(ROOT/"docs/board_renders.gif",save_all=True,append_images=frames[1:],duration=110,loop=0,optimize=True)
print("wrote",ROOT/"docs/board_renders.gif")
