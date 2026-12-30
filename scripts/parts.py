"""Every STM part. g = tip-to-sample gap. Tapped holes are drawn at tap-drill size: M2 1.6, M3 2.5."""
from cad import B
AL,FR,BR,DK="#aeb4ba","#2e7d4f","#d9b24c","#4a5057"
CY,CZ=17.5,18.0
def base(b):
    n="Base"; b.box(n,"new",(-24,-22.5,0),(28,22.5,6)).box(n,"join",(8,-5,6),(26,5,8)).box(n,"join",(22,5.7,6),(26,8.7,15))
    b.box(n,"join",(28,-6,0),(30.4,6,6)).box(n,"join",(28.9,-4,6),(30.4,4,14.5))   # end stop: the slider has none of its own. Table meets it at gap 7.8, stroke ends at 8.0
    b.slot(n,17.1,0,6,2.4,-1,9).slot(n,17.1,0,7,4.6,-1,6)
    for x in(-19.5,-12.5):
        for y in(-CY,CY): b.cyl(n,"cut",(x,y,-1),"Z",3.4,8).cyl(n,"cut",(x,y,-1),"Z",6.5,4.3)
    for x,y in((8,-14.5),(18,-14.5),(24,-19)): b.cyl(n,"cut",(x,y,1),"Z",1.6,6)
    return b.color(AL,n)
def block(b):
    n="Scanner block"; b.box(n,"new",(-22,-20,6),(-9.6,20,31.5)).box(n,"cut",(-23,-15,9.5),(-13,15,28.5))
    b.c("solid.fillet",edges=[[-17.5,y,z] for y in(-15,15) for z in(9.5,28.5)],radius=2,name="Mill corners")
    b.cyl(n,"cut",(-14,0,CZ),"X",11,5).cyl(n,"cut",(-14,0,26.5),"X",2,5)
    for y in(-12,12):
        for z in(12.5,25.5): b.cyl(n,"join",(-16,y,z),"X",4.5,3.2).cyl(n,"cut",(-17,y,z),"X",1.6,6)
    for y in(-9,9):
        for z in(9.5,26.5): b.cyl(n,"cut",(-14,y,z),"X",1.6,5)
    for y in(-CY,CY):
        for z in(17,28): b.cyl(n,"cut",(-23,y,z),"X",1.6,7)
        for x in(-19.5,-12.5): b.cyl(n,"cut",(x,y,5),"Z",2.5,8)
    return b.color("#8fa3b5",n)
def lid(b):
    n="Preamp lid"; b.box(n,"new",(-24,-20,6),(-22,20,31.5)).box(n,"cut",(-25,-5,10.5),(-21,5,14.5))
    for y in(-CY,CY):
        for z in(17,28): b.cyl(n,"cut",(-25,y,z),"X",2.4,4)
    return b.color("#7c8fa1",n)
def carrier(b):
    n="Scanner carrier"; b.box(n,"new",(-9.6,-11,7),(-6.6,11,29)).cyl(n,"cut",(-10,0,CZ),"X",10.5,5).cyl(n,"cut",(-6.9,0,CZ),"X",12.3,1).cyl(n,"cut",(-10,0,26.5),"X",2,5)
    for y in(-9,9):
        for z in(9.5,26.5): b.cyl(n,"cut",(-10,y,z),"X",2.4,5)
    return b.color("#9db0c0",n)
def table(b,g=1):
    n="Sample table"; x=g+6.1
    b.box(n,"new",(x,-5,12),(x+15,5,15)).box(n,"join",(x,-5,12),(x+2.7,5,28))
    b.slot(n,x+7.5,0,3.7,2.4,11,16)
    b.box(n,"cut",(x+2.7,-2.2,14),(x+12.3,2.2,16))
    return b.color("#5b8fc7",n)
def bought(b,g=1):
    b.box("Preamp board","new",(-17,-14,10.5),(-16,14,27.5)).color(FR,"Preamp board")
    for y in(-12,12):
        for z in(12.5,25.5): b.cyl("Preamp board","cut",(-18,y,z),"X",2.2,3)
    b.cyl("Piezo brass","new",(-6.9,0,CZ),"X",12,.1).cyl("Piezo ceramic","new",(-7.02,0,CZ),"X",9,.12)
    b.cyl("Tip washer","new",(-6.8,0,CZ),"X",5,.8)
    b.cyl("Tip socket","new",(-6,0,CZ),"X",1.7,4).cyl("Tip socket","cut",(-5,0,CZ),"X",.35,4)
    b.cyl("Tip wire","new",(-5,0,CZ),"X",.3,5)
    b.color(BR,"Piezo brass","Tip socket").color("#e8e4d8","Piezo ceramic").color(FR,"Tip washer").color("#c0392b","Tip wire")
    b.box("HOPG","new",(g,-5,13),(g+.5,5,23)).box("Sample magnet","new",(g+.5,-5,13),(g+2.5,5,23)).box("Table magnet","new",(g+2.5,-5,13),(g+4.5,5,23))
    b.box("Bias pad","new",(g+4.5,-5,12.5),(g+6.1,5,28))
    b.color("#222222","HOPG").color("#b0b7c0","Sample magnet","Table magnet").color(FR,"Bias pad")
    b.box("Slider bed","new",(9.6,-3.5,8),(24.6,3.5,10)).box("Slider carriage","new",(g+6.1,-3.5,10),(g+21.1,3.5,12))
    b.box("Drive strip","new",(g+6.1,5,12.25),(g+21.1,5.5,14.75)).cyl("Drive magnet","new",(15.5,5.5,13.5),"Y",3,2)
    b.box("Piezo stack","new",(17,5.775,12.675),(22,7.425,14.325))
    b.color("#c77d3b","Slider bed","Slider carriage").color("#d5d8da","Drive strip","Drive magnet").color(BR,"Piezo stack")
    b.box("Terminal board","new",(6,-20,8),(20,-9,9.6)).color(FR,"Terminal board")
    for x in(8,18): b.cyl("Terminal board","cut",(x,-14.5,7),"Z",2.2,4)
