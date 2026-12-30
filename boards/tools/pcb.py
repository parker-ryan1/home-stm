"""Small circuit board maker: parts and nets in, Gerber, drill, parts list and placement out. Units mm, origin at the lower left."""
import math, pathlib, subprocess, csv, json, zipfile
HERE=pathlib.Path(__file__).resolve().parent; OUT=HERE.parent
VIA,VDR,CL=.6,.3,.17
def two(dx,w,h): return [("1",-dx,0,w,h,0),("2",dx,0,w,h,0)]
def dual(n,e,x,w,h):
    m=n//2; return [(str(i+1),-x,(m-1)*e/2-i*e,w,h,0) for i in range(m)]+[(str(m+i+1),x,-(m-1)*e/2+i*e,w,h,0) for i in range(m)]
def row(n,p,pad,dr): return [(str(i+1),i*p,0,pad,pad,dr) for i in range(n)]
# name: (pads [pin,x,y,w,h,drill], body half-size incl. margin [x0,y0,x1,y1], height)
FP={"0805":(two(.95,1.0,1.3),(-1.6,-.8,1.6,.8),1.3),"1206":(two(1.5,1.15,1.7),(-2.2,-1,2.2,1),1.8),"1812":(two(2.6,1.8,3.4),(-3.6,-1.8,3.6,1.8),1.4),
 "SMA":(two(2.05,2.2,1.7),(-3.3,-1.45,3.3,1.45),2.4),"TSSOP16":(dual(16,.65,2.9,1.45,.4),(-3.75,-2.65,3.75,2.65),1.2),"SOIC8":(dual(8,1.27,2.7,1.55,.6),(-3.6,-2.6,3.6,2.6),1.75),"SOIC14":(dual(14,1.27,2.7,1.55,.6),(-3.6,-4.5,3.6,4.5),1.75)}
for n in(1,2,3,5,9,22): FP[f"HDR{n}"]=(row(n,2.54,1.7,1.0),(-1.27,-1.27,2.54*(n-1)+1.27,1.27),8.5)
FP["TERM3"]=(row(3,5.08,2.4,1.3),(-2.6,-4,12.8,4),10); FP["WIRE"]=(row(1,1,1.6,.8),(-.8,-.8,.8,.8),.5)
FONT={"A":"04 24 46 40|02 42".replace(" 24 "," 26 "),"B":"00 06 36 45 44 33 03|33 42 41 30 00","C":"45 36 16 05 01 10 30 41","D":"00 06 26 44 42 20 00","E":"46 06 00 40|03 33","F":"46 06 00|03 33","G":"45 36 16 05 01 10 30 41 43 23","H":"00 06|40 46|03 43","I":"10 30|20 26|16 36","J":"46 41 30 10 01","K":"00 06|46 03 40","L":"06 00 40","M":"00 06 23 46 40","N":"00 06 40 46","O":"10 01 05 16 36 45 41 30 10","P":"00 06 36 45 44 33 03","Q":"10 01 05 16 36 45 41 30 10|22 40","R":"00 06 36 45 44 33 03|23 40","S":"45 36 16 05 04 13 33 42 41 30 10 01","T":"20 26|06 46","U":"06 01 10 30 41 46","V":"06 20 46","W":"06 10 23 30 46","X":"00 46|06 40","Y":"06 23 46|23 20","Z":"06 46 00 40",
"0":"10 01 05 16 36 45 41 30 10|01 45","1":"15 26 20|10 30","2":"05 16 36 45 44 00 40","3":"05 16 36 45 44 33 13|33 42 41 30 10 01","4":"30 36 02 42","5":"46 06 04 34 43 41 30 10 01","6":"45 36 16 05 01 10 30 41 42 33 03","7":"06 46 10","8":"13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33","9":"43 13 04 05 16 36 45 41 30 10 01","+":"21 25|03 43","-":"03 43",".":"20 21","/":"00 46"," ":""}
FONT["A"]="00 04 26 44 40|02 42"
def strokes(t,x,y,h,just=0):
    k=h/6; adv=5.6*k; x-=just*(len(t)*adv-1.6*k)/2; out=[]
    for c in t.upper():
        for s in FONT[c].split("|"):
            p=[(x+int(q[0])*k,y+int(q[1])*k) for q in s.split()]
            out+=list(zip(p,p[1:]))
        x+=adv
    return out
