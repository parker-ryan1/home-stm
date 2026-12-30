"""Solves the circuit straight from each board's netlist (ideal op-amps) and checks the voltages it should give."""
import json, re, numpy as np
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent
def val(s): m=re.match(r"([\d.]+)([RkMunp]?)",s); return float(m[1])*{"R":1,"":1,"k":1e3,"M":1e6,"u":1e-6,"n":1e-9,"p":1e-12}[m[2]]
OP={"SOIC14":[(3,2,1),(5,6,7),(10,9,8),(12,13,14)],"SOIC8":[(3,2,6)]}
def solve(name,fixed={},inject={},f=0,extra=()):
    J=json.loads((OUT/name/"board.json").read_text()); pin={(p["ref"],int(p["pin"])):p["net"] for p in J["pads"]}; nets=sorted({p["net"] for p in J["pads"]}); ix={n:i for i,n in enumerate(nets)}
    n=len(nets); ops=[(pin[p["ref"],a],pin[p["ref"],b],pin[p["ref"],c]) for p in J["parts"] if p["value"][:3]=="OPA" for a,b,c in OP[p["fp"]]]
    buf=[(pin[p["ref"],3],pin[p["ref"],6]) for p in J["parts"] if p["value"][:3]=="BUF"]; fixed={"GND":0,**fixed}
    N=n+len(ops)+len(buf)+len(fixed); A=np.zeros((N,N),complex); b=np.zeros(N,complex)
    def y(p,q,g): i,j=ix[p],ix[q]; A[i,i]+=g;A[j,j]+=g;A[i,j]-=g;A[j,i]-=g
    for i in range(n): A[i,i]+=1e-15
    for p in J["parts"]:
        if p["fp"] in("0805","1206") and p["ref"][0] in "RC": g=1/val(p["value"]) if p["ref"][0]=="R" else 2j*np.pi*f*val(p["value"]); y(pin[p["ref"],1],pin[p["ref"],2],g)
    for p,q,g in extra: y(p,q,g)
    k=n
    for a,bn,o in ops: A[ix[o],k]=1; A[k,ix[a]]+=1; A[k,ix[bn]]-=1; k+=1
    for i,o in buf: A[ix[o],k]=1; A[k,ix[i]]=1; A[k,ix[o]]=-1; k+=1
    for m,v in fixed.items(): A[ix[m],k]=1; A[k,ix[m]]=1; b[k]=v; k+=1
    for m,i in inject.items(): b[ix[m]]+=i
    v=np.linalg.solve(A,b); return {m:v[ix[m]] for m in nets}
bad=0
def want(what,got,exp,tol=.01):
    global bad; ok=abs(got-exp)<=tol*max(1e-3,abs(exp)); bad+=not ok; print("ok " if ok else "BAD",what,f"{got.real:.4f}" if abs(got.imag)<1e-9 else f"{abs(got):.4f}","expected",exp)
for x,y,z in((1,0,0),(0,1,0),(0,0,1),(2.5,-1.5,-6)):
    v=solve("carrier",dict(DAC_X=x,DAC_Y=y,DAC_Z=z,DAC_BIAS=0,DAC_SLD=0))
    for q,e in zip((1,2,3,4),(-(z+x),-(z-x),-(z+y),-(z-y))): want(f"X{x} Y{y} Z{z} quarter {q}",v[f"QUAD{q}"],e)
F=dict(DAC_X=0,DAC_Y=0,DAC_BIAS=.05,DAC_SLD=5); v=solve("carrier",dict(F,DAC_Z=0)); want("bias",v["BIAS_OUT"],.05); want("slider",v["SLD_OUT"],5)
f=1/(2*np.pi*1e4*3.3e-9); want(f"mixer at {f:.0f} Hz (half power)",abs(solve("carrier",dict(F,DAC_Z=1),f=f)["QUAD1"])+0j,.7071)
want("preamp, 1 nA in",solve("preamp",{"+15V":15,"-15V":-15},{"IN":1e-9})["SIG"],-.1)
want("signal to ADC pin",solve("carrier",dict(F,DAC_Z=0,SIG=.1),extra=[("AIN","GND",1e-6)])["AIN"],.1)
print("ALL PASS" if not bad else f"{bad} FAILED"); raise SystemExit(bool(bad))
