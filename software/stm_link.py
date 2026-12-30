"""Talks to the microscope over USB, or to the simulator."""
import queue, subprocess, threading, time, struct, pathlib
import numpy as np
SIM=pathlib.Path(__file__).resolve().parent.parent/"firmware"/"sim"/"sim.exe"
class Link:
    def __init__(s,port,gap_um=5):
        s.lines=queue.Queue(); s.status={}; s.scan={}; s.iv=[]; s.log=[]; s.replies=queue.Queue(); s.alive=True
        if port=="sim":
            s.p=subprocess.Popen([str(SIM),str(gap_um)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
            s._w=lambda t:(s.p.stdin.write(t+"\n"),s.p.stdin.flush()); s._r=s.p.stdout.readline; s._c=s.p.kill
        else:
            import serial; q=serial.Serial(port,921600,timeout=1)
            s._w=lambda t:q.write((t+"\n").encode()); s._r=lambda:q.readline().decode("ascii","replace"); s._c=q.close
        threading.Thread(target=s._read,daemon=True).start()
    def _read(s):
        while s.alive:
            try: t=s._r().strip()
            except Exception as e: s.log.append(f"link lost: {e}"); break
            if not t: continue
            try: s._parse(t)
            except (ValueError,IndexError): s.log.append("garbled: "+t[:60])
    def _parse(s,t):
        k,_,r=t.partition(" ")
        if k=="L":
            a=r.split(); s.scan[(int(a[0]),int(a[1]),a[2])]=np.array(a[3:],float)*(1e-4 if a[2]=="i" else 1e-6)
        elif k=="S":
            why=r.partition(" why=")[2]; a=r.partition(" why=")[0].split(); d=dict(x.split("=") for x in a[1:])
            s.status={"state":a[0],"why":why,**{q:float(v) for q,v in d.items()}}; s.lines.put("S")
        elif k=="V": s.iv.append([float(x) for x in r.split()])
        elif k in("OK","ERR"): s.replies.put(t)
        else: s.log.append(t)
    def send(s,cmd,wait=3):
        while not s.replies.empty(): s.replies.get()
        s._w(cmd)
        try: a=s.replies.get(timeout=wait)
        except queue.Empty: raise TimeoutError(f"no answer to '{cmd}'")
        if a.startswith("ERR"): raise RuntimeError(f"{cmd}: {a[4:]}")
    def poll(s,wait=3):
        while not s.lines.empty(): s.lines.get()
        s._w("status"); s.lines.get(timeout=wait); return s.status
    def image(s,n,direction=0,ch="z"):
        im=np.full((n,n),np.nan)
        for (r,d,c),v in list(s.scan.items()):
            if d==direction and c==ch and r<n and len(v)==n: im[r]=v
        return im
    def close(s): s.alive=False; s._c()
def flatten(im):
    """Remove each line's own height and slope."""
    o=np.array(im,float); x=np.arange(o.shape[1])
    for r in range(len(o)):
        if np.isfinite(o[r]).all(): o[r]-=np.polyval(np.polyfit(x,o[r],1),x)
    return o
def spots(im,width_nm,k=6):
    """Strongest Fourier spots as (spacing nm, angle deg)."""
    n=len(im); w=np.hanning(n); a=np.nan_to_num(flatten(im)); pad=1024
    f=np.abs(np.fft.fftshift(np.fft.fft2(a*np.outer(w,w),(pad,pad)))); c=pad//2; d=width_nm/(n-1)
    yy,xx=np.indices(f.shape)-c; r=np.hypot(xx,yy)/pad/d; f[(r<2)|(r>8)|(yy<0)|((yy==0)&(xx<0))]=0; out=[]  # half plane: every spot has a mirror twin
    for _ in range(k):
        y,x=np.unravel_index(f.argmax(),f.shape); out.append((1/r[y,x],float(np.degrees(np.arctan2(y-c,x-c)))%180)); f[np.hypot(yy+c-y,xx+c-x)<pad/n*3]=0
    return out
def save(path,im_nm,width_nm,meta):
    """path.npz (all data) and path.gsf (opens in Gwyddion)."""
    p=pathlib.Path(path); np.savez(p.with_suffix(".npz"),height_nm=im_nm,width_nm=width_nm,**meta)
    n,m=im_nm.shape; h=f"Gwyddion Simple Field 1.0\nXRes = {m}\nYRes = {n}\nXReal = {width_nm*1e-9}\nYReal = {width_nm*1e-9}\nXYUnits = m\nZUnits = m\nTitle = STM height\n".encode()
    p.with_suffix(".gsf").write_bytes(h+b"\0"*(4-len(h)%4)+(np.nan_to_num(im_nm[::-1])*1e-9).astype("<f4").tobytes())
