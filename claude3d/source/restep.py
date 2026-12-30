import re
t=open('existing.step',encoding='utf8').read()
body=t[t.index('DATA;')+5:t.rindex('ENDSEC;')]
solids=re.findall(r"#(\d+)=MANIFOLD_SOLID_BREP\('([^']*)'",t)
ctx={}
for m in re.finditer(r"#(\d+)=ADVANCED_BREP_SHAPE_REPRESENTATION\('existing',\(([^)]*)\),#(\d+)\);\s*",t):
    for r in re.findall(r"#(\d+)",m[2]): ctx[r]=m[3]
t=re.sub(r"#\d+=ADVANCED_BREP_SHAPE_REPRESENTATION\('existing',[^;]*;\s*#\d+=SHAPE_REPRESENTATION_RELATIONSHIP\('','',#18,#\d+\);\s*","",t)
assert "ADVANCED_BREP_SHAPE" not in t
n=max(int(x) for x in re.findall(r"^#(\d+)=",t,re.M))+1; out=[]
def add(s):
    global n; out.append(f"#{n}={s};"); n+=1; return n-1
def nice(s):
    w=s.split()
    return {"Viton":"Viton pad","Post":"Frame post","Rail":"Frame rail","Crossbar":"Frame crossbar","Eyebolt":"Eyebolt","Spring":"Spring","Hook":"Spring hook"}.get(w[0],s) if s!="Plate" else s
for i,(sid,name) in enumerate(solids):
    k=nice(name)
    if name.startswith("Plate"): k="Isolation plate"
    p=add(f"PRODUCT('{k}','{k}','',(#3))"); f=add(f"PRODUCT_DEFINITION_FORMATION('','',#{p})"); d=add(f"PRODUCT_DEFINITION('design','',#{f},#4)")
    s=add(f"PRODUCT_DEFINITION_SHAPE('','',#{d})"); a=add(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{k}',(#{sid},#13),#{ctx[sid]})"); add(f"SHAPE_DEFINITION_REPRESENTATION(#{s},#{a})")
    u=add(f"NEXT_ASSEMBLY_USAGE_OCCURRENCE('{i+1}','{k}','',#16,#{d},$)"); us=add(f"PRODUCT_DEFINITION_SHAPE('','',#{u})")
    it=add("ITEM_DEFINED_TRANSFORMATION('','',#13,#13)"); rr=add(f"(REPRESENTATION_RELATIONSHIP('','',#{a},#18)REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION(#{it})SHAPE_REPRESENTATION_RELATIONSHIP())")
    add(f"CONTEXT_DEPENDENT_SHAPE_REPRESENTATION(#{rr},#{us})")
j=t.rindex('ENDSEC;')
open('microscope.step','w',encoding='utf8',newline='\n').write(t[:j]+"\n".join(out)+"\n"+t[j:])
print(len(solids),len(ctx))
