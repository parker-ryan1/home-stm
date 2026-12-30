"""Brings the parts made in 3D Builds (claude3d/) into SolidCraft with the existing microscope and checks fits and clashes."""
import json, sys, collections
from cad import B, run, ROOT
from parts import *
C=ROOT/"claude3d"; J=json.loads((C/"parts.json").read_text(encoding="utf8"))
def ins(n,m=None,**k): return {"command":"file.insert_step","params":{"path":str(C/n),"flatten":True,"link":False,**({"matrix":m} if m else {}),**k}}
def mat(x,y,z): # local z -> given axis
    return {"X":[0,0,1,x, 1,0,0,y, 0,1,0,z],"Y":[1,0,0,x, 0,0,-1,y, 0,1,0,z],"Y+":[0,1,0,x, 0,0,1,y, 1,0,0,z],"Z":[1,0,0,x, 0,1,0,y, 0,0,1,z]}
def named():
    """Import order -> readable names, matched by position and product name."""
    r=run([ins("new_parts.step"),{"command":"inspect.measure","params":{}}],"v_names"); free=r[1]["bodies"][:]; out={}
    import re
    for p in J["parts"]:
        for k,q in enumerate(p["positions"]):
            o=q["origin"]; c=[b for b in free if re.sub(r" \(\d+\)$","",b["name"])==p["step_product_name"] and all(b["bbox"]["min"][i]-4<=o[i]<=b["bbox"]["max"][i]+4 for i in range(3))]
            if not c and p["count"]==1: c=[b for b in free if b["name"]==p["step_product_name"]]
            if not c: raise SystemExit(f"no body for {p['name']} {k} at {o}")
            v=lambda b:sum((b["bbox"]["max"][i]+b["bbox"]["min"][i]-2*o[i])**2 for i in range(3))
            b=min(c,key=v); free.remove(b); out[b["name"]]=f"{p['name']} {k+1}"
    assert not free,[b["name"] for b in free]; return out
def scene(g,names,iso):
    b=B(); base(b); block(b); lid(b); carrier(b); table(b,g); bought(b,g); cover(b)
    if iso: isolation(b)
    bars=[k for k in b.bodies if k.startswith(("Post","Rail","Crossbar"))]; drop=bars+["Preamp board"]+(["Plate 3"] if iso else [])
    s=b.s[:]
    if drop: s.append({"command":"solid.remove","params":{"bodies":drop}})
    s.append(ins("preamp_board.step"))
    s.append(ins("new_parts.step")); n=[k for k in names if g==1 or not names[k].startswith("table_screws")]
    if len(n)<len(names): s.append({"command":"solid.remove","params":{"bodies":[k for k in names if k not in n]}})
    s+=[{"command":"body.rename","params":{"body":k,"name":names[k]}} for k in n]
    if g!=1: # same screws, redrawn where the table is
        t=B()
        for k,x in enumerate((11.1,16.1),1): m=f"table_screws {k}"; t.cyl(m,"new",(x+g,0,14),"Z",3.8,2).cyl(m,"join",(x+g,0,11),"Z",2,3.5)
        s+=t.s
    if iso:
        s.append(ins("top_plate.step"))
        e=1
        for x in(-1,1):
            for y in(-1,1): s.append(ins("profile_30_slot8_385.step",mat(x*215,y*215,-145)["Z"]))
        for z in(-130,225):
            for q in(-1,1): s+=[ins("profile_30_slot8_400.step",mat(-200,q*215,z)["X"]),ins("profile_30_slot8_400.step",mat(q*215,-200,z)["Y+"])]
        for q in(-1,1): s.append(ins("profile_30_slot8_400.step",mat(-200,q*135,225)["X"]))
    return s
def expected():
    """New part -> what its thread may overlap, from the design's own list."""
    E={"base_screws":"Scanner block","slider_screws":"Slider bed","table_screws":"Slider carriage","preamp_screws":"Scanner block","carrier_screws":"Scanner block","lid_screws":"Scanner block",
       "terminal_screws":"Base","ground_screw":"Base","plate_saddle_screws":"Top plate","box_lid_screws":"box_body"}
    return E
def verify(g,names,iso,save=None):
    s=scene(g,names,iso); k=len(s)
    s+=[{"command":"inspect.measure","params":{}},{"command":"inspect.interference","params":{"budget_s":900}},{"command":"inspect.check_body","params":{}}]
    if save: s.append({"command":"file.save","params":{"path":str(save),"overwrite":True}})
    r=run(s,f"v_{g}_{iso}"); m,i,c=r[k:k+3]; E=expected(); good=collections.Counter(); bad=[]
    for x in i["interferences"]:
        a,b=x["a"],x["b"]; ok=any(E.get(p.rsplit(" ",1)[0])and q.startswith(E[p.rsplit(" ",1)[0]]) or E.get(p)and q.startswith(E[p]) for p,q in((a,b),(b,a)))
        if ok: good[" / ".join(sorted((a.rsplit(" ",1)[0],b)))]+=1; 
        else: bad.append((a,b,round(x["volume_mm3"],3)))
    print(f"gap {g} {'full' if iso else 'core'}: {len(m['bodies'])} bodies, open {[x['name'] for x in m['bodies'] if not x['closed']]}, solids {c['verdict']}, unchecked {i['unchecked']}\n  thread overlaps {dict(good)}\n  CLASHES {bad}")
    return m,i,bad
if __name__=="__main__":
    n=named(); (ROOT/"scripts/out/names.json").write_text(json.dumps(n)); print("matched",len(n))
    bad=[]
    for g in(0,3.5,7.5): bad+=verify(g,n,False)[2]
    m,i,b=verify(1,n,True,ROOT/"stm-complete.sc"); bad+=b
    (ROOT/"scripts/out/full.json").write_text(json.dumps({"m":m,"i":i})); sys.exit(bool(bad))
