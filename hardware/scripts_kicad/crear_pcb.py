# P1, seccion B (2-dic-2026): crea la PCB desde la netlist del esquematico
# (equivalente a "Update PCB from Schematic"), 4 capas, contorno 50 x 70 mm, M3 en las esquinas y plano GND en In1.
import pcbnew, sys, math, xml.etree.ElementTree as ET
PCB, NET, DASH = sys.argv[1], sys.argv[2], sys.argv[3]
KI=r"C:\Users\aagus\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
MM=pcbnew.FromMM; ToMM=pcbnew.ToMM
V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))

board=pcbnew.LoadBoard(PCB)
assert len(list(board.GetFootprints()))==0, "la PCB no esta vacia"

# ---------- capas ----------
board.SetCopperLayerCount(4)
ds=board.GetDesignSettings()
try:
    ds.GetStackupDescriptor().BuildDefaultStackupList(ds, 4); print("stackup por defecto de 4 capas")
except Exception as e: print("stackup: sin BuildDefaultStackupList", e)
board.SetLayerName(pcbnew.In1_Cu,"GND"); board.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER)
board.SetLayerName(pcbnew.In2_Cu,"PWR"); board.SetLayerType(pcbnew.In2_Cu,pcbnew.LT_MIXED)

# ---------- contorno: 50 x 70 mm, esquinas de R 2 mm; origen de fabricacion en la esquina inferior izquierda ----------
X0,Y0,W,H,R = 100.0, 50.0, 50.0, 70.0, 2.0
X1,Y1 = X0+W, Y0+H
def seg(a,b):
    s=pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*b))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
def arco(c,a,b):
    s=pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
    m=((a[0]+b[0])/2-c[0],(a[1]+b[1])/2-c[1]); k=R/math.hypot(*m)
    s.SetArcGeometry(V(*a), V(c[0]+m[0]*k, c[1]+m[1]*k), V(*b))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
seg((X0+R,Y0),(X1-R,Y0)); seg((X1,Y0+R),(X1,Y1-R)); seg((X1-R,Y1),(X0+R,Y1)); seg((X0,Y1-R),(X0,Y0+R))
arco((X1-R,Y0+R),(X1-R,Y0),(X1,Y0+R)); arco((X1-R,Y1-R),(X1,Y1-R),(X1-R,Y1))
arco((X0+R,Y1-R),(X0+R,Y1),(X0,Y1-R)); arco((X0+R,Y0+R),(X0,Y0+R),(X0+R,Y0))
ds.SetAuxOrigin(V(X0,Y1)); ds.SetGridOrigin(V(X0,Y1))

# ---------- netlist ----------
r=ET.parse(NET).getroot()
nets={}
for n in r.iter('net'):
    name=n.get('name'); esc=name.replace('/','{slash}') if name.startswith('Net-(') else name
    ni=pcbnew.NETINFO_ITEM(board,esc); board.Add(ni); nets[name]=ni
pin_net={}
for n in r.iter('net'):
    for nd in n.iter('node'): pin_net[(nd.get('ref'),nd.get('pin'))]=nets[n.get('name')]

fps=[]
for c in r.iter('comp'):
    ref=c.get('ref'); fpid=c.findtext('footprint')
    if not fpid: print("SIN HUELLA:",ref); continue
    lib,name=fpid.split(':')
    fp=pcbnew.FootprintLoad(DASH if lib=='dash' else KI+"\\"+lib+".pretty", name)
    assert fp is not None, fpid
    fp.SetFPID(pcbnew.LIB_ID(lib,name))
    fp.SetReference(ref); fp.SetValue(c.findtext('value'))
    sp=c.find('sheetpath')
    fp.SetPath(pcbnew.KIID_PATH(sp.get('tstamps')+c.findtext('tstamps')))
    props={p.get('name'):p.get('value') for p in c.iter('property')}
    fp.SetSheetname(props.get('Sheetname','')); fp.SetSheetfile(props.get('Sheetfile',''))
    if 'dnp' in props: fp.SetDNP(True)
    if 'exclude_from_bom' in props: fp.SetExcludedFromBOM(True)
    fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
    fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
    if ref.startswith('H'): fp.Reference().SetVisible(False)
    for fl in c.find('fields'):
        if fl.get('name') not in ('Footprint','Datasheet','Description','Reference','Value'):
            fp.SetField(fl.get('name'), fl.text or '')
            for fld in fp.GetFields():
                if fld.GetName()==fl.get('name'): fld.SetVisible(False)
    board.Add(fp)
    for p in fp.Pads():
        k=(ref,p.GetNumber())
        if k in pin_net: p.SetNet(pin_net[k])
    fps.append((sp.get('names'),ref,fp))

# ---------- agujeros M3 a 4 mm de cada orilla (fijos) ----------
esq={'H1':(X0+4,Y0+4),'H2':(X1-4,Y0+4),'H3':(X0+4,Y1-4),'H4':(X1-4,Y1-4)}
for _,ref,fp in fps:
    if ref in esq: fp.SetPosition(V(*esq[ref])); fp.SetLocked(True)

# ---------- el resto, fuera de la placa a la derecha, agrupado por hoja (la colocacion es la seccion C) ----------
def cy(fp):
    b=fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    return ToMM(b.GetWidth()), ToMM(b.GetHeight())
x=X1+15; 
orden=sorted([f for f in fps if f[1] not in esq], key=lambda f:(f[0], f[1][0], int(''.join(ch for ch in f[1] if ch.isdigit()) or 0)))
hoja=None; y=Y0; xcol=x; ancho=0
for nombre,ref,fp in orden:
    if nombre!=hoja:
        if hoja is not None: xcol+=ancho+6; y=Y0; ancho=0
        hoja=nombre
    w,h=cy(fp)
    if y+h>Y0+110: xcol+=ancho+2; y=Y0; ancho=0
    fp.SetPosition(V(xcol+w/2, y+h/2))
    # el origen de la huella no siempre es el centro del courtyard: corrige
    b=fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    fp.Move(V(xcol-ToMM(b.GetLeft()), y-ToMM(b.GetTop())))
    y+=h+1; ancho=max(ancho,w)

# ---------- plano GND en In1 (sin rellenar; el DRC lo rellena) ----------
z=pcbnew.ZONE(board); z.SetLayer(pcbnew.In1_Cu); z.SetNet(nets['GND']); z.SetZoneName("GND_In1")
o=z.Outline(); o.NewOutline()
for (px,py) in [(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]: o.Append(MM(px),MM(py))
z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
board.Add(z)

print("huellas:",len(fps),"nets:",len(nets))
pcbnew.SaveBoard(PCB, board)
print("guardada")