class Board:
    def __init__(b,name,w,h,holes,thick,pour=()): b.name=name;b.w=w;b.h=h;b.holes=holes;b.thick=thick;b.pour=pour;b.parts=[];b.pads=[];b.nets={};b.text=[];b.top=set();b.stitch=[];b.cut=[]
    def add(b,ref,fp,x,y,rot,value,pins,desc="",label=True):
        assert ref not in {p['ref'] for p in b.parts},'used twice: '+ref
        pads,c,ht=FP[fp]; a=math.radians(rot); co,si=round(math.cos(a)),round(math.sin(a)); R=lambda u,v:(x+u*co-v*si,y+u*si+v*co)
        k=[R(c[0],c[1]),R(c[2],c[3])]; box=(min(k[0][0],k[1][0]),min(k[0][1],k[1][1]),max(k[0][0],k[1][0]),max(k[0][1],k[1][1]))
        if isinstance(pins,(list,tuple)): pins={str(i+1):n for i,n in enumerate(pins)}
        for pin,u,v,w,h,dr in pads:
            px,py=R(u,v); w2,h2=(w,h) if co else (h,w); n=pins.get(pin) or f"NC_{ref}_{pin}"
            b.nets.setdefault(n,[]).append((ref,pin)); b.pads.append(dict(ref=ref,pin=pin,net=n,x=px,y=py,w=w2,h=h2,dr=dr))
        assert set(pins)<={p[0] for p in pads},(ref,pins)
        b.parts.append(dict(ref=ref,fp=fp,x=x,y=y,rot=rot,value=value,desc=desc,box=box,ht=ht,label=label))
    def check_place(b):
        bad=[]
        for i,p in enumerate(b.parts):
            a=p["box"]
            for q in b.parts[i+1:]:
                c=q["box"]
                if "ESP" in(p["value"]+q["value"]) and p["fp"]!="HDR22" and q["fp"]!="HDR22": continue
                if a[0]<c[2]-1e-6 and c[0]<a[2]-1e-6 and a[1]<c[3]-1e-6 and c[1]<a[3]-1e-6: bad.append((p["ref"],q["ref"]))
            for x,y,d in b.holes:
                dx=max(a[0]-x,0,x-a[2]);dy=max(a[1]-y,0,y-a[3])
                if math.hypot(dx,dy)<b.keep: bad.append((p["ref"],"hole",x,y))
            if a[0]<.2 or a[1]<.2 or a[2]>b.w-.2 or a[3]>b.h-.2: bad.append((p["ref"],"edge"))
        if bad: raise SystemExit(f"{b.name}: parts overlap {bad}")
    def route(b,width):
        names=[n for n in b.nets]; ix={n:i for i,n in enumerate(names)}
        L=[f"{b.w} {b.h} 3 {CL} {VIA/2} {len(names)+len(b.holes)} {len(b.pads)+len(b.holes)}"]
        for n in names: L.append(f"{width(n)} {int(n in b.top)} {int(n=='GND')}")
        L+=["0.2 0 0"]*len(b.holes)
        for p in b.pads: L.append(f"{ix[p['net']]} {7 if p['dr'] else 1} {p['x']:.4f} {p['y']:.4f} {p['w']/2} {p['h']/2} {int(bool(p['dr']))} {int(bool(p['dr']))}")
        for k,(x,y,d) in enumerate(b.holes): L.append(f"{len(names)+k} 7 {x} {y} {b.keep} {b.keep} 1 1")
        r=subprocess.run([str(HERE/"router.exe")],input="\n".join(L),capture_output=True,text=True); print(b.name,r.stderr.strip().replace("\n"," | "))
        if r.returncode: raise SystemExit("not fully routed: "+", ".join(names[int(l.split()[2])] for l in r.stderr.splitlines() if l.startswith("stuck")))
        b.segs=[];b.vias=[]
        for l in r.stdout.splitlines():
            f=l.split()
            if f[0]=="S": b.segs.append((names[int(f[1])],int(f[2]),*map(float,f[3:])))
            else: b.vias.append((names[int(f[1])],float(f[2]),float(f[3])))
        b.vias=sorted(set(b.vias)|{('GND',x,y) for x,y in b.stitch})
    def gerber(b):
        d=OUT/b.name; d.mkdir(exist_ok=True); g=d/"gerber"; g.mkdir(exist_ok=True)
        for f in g.glob("*"): f.unlink()
        def w(ext,func,draw):
            ap={};body=[]
            def A(k): return ap.setdefault(k,10+len(ap))
            c=lambda v:str(round(v*1e6))
            class D:
                pol=lambda s,p: body.append(f"%LP{p}*%")
                def line(s,x1,y1,x2,y2,wd): body.append(f"D{A(('C',round(wd,4)))}*\nX{c(x1)}Y{c(y1)}D02*\nX{c(x2)}Y{c(y2)}D01*")
                def dot(s,x,y,r): body.append(f"D{A(('C',round(2*r,4)))}*\nX{c(x)}Y{c(y)}D03*")
                def rect(s,x,y,rw,rh): body.append(f"D{A(('R',round(rw,4),round(rh,4)))}*\nX{c(x)}Y{c(y)}D03*")
                def area(s,p): body.append("G36*\n"+"\n".join(f"X{c(x)}Y{c(y)}D0{1 if i else 2}*" for i,(x,y) in enumerate(p+[p[0]]))+"\nG37*")
            draw(D()); a="\n".join(f"%ADD{n}{k[0]},{'X'.join(map(str,k[1:]))}*%" for k,n in ap.items())
            (g/f"{b.name}{ext}").write_text(f"%TF.GenerationSoftware,stm,pcb.py,1*%\n%TF.FileFunction,{func}*%\n%FSLAX46Y46*%\n%MOMM*%\nG01*\n{a}\n"+"\n".join(body)+"\nM02*\n",encoding="ascii")
        e=.3; full=[(e,e),(b.w-e,e),(b.w-e,b.h-e),(e,b.h-e)]
        def pad(D,p,k=0):
            if p["dr"]: D.dot(p["x"],p["y"],p["w"]/2+k)
            else: D.rect(p["x"],p["y"],p["w"]+2*k,p["h"]+2*k)
        def copper(l):   # l 0 top, 1 inner 3, 2 bottom
            def f(D):
                pp=[p for p in b.pads if p["dr"] or l==0]; ss=[s for s in b.segs if s[1]==l]
                if l in b.pour:
                    D.pol("D");D.area(full);D.pol("C");k=.3
                    for x,y,dd in b.holes: D.dot(x,y,b.keep)
                    for x,y,rw,rh in(b.cut if l==0 else []): D.rect(x,y,rw,rh)
                    for p in pp:
                        if p["net"]!="GND": pad(D,p,k)
                    for s in ss:
                        if s[0]!="GND": D.line(*s[2:6],s[6]+2*k)
                    for n,x,y in b.vias:
                        if n!="GND": D.dot(x,y,VIA/2+k)
                    D.pol("D")
                for p in pp: pad(D,p)
                for s in ss: D.line(*s[2:7])
                for n,x,y in b.vias: D.dot(x,y,VIA/2)
            return f
        def plane(D):
            D.pol("D");D.area(full);D.pol("C")
            for x,y,dd in b.holes: D.dot(x,y,b.keep)
            for p in b.pads:
                if p["dr"]: D.dot(p["x"],p["y"],p["w"]/2+.3 if p["net"]=="GND" else p["dr"]/2+.35)
            for n,x,y in b.vias:
                if n!="GND": D.dot(x,y,VDR/2+.3)
            D.pol("D")
            for p in b.pads:
                if p["dr"] and p["net"]=="GND":
                    r=p["w"]/2+.45;D.dot(p["x"],p["y"],p["w"]/2);D.line(p["x"]-r,p["y"],p["x"]+r,p["y"],.5);D.line(p["x"],p["y"]-r,p["x"],p["y"]+r,.5)
        w(".GTL","Copper,L1,Top",copper(0));w(".G2","Copper,L2,Inr",plane);w(".G3","Copper,L3,Inr",copper(1));w(".GBL","Copper,L4,Bot",copper(2))
        def mask(top):
            def f(D):
                for p in b.pads:
                    if top or p["dr"]: pad(D,p,.05)
                for x,y,dd in b.holes: D.dot(x,y,dd/2+.2)
            return f
        w(".GTS","Soldermask,Top",mask(1));w(".GBS","Soldermask,Bot",mask(0));w(".GTP","Paste,Top",lambda D:[pad(D,p) for p in b.pads if not p["dr"]])
        lines=[];h=b.th
        for t,x,y,hh,j in b.text: lines+=strokes(t,x,y,hh,j)
        def clear(x0,y0,x1,y1,own=None):
            return all(not(x0<p["x"]+p["w"]/2+.12 and x1>p["x"]-p["w"]/2-.12 and y0<p["y"]+p["h"]/2+.12 and y1>p["y"]-p["h"]/2-.12) for p in b.pads) and x0>.3 and y0>.3 and x1<b.w-.3 and y1<b.h-.3
        used=[(min(p[0]for s in strokes(t,x,y,hh,j) for p in s),y,max(p[0]for s in strokes(t,x,y,hh,j) for p in s),y+hh) for t,x,y,hh,j in b.text]; miss=[]
        for p in b.parts:
            x0,y0,x1,y1=p["box"]
            if p["label"]:
                L=len(p["ref"])*5.6*h/6;cx,cy=(x0+x1)/2,(y0+y1)/2
                for x,y in((cx-L/2,cy-h/2),(cx-L/2,y1+.15),(cx-L/2,y0-h-.15),(x1+.2,cy-h/2),(x0-L-.1,cy-h/2)):
                    if clear(x,y,x+L-1.6*h/6,y+h) and all(not(x<u[2]+.2 and x+L>u[0]-.2 and y<u[3]+.2 and y+h>u[1]-.2) for u in used): lines+=strokes(p["ref"],x,y,h);used.append((x,y,x+L,y+h));break
                else: miss.append(p["ref"])
            if p["fp"] in("TSSOP16","SOIC8","SOIC14","SMA") or p["fp"][:3] in("HDR","TER"):   # pin 1 mark, placed outside the pad
                q=next(q for q in b.pads if q["ref"]==p["ref"] and q["pin"]=="1")
                if p["fp"]!="SMA" and p["fp"][:3] not in("HDR","TER"):
                    dx=(q["x"]-p["x"]);dy=(q["y"]-p["y"]);r=.25
                    mx,my=(q["x"]+math.copysign(q["w"]/2+.45,dx),q["y"]) if q["w"]>q["h"] else (q["x"],q["y"]+math.copysign(q["h"]/2+.45,dy))
                    lines.append(((mx-.01,my),(mx+.01,my),.45))
                else:
                    s=q["w"]/2+.2; t=q["h"]/2+.2
                    lines+=[((q["x"]-s,q["y"]-t),(q["x"]+s,q["y"]-t)),((q["x"]-s,q["y"]+t),(q["x"]+s,q["y"]+t)),((q["x"]-s,q["y"]-t),(q["x"]-s,q["y"]+t)),((q["x"]+s,q["y"]-t),(q["x"]+s,q["y"]+t))]
        if miss: print("  no room for labels:",miss)
        w(".GTO","Legend,Top",lambda D:[D.line(*s[0],*s[1],s[2] if len(s)>2 else .15) for s in lines]); b.silk=lines
        w(".GKO","Profile,NP",lambda D:[D.line(x,y,u,v,.1) for (x,y),(u,v) in zip([(0,0),(b.w,0),(b.w,b.h),(0,b.h)],[(b.w,0),(b.w,b.h),(0,b.h),(0,0)])])
        def drill(ext,hs):
            T=sorted({r for _,_,r in hs}); s="M48\nMETRIC,TZ\n"+"".join(f"T{i+1}C{r:.3f}\n" for i,r in enumerate(T))+"%\nG90\nG05\n"
            for i,r in enumerate(T): s+=f"T{i+1}\n"+"".join(f"X{x:.3f}Y{y:.3f}\n" for x,y,q in hs if q==r)
            (g/f"{b.name}{ext}").write_text(s+"M30\n",encoding="ascii")
        drill("-PTH.DRL",[(p["x"],p["y"],p["dr"]) for p in b.pads if p["dr"]]+[(x,y,VDR) for n,x,y in b.vias]); drill("-NPTH.DRL",b.holes)
        with zipfile.ZipFile(d/f"{b.name}-gerbers.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in sorted(g.iterdir()): z.write(f,f.name)
        grp={}
        for p in b.parts: grp.setdefault((p["value"],p["fp"],p["desc"]),[]).append(p["ref"])
        with open(d/"parts.csv","w",newline="",encoding="utf8") as f:
            c=csv.writer(f);c.writerow(["Qty","Refs","Value","Footprint","Notes"])
            for k,r in grp.items(): c.writerow([len(r)," ".join(r),k[0],k[1],k[2]])
        with open(d/"placement.csv","w",newline="",encoding="utf8") as f:
            c=csv.writer(f);c.writerow(["Designator","Mid X","Mid Y","Layer","Rotation"]);[c.writerow([p["ref"],p["x"],p["y"],"Top",p["rot"]]) for p in b.parts if p["fp"][:3] not in("HDR","TER","WIR")]
        s=f"# {b.name}: what connects to what\n\nMade by `tools/boards.py`. Compare it with each chip's datasheet before ordering.\n\n## By part\n\n"
        for p in b.parts: s+=f"**{p['ref']}** {p['value']} ({p['fp']}){': '+p['desc'] if p['desc'] else ''}\n\n"+", ".join(f"{q['pin']} {'not connected' if q['net'].startswith('NC_') else q['net']}" for q in b.pads if q["ref"]==p["ref"])+"\n\n"
        s+="## By net\n\n| Net | Pins |\n|---|---|\n"+"".join(f"| {n} | {', '.join(r+'.'+q for r,q in v)} |\n" for n,v in b.nets.items() if not n.startswith("NC_"))
        (d/"netlist.md").write_text(s,encoding="utf8")
        (d/"board.json").write_text(json.dumps(dict(w=b.w,h=b.h,thick=b.thick,holes=b.holes,pads=b.pads,parts=b.parts,keep=b.keep)),encoding="utf8")
