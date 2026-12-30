"""DISPLAY MODELS of a theoretical machine. Tools: 1 nm = 20 mm. Arm: 1 nm = 1 mm (100 nm long, 30 nm wide, from secondary sources)."""
import numpy as np, sys
from cad import B, run, ROOT
from build import check
S=2.0; R={"C":.95,"H":.7,"Ge":1.3}; COL={"habst":"#4a5057","hdon":"#5b8fc7","dimer":"#c77d3b"}
u=lambda v:np.array(v,float)/np.linalg.norm(v)
def adamantane(top="C",tl=1.54):
    a=1.54/3**.5; P=[a*np.array(v,float) for v in((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1),(2,0,0),(-2,0,0),(0,2,0),(0,-2,0),(0,0,2),(0,0,-2))]
    bonds=[(i,j) for i in range(4) for j in range(4,10) if abs(np.linalg.norm(P[i]-P[j])-1.54)<.01]
    if top=="Ge":                                          # push the top atom out until its three bonds are Ge-C length
        d=u((1,1,1)); t=0
        while np.linalg.norm(P[0]+t*d-P[4])<tl: t+=1e-4
        P[0]=P[0]+t*d
    return ["Ge" if (top=="Ge" and k==0) else "C" for k in range(10)],P,bonds
def hydrogens(E,P,bonds,skip):
    n=len(P)
    for k in range(n):
        if k in skip: continue
        q=[u(P[j if i==k else i]-P[k]) for i,j in bonds if k in(i,j) and max(i,j)<n]
        if len(q)==3: ds=[-u(sum(q))]
        elif len(q)==2: b=-u(q[0]+q[1]); c=u(np.cross(*q)); ds=[.577*b+.816*c,.577*b-.816*c]
        else: continue
        for d in ds: E.append("H"); P.append(P[k]+1.09*d); bonds.append((k,len(P)-1))
def turn(P,up):
    z=u(up); x=u(np.cross((0,1,0) if abs(z[1])<.9 else (1,0,0),z)); y=np.cross(z,x); M=np.array([x,y,z]); return [M@p for p in P]
def habst():
    E,P,b=adamantane(); d=u((1,1,1)); P+=[P[0]+1.46*d,P[0]+2.67*d]; E+=["C","C"]; b+=[(0,10),(10,11)]; hydrogens(E,P,b,{0,10,11}); return E,turn(P,d),b
def hdon():
    E,P,b=adamantane("Ge",1.95); d=u((1,1,1)); P.append(P[0]+1.53*d); E.append("H"); b.append((0,10)); hydrogens(E,P,b,{0,10}); return E,turn(P,d),b
def dimer():                                                # two Ge joined by the C2 dimer and two plain two-carbon bridges: SIMPLIFIED cage
    E=["Ge","Ge","C","C"]; P=[np.array(v,float) for v in((-2.07,0,0),(2.07,0,0),(-.62,0,1.30),(.62,0,1.30))]; b=[(0,2),(2,3),(1,3)]
    for s in(-1,1):
        n=len(P); y,z=1.45*np.sin(np.radians(120))*s,1.45*np.cos(np.radians(120)); P+=[np.array((-.77,y,z)),np.array((.77,y,z))]; E+=["C","C"]; b+=[(0,n),(n,n+1),(1,n+1)]
    hydrogens(E,P,b,{0,1,2,3}); return E,P,b
def lengths(E,P,b):
    o={}
    for i,j in b: o.setdefault("-".join(sorted((E[i],E[j]))),set()).add(round(float(np.linalg.norm(P[i]-P[j])),2))
    return o
def tool(n,f):
    E,P,b=f(); print("    ",n,"bond lengths, angstrom:",lengths(E,P,b)); low=min(p[2] for p in P); P=[(p-np.array((0,0,low)))*S+np.array((0,0,12)) for p in P]
    m=B(); m.cyl(n,"new",(0,0,0),"Z",22,3); m.cyl(n,"join",(0,0,2.5),"Z",9,10.1)
    for e,p in zip(E,P): m.c("solid.sphere",radius=R[e],center=[float(x) for x in p],**m.op("join",n))
    for i,j in b: d=P[j]-P[i]; m.cyl(n,"join",[float(x) for x in P[i]],[float(x) for x in u(d)],1.0,float(np.linalg.norm(d)))
    return m.color(COL[n],n)
