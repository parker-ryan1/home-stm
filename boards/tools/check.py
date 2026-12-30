"""Independent check: reads the finished Gerber and drill files back, redraws the copper, and compares it with the netlist.
Shorts, breaks, spacing, ring width, holes too near copper or edge. Run: python check.py carrier preamp"""
import re, sys, json, numpy as np
from pathlib import Path
from matplotlib.path import Path as MP
from scipy import ndimage as nd
OUT=Path(__file__).resolve().parent.parent
def draw(f,w,h,S):
    nx,ny=int(round(w*S))+1,int(round(h*S))+1; a=np.zeros((ny,nx),bool); ap={}; cur=None; x=y=0; pol=True; region=None
    def put(x0,y0,x1,y1,fn):
        i0,i1=max(0,int(x0*S)-1),min(nx,int(x1*S)+3);j0,j1=max(0,int(y0*S)-1),min(ny,int(y1*S)+3)
        if i0>=i1 or j0>=j1: return
        X,Y=np.meshgrid(np.arange(i0,i1)/S,np.arange(j0,j1)/S); m=fn(X,Y)<=1e-9; v=a[j0:j1,i0:i1]; v[m]=pol
    for t in re.findall(r"%[^%]*%|[^*\n%]+\*",f.read_text()):
        t=t.strip("%\n ").rstrip("*")
        if m:=re.match(r"ADD(\d+)([CR]),([\d.X]+)",t): ap[int(m[1])]=(m[2],[float(q) for q in m[3].split("X")])
        elif t in("LPD","LPC"): pol=t=="LPD"
        elif t=="G36": region=[]
        elif t=="G37":
            p=np.array(region); j0,j1=0,ny
            X,Y=np.meshgrid(np.arange(nx)/S,np.arange(ny)/S)
            if len(p)==5 and len({tuple(q) for q in p})==4 and p[0][1]==p[1][1]: m=(X>=p[:,0].min()-1e-9)&(X<=p[:,0].max()+1e-9)&(Y>=p[:,1].min()-1e-9)&(Y<=p[:,1].max()+1e-9)
            else: m=MP(p).contains_points(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape)
            a[m]=pol; region=None
        elif m:=re.fullmatch(r"D(\d+)",t):
            if int(m[1])>=10: cur=ap[int(m[1])]
        elif m:=re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])",t):
            u,v,d=int(m[1])/1e6,int(m[2])/1e6,m[3]
            if region is not None: region.append((u,v))
            elif d=="3":
                if cur[0]=="C": r=cur[1][0]/2; put(u-r,v-r,u+r,v+r,lambda X,Y:np.hypot(X-u,Y-v)-r)
                else: rw,rh=cur[1][0]/2,cur[1][1]/2; put(u-rw,v-rh,u+rw,v+rh,lambda X,Y:np.maximum(abs(X-u)-rw,abs(Y-v)-rh))
            elif d=="1":
                r=cur[1][0]/2; dx,dy=u-x,v-y; L=dx*dx+dy*dy or 1; x0,y0=x,y
                def seg(X,Y): t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L,0,1); return np.hypot(X-x0-t*dx,Y-y0-t*dy)-r
                put(min(x,u)-r,min(y,v)-r,max(x,u)+r,max(y,v)+r,seg)
            x,y=u,v
    return a
def drills(f):
    T={};o=[];c=None
    for l in f.read_text().splitlines():
        if m:=re.fullmatch(r"T(\d+)C([\d.]+)",l): T[m[1]]=float(m[2])
        elif m:=re.fullmatch(r"T(\d+)",l): c=T[m[1]]
        elif m:=re.fullmatch(r"X([-\d.]+)Y([-\d.]+)",l): o.append((float(m[1]),float(m[2]),c))
    return o
