# P1 (2-dic-2026): revisa que el courtyard de cada huella envuelva sus pads. Uso: python.exe de KiCad <bom.csv> <dash.pretty> [lib:huella ...]
import pcbnew, csv, sys
KI=r"C:\Users\aagus\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
DASH=sys.argv[2]
fps=set(sys.argv[3:]) if len(sys.argv)>3 else set()
if not fps:
    for r in csv.DictReader(open(sys.argv[1])):
        if r['Footprint']: fps.add(r['Footprint'])
    fps |= {"MountingHole:MountingHole_3.2mm_M3","TestPoint:TestPoint_Pad_D1.5mm"}
mm=pcbnew.ToMM
for f in sorted(fps):
    print("->",f,flush=True)
    lib,name=f.split(':')
    path = DASH if lib=='dash' else KI+"\\"+lib+".pretty"
    fp=pcbnew.FootprintLoad(path,name)
    if fp is None: print("NO CARGA",f); continue
    xs=[];ys=[]
    for p in fp.Pads():
        b=p.GetBoundingBox()
        xs+= [mm(b.GetLeft()),mm(b.GetRight())]; ys+=[mm(b.GetTop()),mm(b.GetBottom())]
    cx=[];cyy=[]
    for g in fp.GraphicalItems():
        if g.GetLayer()==pcbnew.F_CrtYd:
            b=g.GetBoundingBox(); cx+=[mm(b.GetLeft()),mm(b.GetRight())]; cyy+=[mm(b.GetTop()),mm(b.GetBottom())]
    pt=(min(xs),min(ys),max(xs),max(ys)) if xs else None
    ct=(min(cx),min(cyy),max(cx),max(cyy)) if cx else None
    ok= bool(pt and ct and ct[0]<=pt[0]+1e-3 and ct[1]<=pt[1]+1e-3 and ct[2]>=pt[2]-1e-3 and ct[3]>=pt[3]-1e-3)
    r=lambda t: tuple(round(x,2) for x in t) if t else None
    print(f"   pads={len(fp.Pads())} padbox={r(pt)} crtyd={r(ct)} {'OK' if ok else 'COURTYARD MAL'}",flush=True)
