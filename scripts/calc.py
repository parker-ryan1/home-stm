"""Engineering estimates for the STM. Every result is a calculation, not a measurement."""
import math as m
out=[]
def p(k,v,u,how): out.append((k,v,u,how)); print(f"{k:46s} {v:>10} {u:8s} {how}")
f=lambda x,n=3: f"{x:.{n}g}"
# scanner disc 7BB-12-9: brass 12 mm, ceramic 9 mm, 0.22 mm total (supplier listings); 0.10/0.12 split
tb,tp=0.10e-3,0.12e-3; Eb,Ep,nu=100e9,63e9,0.33; d31=-180e-12; a,b=4.5e-3,5.25e-3; L=6.8e-3
Qb,Qp=Eb/(1-nu**2),Ep/(1-nu**2)
zn=(Qb*tb*tb/2+Qp*tp*(tb+tp/2))/(Qb*tb+Qp*tp)
D1=Qb*(tb**3/12+tb*(tb/2-zn)**2)+Qp*(tp**3/12+tp*(tb+tp/2-zn)**2); D2=Qb*tb**3/12
Mp=Ep/(1-nu)*abs(d31)/tp*tp*(tb+tp/2-zn)            # piezo moment per volt
# inner disc: M=D1(1+nu)k-Mp ; ring: w'=A r+B/r
def disc(clamped):
    # unknowns k,A,B : k a=A a+B/a ; D1(1+nu)k-Mp=D2((1+nu)A-(1-nu)B/a^2); edge
    import numpy as np
    e=[0,b,1/b] if clamped else [0,(1+nu),-(1-nu)/b**2]
    k,A,B=np.linalg.solve([[a,-a,-1/a],[D1*(1+nu),-D2*(1+nu),D2*(1-nu)/a**2],e],[0,Mp,0])
    return k*a*a/2+A*(b*b-a*a)/2+B*m.log(b/a), k*a
zc,_=disc(True); zs,_=disc(False)
p("Z sensitivity, edge glued rigid",f(zc*1e9),"nm/V","plate theory, lower bound")
p("Z sensitivity, edge free to tilt",f(zs*1e9),"nm/V","plate theory, upper bound")
xy=5.0/0.1525; p("XY sensitivity",f(xy),"nm/V","from Open STM Fig 15, reading its 50x50 as angstrom")
p("Z range at +-10 V",f"{zc*2e10/1e3:.2f}-{zs*2e10/1e3:.2f}","um","sensitivity x 20 V")
p("XY range at +-10 V",f(xy*20/1e3),"um","sensitivity x 20 V")
p("Z step, 16-bit DAC",f"{zc*1e9*20/65536*1e3:.1f}-{zs*1e9*20/65536*1e3:.1f}","pm","before 4-bit dithering")
p("XY step, 16-bit DAC",f(xy*20/65536*1e3),"pm","graphite lattice is 246 pm")
k=16*m.pi*D1/b**2; mt=0.12e-3+0.2*0.142e-3
p("Scanner resonance",f(m.sqrt(k/mt)/2/m.pi/1e3),"kHz","clamped plate, 0.12 g tip assembly assumed")
r=.15e-3
for nm,E,rho in (("Pt",168e9,21450),("W",411e9,19300)): p(f"Tip wire resonance, 2 mm {nm}",f(0.5596*m.sqrt(E/rho)*(r/2)/(2e-3)**2/1e3),"kHz","cantilever")
R=100e6; p("Preamp gain",f(R*1e-9),"V/nA","100 Mohm"); p("Resistor noise in 1 kHz",f(m.sqrt(4*1.38e-23*295/R*1e3)*1e12),"pA rms","thermal")
p("ADC step",f(5.12/65536/R*1e12),"pA","+-2.56 V range"); p("Preamp bandwidth",f(1/(2*m.pi*R*.2e-12)/1e3),"kHz","0.2 pF stray assumed")
M=.24*.24*.06*2700+.3*.3*.012*700+3*.2*.2*.01*2700+.5; K=4*408
p("Hung mass",f(M),"kg",""); p("Spring stretch",f(M*9.81/K*1e3),"mm","4 x 408 N/m"); fs=m.sqrt(K/M)/2/m.pi; p("Bounce frequency",f(fs),"Hz","")
p("Passes at 20 Hz",f((fs/20)**2*100,2),"%","ideal, light damping")
al,fr,st=23.6e-6,14e-6,11e-6
base=al*(17.1+9.6); tip=al*3+19e-6*.2+fr*.8+17e-6*4+9e-6*2; samp=fr*1.6+12e-6*4.5+al*3+al*7.5
p("Base expansion between tip and sample",f(base*1e6),"nm/K","aluminum, 26.7 mm")
p("Same, tip and sample sides (opposing)",f((tip+samp)*1e6),"nm/K","typical expansion values for each material")
p("Net tip-gap drift",f(abs(base-tip-samp)*1e6,2),"nm/K","difference of the two; could be off by 2x")
s=1e-3*5e-3*15/120*1e6
p("Approach step",f"{s*.5:.2f}-{s:.2f}","um","0.1% strain at 120 V assumed, 15 V swing")
p("1 mm approach",f(1e3/(s*.7)),"steps","")
open(__file__.replace("calc.py","out/calc.csv"),"w",encoding="utf8").write("result,value,unit,basis\n"+"\n".join(f'"{a}","{b}","{c}","{d}"' for a,b,c,d in out))
