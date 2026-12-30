import sys, json
from cad import B, run, ROOT
from parts import *
def core(g=1,iso=False,cov=True):
    b=B(); base(b); block(b); lid(b); carrier(b); table(b,g); bought(b,g)
    if cov: cover(b)
    if iso: isolation(b)
    return b
def check(b,name,save=None):
    s=b.s+[{"command":"inspect.measure","params":{}},{"command":"inspect.interference","params":{}},{"command":"inspect.check_body","params":{}}]
    if save: s+=[{"command":"file.save","params":{"path":str(save),"overwrite":True}}]
    r=run(s,name); k=len(b.s); m,i,c=r[k],r[k+1],r[k+2]
    names={x["name"] for x in m["bodies"]}
    ok=names==set(b.bodies) and all(x.get("closed",True) for x in m["bodies"]) and i["count"]==0 and not i["unchecked"] and c["verdict"]!="errors"
    print("ok  " if ok else "BAD ",name,len(names),"bodies; clashes",[(x.get("a"),x.get("b"),x.get("volume_mm3")) for x in i["interferences"]],"; solids",c["verdict"], names^set(b.bodies) or "")
    return ok,m
if __name__=="__main__":
    ok=True
    for n,f in {**MACHINED,**PRINTED}.items():
        b=B(); f(b); d="machining" if n in MACHINED else "printing"
        o,m=check(b,n,ROOT/"parts"/(n+".sc")); ok&=o
        e=[{"command":"file.export_step","params":{"path":str(ROOT/d/(n+".step"))}}]
        if n in PRINTED: e+=[{"command":"file.export_stl","params":{"path":str(ROOT/d/(n+".stl")),"quality":"fine"}}]
        run(e,n+"_export",ROOT/"parts"/(n+".sc"))
    for g in(0,3.5,7.5): ok&=check(core(g),f"core_gap_{g}")[0]
    ok&=check(core(1,True),"assembly",ROOT/"stm-assembly.sc")[0]
    ok&=check(core(1,cov=False),"core",ROOT/"stm-core.sc")[0]
    sys.exit(not ok)