T=np.radians(20); AX=[float(np.sin(T)),0,float(np.cos(T))]
def half(m,b,z,above):
    """Cut away everything above or below the plane tilted 20 degrees through (0,0,z)."""
    m.n+=1; k=f"Cant {m.n}"; h=20*np.tan(T); e=z+(40 if above else -40)
    m.c("sketch.create",plane={"origin":[0,20,0],"x_dir":[1,0,0],"y_dir":[0,0,1]},name=k).c("sketch.line",points=[[-20,z+h],[20,z-h],[20,e],[-20,e]],closed=True).c("sketch.finish")
    m.c("solid.extrude",sketch=k,distance=40,**m.op("cut",b))
def arm(ex=0):
    m=B(); z=[0,ex,2*ex,3*ex,4*ex]
    m.cyl("Arm base","new",(0,0,z[0]),"Z",50,8).cyl("Arm base","join",(0,0,z[0]+7.5),"Z",23,6.5).cyl("Arm base","cut",(0,0,z[0]-1),"Z",8,20)
    n="Sleeve"; m.cyl(n,"new",(0,0,z[1]+8),"Z",30,44).cyl(n,"cut",(0,0,z[1]+7),"Z",23.5,46).box(n,"cut",(-5,-20,z[1]+18),(5,-8,z[1]+46))
    n="Telescoping tube"; m.cyl(n,"new",(0,0,z[2]+32),"Z",23,40).cyl(n,"join",(0,0,z[2]+71.5),"Z",14,4.5).cyl(n,"cut",(0,0,z[2]+30),"Z",8,50)
    n="Lower wedge"; q=z[3]; m.cyl(n,"new",(0,0,q+72),"Z",26,20); half(m,n,q+82,True)
    m.cyl(n,"join",[-AX[0],0,q+82-AX[2]],AX,14,4).cyl(n,"cut",(0,0,q+71),"Z",14.5,5.5).cyl(n,"cut",(0,0,q+70),"Z",8,25)
    n="Tool holder"; q=z[4]; m.cyl(n,"new",(0,0,q+72),"Z",26,20.5); m.c("solid.cone",radius=13,top_radius=3,height=8,base=[0,0,q+92],axis="Z",**m.op("join",n)); half(m,n,q+82,False)
    m.cyl(n,"cut",[-AX[0],0,q+82-AX[2]],AX,14.6,4.6).cyl(n,"cut",(0,0,q+70),"Z",8,24).cyl(n,"cut",(0,0,q+90),"Z",2.2,15)
    m.color("#5a6570","Arm base","Lower wedge").color("#8fa3b5","Sleeve").color("#5b8fc7","Telescoping tube").color("#c77d3b","Tool holder"); return m
def label():
    m=B(); m.box("Label","new",(0,0,0),(110,22,3))
    for y,t in((12.5,"MOLECULAR ASSEMBLER"),(4,"Theoretical design - not a working device")):
        m.n+=1; k=f"Text {m.n}"; m.c("sketch.create",plane="XY",offset=3,name=k).c("sketch.text",text=t,at=[4,y],height=5.5 if y>9 else 3.6).c("sketch.finish"); m.c("solid.extrude",sketch=k,distance=.8,**m.op("join","Label"))
    return m
if __name__=="__main__":
    ok=True; D=ROOT/"assembler"
    for n,m in [(n,tool(n,f)) for n,f in(("habst",habst),("hdon",hdon),("dimer",dimer))]+[("arm",arm()),("arm_exploded",arm(22)),("label",label())]:
        o,_=check(m,n,D/(n+".sc")); ok&=o
        if n!="arm_exploded":
            run([{"command":"file.export_stl","params":{"path":str(D/((b.lower().replace(" ","_") if n=="arm" else n)+".stl")),"bodies":[b],"quality":"fine"}} for b in m.bodies],n+"_stl",D/(n+".sc"))
    sys.exit(not ok)