def cover(b):
    n="Dust cover"; b.box(n,"new",(-30,-32.5,0),(34,32.5,55)).box(n,"cut",(-27,-29.5,-1),(31,29.5,52)).box(n,"cut",(-31,-7,-1),(-26,7,5))
    return b.color("#9ec9e8",n,opacity=.25)
def isolation(b):
    n="Shield box"; b.box(n,"new",(-58,-60,0),(62,60,90)).box(n,"cut",(-56,-58,-1),(60,58,88)).box(n,"cut",(-59,-8,-1),(-55,8,6)).color("#b8b8b8",n,opacity=.2)
    names=[]
    for i in range(3):
        z=-45+15*i
        for X in(-80,80):
            for Y in(-80,80): k=f"Viton {i+1} {X} {Y}"; b.cyl(k,"new",(X,Y,z),"Z",10,5); names.append(k)
        b.box(f"Plate {i+1}","new",(-100,-100,z+5),(100,100,z+15)); b.color(AL,f"Plate {i+1}")
    b.color("#1d1d1d",*names)
    b.box("Stone","new",(-120,-120,-105),(120,120,-45)).color("#77716a","Stone")
    b.box("Tray","new",(-150,-150,-117),(150,150,-105)).color("#b48a5a","Tray")
    f=[]
    for sx in(-1,1):
        for sy in(-1,1):
            t=f"{sx} {sy}"
            b.cyl(f"Eyebolt {t}","new",(sx*135,sy*135,-105),"Z",6,25).cyl(f"Spring {t}","new",(sx*135,sy*135,-80),"Z",16,283).cyl(f"Hook {t}","new",(sx*135,sy*135,203),"Z",4,7)
            b.color("#c9a227",f"Spring {t}")
            k=f"Post {t}"; b.box(k,"new",(sx*215-15,sy*215-15,-145),(sx*215+15,sy*215+15,240)); f.append(k)
    for z in(-145,210):
        for q in(-1,1):
            k=f"Rail X {z} {q}"; b.box(k,"new",(-200,q*215-15,z),(200,q*215+15,z+30)); f.append(k)
            k=f"Rail Y {z} {q}"; b.box(k,"new",(q*215-15,-200,z),(q*215+15,200,z+30)); f.append(k)
    for q in(-1,1): k=f"Crossbar {q}"; b.box(k,"new",(-200,q*135-15,210),(200,q*135+15,240)); f.append(k)
    b.color(DK,*f)
def spacer(b):
    b.cyl("Terminal spacer","new",(0,0,0),"Z",5,2).cyl("Terminal spacer","cut",(0,0,-1),"Z",2.3,4)
def jig_cut(b):
    """Holds the bare disc ceramic side up; run a blade along the two 0.6 mm slots of the lid."""
    n="Cutting jig body"; b.box(n,"new",(-15,-15,0),(15,15,6)).cyl(n,"cut",(0,0,5.78),"Z",12.2,2).cyl(n,"cut",(0,0,-1),"Z",4,9)
    for q in(-1,1): b.cyl(n,"join",(q*11.5,q*11.5,5.5),"Z",3,3.5)
    n="Cutting jig lid"; b.box(n,"new",(25,-15,0),(55,15,3))
    for q in(-1,1): b.cyl(n,"cut",(40+q*11.5,q*11.5,-1),"Z",3.3,5)
    b.box(n,"cut",(34.8,-.3,-1),(45.2,.3,4)).box(n,"cut",(39.7,-5.2,-1),(40.3,5.2,4))
def jig_glue(b):
    """Centres the 5 mm washer on the 12 mm disc while the glue sets."""
    n="Glue jig"; b.cyl(n,"new",(0,0,0),"Z",18,5).cyl(n,"cut",(0,0,-1),"Z",5.15,8).cyl(n,"cut",(0,0,4.6),"Z",12.25,2).box(n,"cut",(-1,5,4),(1,10,6))
MACHINED={"base":base,"scanner_block":block,"preamp_lid":lid,"scanner_carrier":carrier,"sample_table":table}
PRINTED={"dust_cover":cover,"terminal_spacer":spacer,"cutting_jig":jig_cut,"glue_jig":jig_glue}
