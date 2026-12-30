"""Two-page PDF per machined part: views with outside sizes, then every feature by coordinates."""
from cad import run, ROOT
G="""Material: 6061 aluminum. TOLERANCE +-0.1 mm unless noted; this overrides the title block. Break sharp edges 0.2 mm. No coating: parts must conduct.
The STEP file governs shape. X is the tip axis, Z is up. All positions are measured from the CORNER named below, in mm.
M2 taps: drill 1.6. M3 taps: drill 2.5."""
T={
"base":("Base","""CORNER: left end (X), front side (Y), underside (Z). Block 52 x 45 x 6 (54.4 long over the end stop), one piece with:
 - Slider pad: X 32-50, Y 17.5-27.5, top at Z 8. Flat within 0.02 mm: the slider sits here.
 - Piezo post: X 46-50, Y 28.2-31.2, top at Z 15.
 - End stop: tab X 52-54.4, Y 16.5-28.5, Z 0-6; wall on it X 52.9-54.4, Y 18.5-26.5, top at Z 14.5.
4x M3 clearance 3.4 through, head pocket 6.5 dia x 3.3 deep FROM UNDERSIDE: X 4.5 and 11.5, Y 5 and 40.
Slider screw slot, centered X 41.1, Y 22.5: 2.4 wide x 12 long through; 4.6 wide x 14 long x 6 deep from underside.
3x M2 tap, 5 deep from top: (32, 8) (42, 8) (48, 3.5)."""),
"scanner_block":("Scanner block","""CORNER: open rear face (X), side (Y), underside (Z). Block 12.4 x 40 x 25.5.
Pocket from rear: 9 deep, Y 5-35, Z 3.5-22.5, corner radius 2.
4 bosses in pocket, 4.5 dia, 3 tall from the pocket floor, M2 tap 5 deep: Y 8 and 32, Z 6.5 and 19.5.
Through front wall: 11 dia at (Y 20, Z 12); 2 dia at (Y 20, Z 20.5).
4x M2 tap through front wall: Y 11 and 29, Z 3.5 and 20.5.  (lower pair breaks into the pocket edge)
4x M2 tap 6 deep in rear face: Y 2.5 and 37.5, Z 11 and 22.
4x M3 tap 7 deep from underside: X 2.5 and 9.5, Y 2.5 and 37.5."""),
"preamp_lid":("Preamp lid","""CORNER: outside face (X), side (Y), underside (Z). Plate 2 x 40 x 25.5.
4x 2.4 through: Y 2.5 and 37.5, Z 11 and 22.
Cable window through: Y 15-25, Z 4.5-8.5."""),
"scanner_carrier":("Scanner carrier","""CORNER: rear face (X), side (Y), underside (Z). Plate 3 x 22 x 22.
Center bore 10.5 dia through at (Y 11, Z 11).
Disc seat from FRONT: 12.3 dia (+0.1 / 0) x 0.30 deep (+-0.03), concentric with the bore. Seat must be flat.
4x 2.4 through: Y 2 and 20, Z 2.5 and 19.5.
Wire hole 2 dia through: (Y 11, Z 19.5).  Make 3: spares let you rebuild a scanner."""),
"sample_table":("Sample table","""CORNER: front face (X), side (Y), underside (Z). One piece, L shape, 10 wide.
Foot 15 x 10 x 3. Upright 2.7 thick x 10 wide x 16 tall overall.
Screw slot, centered X 7.5, Y 5: 2.4 wide x 7.4 long through.
Screw-head pocket from top: X 2.7-12.3, Y 2.8-7.2, 1 deep."""),
}
for n,(title,txt) in T.items():
    s=[("drawing.create",{"name":title,"standard_views":True,"reply":"short"})]
    for v,d in(("Front","horizontal"),("Front","vertical"),("Above Front","vertical")):
        s.append(("drawing.dimension.add",{"view":v,"kind":{"overall":{"body":title,"direction":d}}}))
    s.append(("drawing.sheet.add",{"name":"Features"}))
    s.append(("drawing.note.add",{"anchor":{"sheet":"Features"},"at":[25,205],"content":f"{title.upper()}\n\n{G}\n\n{txt}","cap_mm":3.5,"wrap_mm":365}))
    s.append(("drawing.export",{"format":"pdf","path":str(ROOT/"machining"/(n+".pdf"))}))
    s.append(("drawing.export",{"format":"png","sheet":"Sheet 1","dpi":80,"path":str(ROOT/"scripts"/"out"/(n+"_1.png"))}))
    s.append(("drawing.export",{"format":"png","sheet":"Features","dpi":80,"path":str(ROOT/"scripts"/"out"/(n+"_2.png"))}))
    run([{"command":a,"params":p} for a,p in s],n+"_drawing",ROOT/"parts"/(n+".sc")); print("ok",n)
