"""The two STM circuit boards."""
import sys
from pcb import Board
def carrier():
    b=Board("carrier",160,88,[(6,6,3.4),(154,6,3.4),(6,82,3.4),(154,82,3.4)],1.6); b.keep=3.4; b.th=1.0; P,N,V3,V5,G="+15V","-15V","+3V3","+5V","GND"
    R=lambda r,x,y,rot,v,a,c,d="",fp="0805": b.add(r,fp,x,y,rot,v,[a,c],d)
    # controller: pins 22 (front) to 1 (back); rows 22.86 apart, pin 22 is 8.00 mm from the USB edge (Espressif drawing)
    gpio=[V3,V3,None,"CS_X","CS_Y","CS_Z","CS_BIAS","CS_SLD","STOP"]+[None]*6+["CS_ADC","MOSI_E","SCK_E","MISO",None,None,G]
    b.add("J1","HDR22",27.32,61.34,270,"ESP32-S3-DevKitC-1 left row",gpio,"22-way 2.54 mm socket"); b.add("J2","HDR22",50.18,61.34,270,"ESP32-S3-DevKitC-1 right row",{"1":G,"21":G,"22":G},"22-way 2.54 mm socket")
    R("R1",33,18.2,0,"33R","SCK_E","SCK","1%");R("R2",33,21,0,"33R","MOSI_E","MOSI","1%")
    # DACs: digital pins to the front, analog to the back
    for k,(n,x) in enumerate((("BIAS",66),("X",82),("Y",98),("Z",114),("SLD",130))):
        u=f"U{k+1}"; b.add(u,"TSSOP16",x,25,270,"AD5761RBRUZ",{"2":V3,"3":V3,"4":f"REF_{n}","5":G,"6":N,"7":f"DAC_{n}","8":P,"11":G,"12":"MOSI","13":f"CS_{n}","14":"SCK","15":V3,"16":G},f"{n} output, internal reference")
        c=50+k*5
        R(f"C{c}",x-4.2,31,90,"100n 50V",P,G,"X7R");R(f"C{c+1}",x-.9,31.2,90,"100n 50V",N,G,"X7R");R(f"C{c+2}",x+2.4,31.2,90,"10n 50V",f"REF_{n}",G,"C0G or X7R")
        R(f"C{c+3}",x+4.4,18.5,90,"100n 50V",V3,G,"X7R");R(f"R{10+k}",x-2.5,16.5,0,"10k",V3,f"CS_{n}","1%")
    # ADC
    b.add("U6","TSSOP16",31,76,0,"ADS8685IPWR",{"1":G,"2":V5,"3":G,"4":"REFIO","5":G,"6":"REFCAP","7":"AIN","8":G,"9":"RST_ADC","10":"MOSI","11":"CS_ADC","12":"SCK","13":"MISO_A","16":V3},"tunnel current, +-2.56 V")
    R("C1",24.2,81.5,0,"1u 25V",G,V5,"X7R");R("C2",20.6,81.5,180,"10u 10V",V5,G,"X5R") ; R("C3",24.2,78.6,0,"4.7u 10V",G,"REFIO","X5R");R("C4",24.2,75.6,0,"1u 25V",G,"REFCAP","X7R");R("C5",20.4,75.6,180,"10u 10V","REFCAP",G,"X5R")
    R("C6",24.2,72.6,0,"4.7n 50V C0G",G,"AIN","low-pass with R3");R("R3",20,71,0,"1k","SIG","AIN","0.1%")
    R("C7",38,80,0,"1u 25V",V3,G,"X7R");R("C8",38,77.6,0,"10u 10V",V3,G,"X5R");R("R4",38,75.2,180,"33R","MISO","MISO_A","1%");R("R5",42,71,0,"10k",V3,"CS_ADC","1%");R("R6",38,71,180,"10k",V3,"RST_ADC","1%")
    b.add("U7","SOIC8",50,75,0,"MC78L05ABDG",{"1":V5,"2":G,"3":G,"6":G,"7":G,"8":P},"5 V, 100 mA linear regulator, SOIC-8");R("C30",57,77,90,"1u 25V",P,G,"X7R");R("C31",45,79,0,"10u 10V",G,V5,"X5R")
    # X and Y inverters
    b.add("U8","SOIC14",78,49,0,"OPA4277UA",{"1":"X_INV","2":"XN","3":G,"4":P,"5":G,"6":"YN","7":"Y_INV","8":"SP1","9":"SP1","10":G,"11":N,"12":G,"13":"SP2","14":"SP2"},"X and Y inverters, two spare")
    T="0.1%, 25 ppm"
    R("R20",70,54.5,0,"10k 0.1%","DAC_X","XN",T);R("R21",70,52.3,0,"10k 0.1%","X_INV","XN",T);R("C32",70,49,0,"100n 50V",G,P,"X7R");R("R22",70,46,0,"10k 0.1%","DAC_Y","YN",T);R("R23",70,43.8,0,"10k 0.1%","Y_INV","YN",T);R("C33",86,49,0,"100n 50V",N,G,"X7R")
    # four mixers
    b.add("U9","SOIC14",106,60,0,"OPA4277UA",{"1":"Q1","2":"S1","3":G,"4":P,"5":G,"6":"S2","7":"Q2","8":"Q3","9":"S3","10":G,"11":N,"12":G,"13":"S4","14":"Q4"},"four mixers")
    for k,(q,s,xb,sg,y0) in enumerate(((1,"S1","DAC_X",-1,1),(2,"S2","X_INV",-1,-1),(3,"S3","DAC_Y",1,-1),(4,"S4","Y_INV",1,1))):
        xi,xo=106+sg*8.6,106+sg*13; r0=0 if sg<0 else 180; ya,yb=(66.6,64.2) if y0>0 else (53.4,55.8); f=24+k*3
        R(f"R{f}",xo,ya,r0,"10k 0.1%","DAC_Z",s,T);R(f"R{f+1}",xo,yb,r0,"10k 0.1%",xb,s,T);R(f"R{f+2}",xi,ya,r0,"10k 0.1%",f"Q{q}",s,T);R(f"C{34+k}",xi,yb,r0,"3.3n 50V C0G",f"Q{q}",s,"5%")
    R("C38",97.4,60,0,"100n 50V",G,P,"X7R");R("C39",114.6,60,0,"100n 50V",N,G,"X7R")
    for k in range(4): R(f"R{36+k}",68+k*4.2,74,90,"100R",f"Q{k+1}",f"QUAD{k+1}","1%")
    # slider buffer
    b.add("U10","SOIC8",136,48,0,"BUF634AIDR",{"3":"DAC_SLD","4":N,"7":P,"6":"SLD_B"},"slider driver; BW pin left open: low-current mode")
    R("C40",128.5,45.5,0,"100n 50V",G,N,"X7R");R("C41",128,42.6,0,"10u 25V",G,N,"X5R","1206");R("C42",143.5,49.5,0,"100n 50V",P,G,"X7R");R("C43",144,52.4,0,"10u 25V",P,G,"X5R","1206");R("R40",144,45.5,0,"10R 1/4W","SLD_B","SLD_OUT","1%, 1206","1206")
    # bias output
    R("R41",43,83.5,180,"1k","BIAS_OUT","DAC_BIAS","1%");R("C44",43,81.2,180,"10n 50V","BIAS_OUT",G,"C0G")
    # supply entry: resettable fuse, then diode against a reversed plug
    b.add("J3","TERM3",134,82.5,0,"screw terminal 5.08",["P_IN",G,"N_IN"],"+15 V, 0 V, -15 V in")
    b.add("F1","1812",129,74,90,"0.2 A hold, 30 V",["P_IN","P_F"],"resettable fuse");b.add("F2","1812",146,74,90,"0.2 A hold, 30 V",["N_IN","N_F"],"resettable fuse")
    F1=b.parts[-2];b.add("D1","SMA",129,64.5,90,"SS14",[P,"P_F"],"pin 1 = cathode band");b.add("D2","SMA",146,64.5,90,"SS14",["N_F",N],"pin 1 = cathode band")
    R("C45",134.5,63,90,"10u 25V",P,G,"X5R","1206");R("C46",139,63,90,"10u 25V",N,G,"X5R","1206")
    # wires to the panel
    b.add("J4","HDR2",13,84,0,"pins to BNC 1",["SIG",G],"tunnel signal in");b.add("J5","HDR2",34.5,85.8,0,"pins to BNC 2",["BIAS_OUT",G],"bias out")
    b.add("J6","HDR9",64,83,0,"pins to 9-way D",["QUAD1","QUAD2","QUAD3","QUAD4",G,"SLD_OUT",G,G,G],"scanner and slider")
    b.add("J7","HDR3",108.5,83,0,"pins to preamp socket",[P,G,N],"preamp power");b.add("J8","HDR2",134.7,3.5,0,"pins to STOP",["STOP",G],"");b.add("J9","HDR1",124,83,0,"chassis tag",[G],"to the box's ground stud")
    R("R42",128,8,0,"10k",V3,"STOP","1%");R("C47",128,5.5,0,"100n 50V","STOP",G,"X7R")
    for t,x,y,h,j in(("STM DRIVE V1",38.7,3,2,1),("LOW VOLTAGE ONLY",80,4.2,1.8,1),("USB",38.7,.6,1.2,1),("SIG",14.3,86.2,1.1,1),("BIAS",35.8,83.2,1,1),("+X",64,80.4,1,1),("-X",66.54,80.4,1,1),("+Y",69.08,80.4,1,1),("-Y",71.62,80.4,1,1),("0V",74.16,80.4,1,1),("SLD",76.8,80.4,1,1),("0V",81.8,80.4,1,1),
        ("+15",108.2,80.4,1,1),("0V",111.1,80.4,1,1),("-15",114,80.4,1,1),("+15V",134,77.2,1.1,1),("0V",139.1,77.2,1.1,1),("-15V",144.2,79.2,1,1),("STOP",136,.8,1.2,1),("BOX",124,80.6,1,1)): b.text.append((t,x,y,h,j))
    b.check_place(); b.route(lambda n:.4 if n in(P,N,V3,V5,"P_IN","P_F","N_IN","N_F","SLD_B","SLD_OUT") else .3 if n=="GND" else .2); b.gerber(); return b
