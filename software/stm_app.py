"""Microscope window.  python stm_app.py sim   or   python stm_app.py COM5"""
import sys, time, pathlib, tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from stm_link import Link, flatten, spots, save
DATA=pathlib.Path(__file__).resolve().parent.parent/"scans"
class App:
    F=(("bias","Bias (V)",.05),("set","Current (nA)",1),("ki","Feedback",.3),("rate","Lines per second",4),("px","Pixels",128),("slider","Slider drive (V)",10),("steps","Steps per search",1))
    def __init__(s,root,port):
        s.r=root; s.l=Link(port); s.t=0; s.was=""; root.title("STM - "+("SIMULATOR, not real data" if port=="sim" else port)); s.sim=port=="sim"
        f=ttk.Frame(root,padding=10); f.pack(side="left",fill="y"); s.v={}
        s.stat=ttk.Label(f,text="connecting",width=34,justify="left"); s.stat.grid(columnspan=2,sticky="w",pady=(0,8))
        rows=[(k,t,d) for k,t,d in s.F]+[("nm","Scan width (nm)",3),("xy","Calibration XY (nm/V)",32.8),("zc","Calibration Z (nm/V)",100)]
        for k,t,d in rows: ttk.Label(f,text=t).grid(column=0,sticky="w"); e=ttk.Entry(f,width=9); e.insert(0,d); e.grid(column=1,row=f.grid_size()[1]-1,pady=1); s.v[k]=e
        for t,c in (("Apply settings",s.apply),("Approach",lambda:s.go("approach")),("Scan",s.scan),("Save image",s.save),("Back sample away 500 steps",lambda:s.go("slide -500"))): ttk.Button(f,text=t,command=c).grid(columnspan=2,sticky="ew",pady=2)
        tk.Button(f,text="STOP AND RETRACT",bg="#b3261e",fg="white",command=lambda:s.go("stop")).grid(columnspan=2,sticky="ew",pady=8)
        s.fig=Figure(figsize=(9,4.6),layout="constrained"); s.a=s.fig.subplots(1,2); s.c=FigureCanvasTkAgg(s.fig,root); s.c.get_tk_widget().pack(side="right",fill="both",expand=True); s.loop()
    def num(s,k): return float(s.v[k].get())
    def go(s,c):
        try:
            s.l.send(c); return True
        except (RuntimeError,TimeoutError,ValueError) as e: messagebox.showwarning("STM",str(e)); return False
    def apply(s):
        try: return all(s.go(f"{k} {s.num(k)}") for k,_,_ in s.F) and s.go(f"size {s.num('nm')/s.num('xy'):.5f}")
        except (ValueError,ZeroDivisionError): messagebox.showwarning("STM","Every setting must be a number."); return False
    def scan(s):
        if s.apply(): s.l.scan.clear(); s.n=int(s.num("px")); s.w=s.num("nm"); s.go("scan")
    def draw(s):
        n=getattr(s,"n",0)
        if not n or not s.l.scan: return
        im=flatten(s.l.image(n)*-s.num("zc")); g=np.isfinite(im)
        if not g.any(): return
        for a in s.a: a.clear()
        lo,hi=np.percentile(im[g],[1,99]); s.a[0].imshow(im,origin="lower",extent=[0,s.w,0,s.w],cmap="copper",vmin=lo,vmax=hi); s.a[0].set(title="Height"+(" (simulated)" if s.sim else ""),xlabel="nm",ylabel="nm")
        if g.all():
            w=np.hanning(n); q=np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(im*np.outer(w,w))))); m=(n-1)/s.w/2; s.a[1].imshow(q,origin="lower",extent=[-m,m,-m,m],cmap="magma"); s.a[1].set(xlim=(-8,8),ylim=(-8,8),xlabel="1/nm",title="Pattern spacing: "+", ".join(f"{x[0]:.3f}" for x in spots(im,s.w,3))+" nm")
        s.c.draw_idle()
    def save(s):
        n=getattr(s,"n",0)
        if not n or not s.l.scan: return messagebox.showinfo("STM","No scan yet.")
        DATA.mkdir(exist_ok=True); p=DATA/((("SIM_" if s.sim else "")+time.strftime("%Y%m%d_%H%M%S"))); z=s.num("zc")
        save(p,s.l.image(n)*-z,s.w,{"back_nm":s.l.image(n,1)*-z,"current_nA":s.l.image(n,0,"i"),"simulated":s.sim,**{k:s.v[k].get() for k in s.v}}); s.fig.savefig(p.with_suffix(".png"),dpi=130); messagebox.showinfo("STM",f"Saved {p.name}")
    def loop(s):
        try:
            q=s.l.poll(1); s.stat["text"]=f"State: {q['state']} {q['why']}\nCurrent: {q['i']:.3f} nA\nZ: {q['z']:.3f} V   steps: {q['steps']:.0f}\nLoop load: {q['load']:.0f}%"; s.t+=1
            if (q["state"]=="scan" and s.t%5==0) or (s.was=="scan" and q["state"]!="scan"): s.draw()
            s.was=q["state"]
        except Exception as e: s.stat["text"]=f"No answer: {type(e).__name__}"
        s.job=s.r.after(200,s.loop)
if __name__=="__main__":
    if len(sys.argv)!=2: sys.exit(__doc__)
    root=tk.Tk(); a=App(root,sys.argv[1]); root.protocol("WM_DELETE_WINDOW",lambda:(a.l.close(),root.destroy())); root.mainloop()
