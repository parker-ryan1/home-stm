"""Collects SolidCraft commands and runs them headless. Units mm. Origin: tip end at x=0,y=0; base underside z=0."""
import json, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parent.parent
CLI=r"C:\Program Files\SolidCraft\solidcraft-cli.exe"
def run(steps,name,source=None,timeout=1500):
    f=ROOT/"scripts"/"out"/(name+".json"); f.write_text(json.dumps(steps),encoding="utf8")
    r=subprocess.run([CLI,"run",str(f),"--results"]+(["--in",str(source)] if source else []),capture_output=True,text=True,encoding="utf8",timeout=timeout)
    try: out=json.loads(r.stdout)
    except ValueError: out=None
    if r.returncode or out is None or (isinstance(out,dict) and out.get("error")):
        e=(out or {}).get("error") if isinstance(out,dict) else None
        raise RuntimeError(f"{name}: "+(f"step {e.get('step')} {json.dumps(steps[e['step']-1])[:400]}: {e.get('error')}" if e else (r.stderr or r.stdout)[-1500:]))
    return [o.get("result",o) if isinstance(o,dict) else o for o in (out if isinstance(out,list) else out["results"])]
class B:
    def __init__(s): s.s=[]; s.n=0; s.bodies=[]
    def c(s,cmd,**p): s.s.append({"command":cmd,"params":p}); return s
    def op(s,op,b):
        s.n+=1
        if op=="new": s.bodies.append(b); return {"operation":"new","body_name":b,"name":f"{b} {s.n}"}
        return {"operation":op,"targets":[b],"name":f"{b} {op} {s.n}"}
    def box(s,b,op,lo,hi): return s.c("solid.box",corner=list(lo),length=hi[0]-lo[0],width=hi[1]-lo[1],height=hi[2]-lo[2],**s.op(op,b))
    def cyl(s,b,op,base,ax,d,h): return s.c("solid.cylinder",base=list(base),axis=ax,diameter=d,height=h,**s.op(op,b))
    def slot(s,b,x,y,half,w,z0,z1):
        """Through slot along x, round ends included in +-half, cut z0..z1."""
        s.n+=1; k=f"Slot sketch {s.n}"
        s.c("sketch.create",plane="XY",offset=z0,name=k).c("sketch.slot.overall",p0=[x-half,y],p1=[x+half,y],width=w).c("sketch.finish")
        return s.c("solid.extrude",sketch=k,distance=z1-z0,**s.op("cut",b))
    def color(s,col,*b,opacity=1): return s.c("appearance.assign",bodies=list(b),color=col,opacity=opacity)
