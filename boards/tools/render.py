"""Pictures of the finished boards, drawn from the Gerber files."""
import sys, json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from check import draw, drills, OUT
for n in sys.argv[1:] or("preamp","carrier"):
    J=json.loads((OUT/n/"board.json").read_text()); w,h=J["w"],J["h"]; S=20 if w>100 else 60; g=OUT/n/"gerber"; f=lambda e:draw(g/f"{n}{e}",w,h,S)
    top,l3,bot,mask,silk=f(".GTL"),f(".G3"),f(".GBL"),f(".GTS"),f(".GTO"); holes=np.zeros_like(top); Y,X=np.mgrid[:top.shape[0],:top.shape[1]]
    for x,y,d in drills(g/f"{n}-PTH.DRL")+drills(g/f"{n}-NPTH.DRL"): holes|=np.hypot(X/S-x,Y/S-y)<d/2
    im=np.empty(top.shape+(3,)); im[:]=(.06,.32,.2); im[top]=(.13,.5,.32); im[mask&top]=(.85,.7,.35); im[silk&~mask]=(1,1,1); im[holes]=(.1,.1,.1)
    lay=np.ones(top.shape+(3,)); lay[bot]=(.35,.55,.95); lay[l3]=(.95,.65,.25) ; lay[top]=(.8,.2,.2); lay[holes]=(0,0,0)
    for k,a in(("top",im),("layers",lay)): plt.imsave(OUT/n/f"{k}.png",a[::-1].copy(order="C"))
