import pcbnew, sys, heapq, math
b=pcbnew.LoadBoard(sys.argv[1])
def mm(v): return v/1e6
# grafo de pistas por red: nodos = puntos (redondeados a 1 µm)
def key(p): return (round(p.x/1000),round(p.y/1000))
for net in ['3V3_MOD','VBB','+3V3','VSYS','BATP','USB_DP','USB_DN']:
    g={}; 
    def add(a,c,w,l):
        g.setdefault(a,[]).append((c,w,l)); g.setdefault(c,[]).append((a,w,l))
    for t in b.GetTracks():
        if t.GetNetname()!=net: continue
        if t.GetClass()=='PCB_VIA': continue
        a,c=key(t.GetStart()),key(t.GetEnd()); add(a,c,mm(t.GetWidth()),mm(t.GetLength()))
    ws=sorted({round(mm(t.GetWidth()),2) for t in b.GetTracks() if t.GetNetname()==net and t.GetClass()!='PCB_VIA'})
    nv=sum(1 for t in b.GetTracks() if t.GetNetname()==net and t.GetClass()=='PCB_VIA')
    pads=[(f.GetReference()+'.'+p.GetNumber()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==net]
    print(f'{net}: anchos {ws} vías {nv} pads {len(pads)}: {" ".join(pads[:14])}')
# zonas
for z in b.Zones():
    print('zona',z.GetZoneName(),z.GetNetname(),b.GetLayerName(z.GetFirstLayer()),'llena' if z.IsFilled() else 'VACÍA', f'{mm(mm(z.GetFilledArea())):.0f} mm²' if z.IsFilled() else '')