def preamp():
    """Seen from the lid side. u = 14 - y, v = z - 10.5 in the microscope's own axes."""
    b=Board("preamp",28,17,[(2,2,2.2),(26,2,2.2),(2,15,2.2),(26,15,2.2)],1.0,pour=(0,1,2)); b.keep=2.35; b.th=.8; P,N,G="+V","-V","GND"
    R=lambda r,x,y,rot,v,a,c,d="",fp="0805": b.add(r,fp,x,y,rot,v,[a,c],d)
    b.add("U1","SOIC8",12.6,9.3,270,"OPA828ID",{"2":"IN","3":G,"4":N,"6":"OUT","7":P},"or OPA627AU, same pins")
    b.add("J1","WIRE",14.6,15.4,0,"tip wire",["IN"],"wire from the tip, under 30 mm")
    R("R1",18.6,10,90,"100M 1%","OUT","IN","1206, thick film, low noise","1206")
    R("C1",8,14.5,0,"100n 50V",G,N,"X7R");R("C2",7.2,8.6,90,"10u 25V",G,N,"X5R","1206");R("R2",4.6,8.6,90,"10R","-15V",N,"1%")
    R("C3",21.9,6.8,90,"100n 50V",P,G,"X7R");R("C4",24.4,8.6,90,"10u 25V",P,G,"X5R","1206");R("R3",21,14.6,0,"10R","+15V",P,"1%");R("R4",15.5,4.7,0,"100R","OUT","SIG","1%")
    for i,(n,t) in enumerate((("-15V","-15"),(G,"0V"),("+15V","+15"),("SIG","SIG"),(G,"0V"))): b.add(f"W{i+1}","WIRE",8.92+i*2.54,2.2,0,f"wire {t}",[n],"to the 4-pin plug" if i<3 else "to the signal coax",label=False)
    [b.text.append((t,8.92+i*2.54,.42,.75,1)) for i,t in enumerate(("-15","0V","+15","SIG","0V"))]; b.top={"IN"}; b.stitch=[(16.2,7.1)]; b.cut=[(13.9,6.2,.7,1.2)]
    b.check_place(); b.route(lambda n:.2 if n in("IN","SIG","OUT") else .3); b.gerber(); return b
if __name__=="__main__":
    for n in sys.argv[1:] or("preamp","carrier"): globals()[n]()
