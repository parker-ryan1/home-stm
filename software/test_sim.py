"""Runs the real control code against the fake microscope. Proves the software only, not the hardware."""
import time, sys, numpy as np
from stm_link import Link, flatten, spots
fails=0
def check(ok,what):
    global fails; fails+=not ok; print("PASS" if ok else "FAIL",what,flush=True)
def until(l,f,t=120):
    e=time.time()+t
    while time.time()<e:
        s=l.poll(10)
        if f(s): return s
        time.sleep(.05)
    raise TimeoutError(str(l.status))
def gap(l):
    l.log.clear(); l._w("simgap")
    while not l.log: time.sleep(.01)
    return [float(x.split("=")[1]) for x in l.log[0].split()[1:]]
l=Link("sim",5)
def refused(c,why):
    try: l.send(c); return False
    except RuntimeError as e: return why in str(e)
check(all(refused(*c) for c in(("scan","need tunneling"),("bias 9","out of range"),("bias 0","cannot be zero"),("set nan","not a number"),("size 1 2","one value"),("trip 1.5","twice"),("nonsense","unknown"),("slide 0","need"),("set 1x","extra"))),"bad commands refused")
l.send("approach"); s=until(l,lambda s:s["state"]!="approach"); mn,_=gap(l)
check(s["state"]=="hold","approach found the surface after %d steps"%s["steps"]); check(mn>.2,f"no touch during approach (closest {mn:.3f} nm)")
time.sleep(.5); v=[l.poll()["i"] for _ in range(40)]; check(abs(np.mean(v)-1)<.05,f"current held at {np.mean(v):.3f} nA (asked 1)")
for h in(0,1):
    l.send(f"height {h}"); l.send("px 128"); l.send("rate 4"); l.send("size 0.0915"); l.scan.clear(); l.send("scan"); s=until(l,lambda s:s["state"]!="scan",200); time.sleep(.3)
    im=l.image(128,0,"i" if h else "z"); w=.0915*32.8; sp=spots(im,w,3); np.save(str(__import__("pathlib").Path(__file__).resolve().parent.parent/"scripts/out")+f"/sim_{h}.npy",im)
    check(s["state"]=="hold" and np.isfinite(im).all() and s["dropped"]==0,f"full 128x128 scan, constant {'height' if h else 'current'}")
    a=sorted(x[1] for x in sp); d=[a[1]-a[0],a[2]-a[1],180-a[2]+a[0]]
    check(all(abs(x[0]-.213)<.01 for x in sp) and max(abs(x-60) for x in d)<4,"graphite spacing "+", ".join(f"{x[0]:.3f}" for x in sp)+" nm (true 0.213), angles "+", ".join(f"{x:.0f}" for x in d))
l.send("height 0"); l.iv.clear(); l.send("iv -0.5 0.5"); until(l,lambda s:s["state"]=="hold"); time.sleep(.3); V=np.array(l.iv)
check(len(V)==200 and abs(np.polyfit(V[:,0],V[:,1],1)[0]-20)<2,f"current-voltage curve, slope {np.polyfit(V[:,0],V[:,1],1)[0]:.1f} nA/V (true 20)")
l._w("simjump 0.5"); s=until(l,lambda s:s["state"]!="hold",5); check(s["state"]=="fault" and s["z"]<-9.9,"sudden 0.5 nm bump trips the emergency retract")
l.send("stop"); check(l.poll()["state"]=="idle","recovers after stop"); l.close(); print("FAILED" if fails else "ALL PASS"); sys.exit(fails)