def check(name,S=40,tamper=None):
    d=OUT/name; J=json.loads((d/"board.json").read_text()); w,h=J["w"],J["h"]; g=d/"gerber"; bad=[]
    L=[draw(g/f"{name}{e}",w,h,S) for e in(".GTL",".G2",".G3",".GBL")]; P=drills(g/f"{name}-PTH.DRL"); N=drills(g/f"{name}-NPTH.DRL")
    if tamper: tamper(L,S)
    lab=[];off=0
    for a in L: q,n=nd.label(a,np.ones((3,3))); q=q.astype(np.int32); q[q>0]+=off; off+=n; lab.append(q)
    par=list(range(off+1))
    def fd(k):
        while par[k]!=k: par[k]=par[par[k]]; k=par[k]
        return k
    ring=9
    for x,y,dd in P:
        ids=set()
        for k,q in enumerate(lab):
            r=int((dd/2+.12)*S); i,j=int(round(x*S)),int(round(y*S)); v=q[max(0,j-r):j+r+1,max(0,i-r):i+r+1]; yy,xx=np.mgrid[-r:r+1,-r:r+1]; m=np.hypot(xx,yy)<=r
            if v.shape!=m.shape: bad.append(f"hole at board edge {x},{y}"); continue
            t=set(np.unique(v[m]))-{0}
            if k!=1 and 0 in v[m]: bad.append(f"thin ring at {x:.2f},{y:.2f} layer {k+1}")
            ids|=t
        ids=[fd(t) for t in ids]
        for t in ids[1:]: par[fd(t)]=fd(ids[0])
    root=np.array([fd(k) for k in range(off+1)],np.int32); lab=[root[q] for q in lab]
    comp={};name_of={}
    for p in J["pads"]:
        c=int(lab[0][int(round(p["y"]*S)),int(round(p["x"]*S))]); comp.setdefault(p["net"],set()).add(c); name_of.setdefault(c,set()).add(p["net"])
        if c==0: bad.append(f"no copper at {p['ref']}.{p['pin']}")
    for n,c in comp.items():
        if len(c)>1: bad.append(f"BREAK in {n}: {len(c)} pieces")
    for c,n in name_of.items():
        if len(n)>1: bad.append(f"SHORT {sorted(n)}")
    stray=[c for c in np.unique(np.concatenate([np.unique(q) for q in lab])) if c and int(c) not in name_of]
    big=[c for c in stray if sum((q==c).sum() for q in lab)/S/S>.05]
    if big: bad.append(f"{len(big)} loose pieces of copper: "+str([(k+1,*[round(float(v)/S,1) for v in np.argwhere(q==c).mean(0)[::-1]],round(float((q==c).sum())/S/S,2)) for c in big for k,q in enumerate(lab) if (q==c).any()]))
    gap=9;where=None
    for k,q in enumerate(lab):
        D,I=nd.distance_transform_edt(q==0,return_indices=True); near=q[I[0],I[1]]
        for ax in(0,1):
            a=[slice(None)]*2;b=[slice(None)]*2;a[ax]=slice(0,-1);b[ax]=slice(1,None);a,b=tuple(a),tuple(b)
            m=near[a]!=near[b]; s=np.where(m,D[a]+D[b],1e9); t=int(s.argmin()); v=s.flat[t]/S
            if v<gap: jj,ii=np.unravel_index(t,s.shape); gap=v; where=(k+1,round(ii/S,2),round(jj/S,2))
        edge=min(np.argwhere(q.any(0)).min(),np.argwhere(q.any(1)).min(),q.shape[1]-1-np.argwhere(q.any(0)).max(),q.shape[0]-1-np.argwhere(q.any(1)).max())/S
        if edge<.27: bad.append(f"copper {edge} from edge")
        for x,y,dd in P+N:   # copper of another net near a drilled wall
            own=int(lab[0][int(round(y*S)),int(round(x*S))]) if (x,y,dd) in P else -1; r=int((dd/2+.2)*S); i,j=int(round(x*S)),int(round(y*S)); v=q[max(0,j-r):j+r+1,max(0,i-r):i+r+1]
            yy,xx=np.mgrid[max(0,j-r)-j:max(0,j-r)-j+v.shape[0],max(0,i-r)-i:max(0,i-r)-i+v.shape[1]]
            if ((v!=own)&(v>0)&(np.hypot(xx,yy)<r)).any(): bad.append(f"copper near hole {x:.2f},{y:.2f} layer {k+1}")
    A=P+N; hh=min(np.hypot(a[0]-b[0],a[1]-b[1])-(a[2]+b[2])/2 for i,a in enumerate(A) for b in A[i+1:])
    if gap<.14: bad.append(f"spacing {gap:.3f} at {where}")
    if hh<.24: bad.append(f"holes {hh:.2f} apart")
    if not tamper: print(f"{name}: {len(J['parts'])} parts, {len([n for n in comp if not n.startswith('NC_')])} nets, {len(P)} plated holes, smallest spacing {gap:.3f} mm {where}, smallest hole-to-hole {hh:.2f} mm")
    return bad
if __name__=="__main__":
    ok=True
    for n in sys.argv[1:] or("preamp","carrier"):
        b=check(n); print("  PROBLEMS" if b else "  no problems",b[:12]); ok&=not b
        J=json.loads((OUT/n/"board.json").read_text()); p=next(q for q in J["pads"] if q["net"] in("SIG","SCK"))
        def cut(L,S): i,j=int(p["x"]*S),int(p["y"]*S); L[0][j-40:j+41,i-60:i+61]=False; L[0][j-2:j+3,i-2:i+3]=True
        def join(L,S): i,j=int(p["x"]*S),int(p["y"]*S); L[0][j-2:j+3,max(0,i-160):i+160]=True
        t=[bool([q for q in check(n,tamper=f) if k in q]) for f,k in((cut,"BREAK"),(join,"SHORT"))]; print("  planted break and short found:",t); ok&=all(t)
    sys.exit(not ok)
