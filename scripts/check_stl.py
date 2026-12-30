"""Closed mesh, size on the plate (Phrozen Sonic Mega 8K V2: 330 x 185 x 400 mm, check yours), resin volume."""
import numpy as np, pathlib, sys
from collections import Counter
R=pathlib.Path(__file__).resolve().parent.parent; bad=0
for f in sorted([*(R/"printing").glob("*.stl"),*(R/"assembler").glob("*.stl")]):
    d=np.frombuffer(f.read_bytes()[84:],dtype=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")])); v=d["v"].reshape(-1,3).astype(float)
    k=np.unique(np.round(v,4),axis=0,return_inverse=True)[1].reshape(-1,3); k=k[(k[:,0]!=k[:,1])&(k[:,1]!=k[:,2])&(k[:,0]!=k[:,2])]
    e=Counter(); [e.update([(a,b),(b,c),(c,a)]) for a,b,c in k.tolist()]; op=sum(e[x]!=e[x[::-1]] for x in e)
    t=v.reshape(-1,3,3); vol=np.einsum("ij,ij->i",t[:,0],np.cross(t[:,1],t[:,2])).sum()/6000; s=np.ptp(v,axis=0); ok=op==0 and vol>0 and all(a<=b for a,b in zip(sorted(s),(185,330,400))); bad+=not ok
    print("ok  " if ok else "BAD ",f"{f.name:24s} {s.round(1)} mm  {vol:.1f} ml  open edges {op}")
sys.exit(bad)
