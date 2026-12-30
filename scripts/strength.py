"""Hand calculations: frame, catch blocks, and what happens when one or all springs let go. Calculated, not tested."""
import numpy as np
g=9.81; m=.24*.24*.06*2700+.3*.3*.012*700+3*.2*.2*.01*2700+.5; k=408.; a=.135; W=m*g
print(f"hung mass {m:.1f} kg, each spring carries {W/4:.0f} N, stretch {W/4/k*1e3:.0f} mm")
# crossbar: 30x30 slot-8 light profile, I = 2.7 cm4, Z = 1.8 cm3 (typical catalog values), aluminium 6063-T5, yield about 145 MPa
E,I,Z,Y=70e9,2.7e-8,1.8e-6,145e6; L,c=.4,.065
for n,P in(("still",W/4),("one crossbar takes all, 3x shock",W/2*3)):
    print(f"crossbar, {n}: stress {P*c/Z/1e6:.2f} MPa of {Y/1e6:.0f}, sag {P*c*(3*L*L-4*c*c)/24/E/I*1e6:.0f} um")
clamp=8/(.2*.006); print(f"corner bracket joint: end load {W/4:.0f} N ({W/2*3:.0f} N in that shock); one M6 at 8 N m grips about {.15*clamp:.0f} N by friction at 0.15")
# catch: 4 blocks, 5 mm gap, rubber pads
gap=.005
def pads(A,t,Er=4e6): return Er*A/t
def sim(alive,pad_k,XY,zeta=.02,zpad=.15,T=3.,dt=2e-5):
    """Rigid tray and stone, 3 freedoms: height z and two tilts. Springs pull up, pads push up only."""
    S=np.array([[x,y] for x in(-a,a) for y in(-a,a)]); on=np.array(alive,float); J=m*(.27**2+.12**2)/12
    q=np.zeros(3);v=np.zeros(3);M=np.array([m,J,J]);F0=W/4;cs=2*zeta*np.sqrt(k*m/4);cp=2*zpad*np.sqrt(pad_k*m/4);r=dict(drop=0,pad=0,spring=0,tilt=0)
    B=lambda P:np.c_[np.ones(len(P)),P]
    Bs,Bp=B(S),B(XY)
    for i in range(int(T/dt)):
        zs,vs=Bs@q,Bs@v; fs=on*np.maximum(0,F0-k*zs-cs*vs); zp,vp=Bp@q,Bp@v; pen=-(zp+gap); fp=np.where(pen>0,np.maximum(0,pad_k*pen-cp*vp),0)
        f=Bs.T@fs+Bp.T@fp-np.array([W,0,0]); v=v+f/M*dt; q=q+v*dt
        r["drop"]=max(r["drop"],-(Bs@q).min()*1e3);r["pad"]=max(r["pad"],fp.max());r["spring"]=max(r["spring"],(F0/k-(Bs@q)[on>0].min())*1e3 if on.any() else 0);r["tilt"]=max(r["tilt"],np.degrees(np.hypot(q[1],q[2])))
    r["rest pad"]=fp.max();r["rest tilt"]=np.degrees(np.hypot(q[1],q[2]));return {n:round(float(x),2) for n,x in r.items()}
if __name__=="__main__":
    import json,pathlib
    J=json.loads((pathlib.Path(__file__).resolve().parent.parent/"claude3d/parts.json").read_text(encoding="utf8")); XY=np.array([p["origin"][:2] for q in J["parts"] if q["name"]=="catch_pads" for p in q["positions"]])/1e3
    print("pads at mm",(XY*1e3).tolist()); A=.046*.046; K=pads(A,.005); print(f"pad stiffness {K/1e3:.0f} N/mm (46 x 46 x 5 rubber, 4 MPa)")
    print("all four hold    ",sim([1,1,1,1],K,XY,T=.5)); one=sim([0,1,1,1],K,XY); print("one lets go      ",one); al=sim([0,0,0,0],K,XY); print("all four let go  ",al)
    print("one lets go, NO blocks",sim([0,1,1,1],K,np.array([[9.,9.]])*0+XY*1,T=0.0) if 0 else f"two corners carry it all: stretch would double to {W/2/k*1e3:.0f} mm, past the 120 mm rating")
    P=max(one["pad"],al["pad"]); print(f"worst pad load {P:.0f} N: {P/A/1e6:.2f} MPa on rubber and plywood (plywood takes about 5 MPa across the face)")
    print("energy in one stretched spring",round(.5*k*(W/4/k)**2,2),"J: enough to hurt an eye")
