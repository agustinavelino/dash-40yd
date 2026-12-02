# P1, paso 1-2: corrige las huellas de dash.pretty contra sus hojas de datos (2-dic-2026)
import pcbnew, sys, math
IO=pcbnew.PCB_IO_KICAD_SEXPR()
def guardar(lib, fp): IO.FootprintSave(lib, fp)
DASH=sys.argv[1]
KI=r"C:\Users\aagus\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
MM=pcbnew.FromMM; ToMM=pcbnew.ToMM
V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))

def bbox_items(fp, capas_graf):
    xs=[];ys=[]
    for p in fp.Pads():
        b=p.GetBoundingBox(); xs+=[ToMM(b.GetLeft()),ToMM(b.GetRight())]; ys+=[ToMM(b.GetTop()),ToMM(b.GetBottom())]
    for g in fp.GraphicalItems():
        if g.GetLayer() in capas_graf:
            b=g.GetBoundingBox(); xs+=[ToMM(b.GetLeft()),ToMM(b.GetRight())]; ys+=[ToMM(b.GetTop()),ToMM(b.GetBottom())]
    return min(xs),min(ys),max(xs),max(ys)

def rehacer_courtyard(fp, margen=0.25, incluir_viejo=True):
    capas=[pcbnew.F_Fab]+([pcbnew.F_CrtYd] if incluir_viejo else [])
    x0,y0,x1,y1=bbox_items(fp,capas)
    for g in list(fp.GraphicalItems()):
        if g.GetLayer()==pcbnew.F_CrtYd: fp.Remove(g)
    r=lambda v,s: (math.floor if s<0 else math.ceil)(round(v/0.05,6))*0.05
    x0,y0,x1,y1=r(x0-margen,-1),r(y0-margen,-1),r(x1+margen,1),r(y1+margen,1)
    s=pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT)
    s.SetStart(V(x0,y0)); s.SetEnd(V(x1,y1)); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(MM(0.05))
    fp.Add(s)
    return (round(x0,2),round(y0,2),round(x1,2),round(y1,2))

def arreglar_modelo(fp):
    for m in fp.Models():
        m.m_Filename = m.m_Filename.replace("${KIPRJMOD}/hardware/dash_nodo/lib/","${KIPRJMOD}/lib/")

def pad_suelto(fp, numero, x, y, w, h, capas, tipo=pcbnew.PAD_ATTRIB_SMD, forma=pcbnew.PAD_SHAPE_RECT, broca=None):
    p=pcbnew.PAD(fp); p.SetNumber(numero); p.SetAttribute(tipo); p.SetShape(pcbnew.F_Cu, forma)
    p.SetSize(pcbnew.F_Cu, V(w,h)); p.SetLayerSet(capas)
    if broca: p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_CIRCLE); p.SetDrillSize(V(broca,broca))
    fp.Add(p); p.SetPosition(V(x,y)); return p

# ---------- 1. USB-C HRO TYPE-C-31-M-12 (C165948): hoja de HRO 2020-12-08 ----------
fp=pcbnew.FootprintLoad(KI+r"\Connector_USB.pretty","USB_C_Receptacle_HRO_TYPE-C-31-M-12")
nuevo="USB_C_Receptacle_HRO_TYPE-C-31-M-12_C165948"
fp.SetFPID(pcbnew.LIB_ID("dash",nuevo)); fp.SetValue(nuevo)
fp.SetLibDescription("USB-C HRO TYPE-C-31-M-12 (LCSC C165948), copia de la de KiCad corregida contra la hoja de HRO 2020-12-08: "
  "pads de senal 1.14 mm (y -4.24 a -3.10), ranuras traseras 0.6x1.7 y delanteras 0.6x1.4, postes de 0.60. Orilla de la PCB en y = +3.19.")
for p in fp.Pads():
    n=p.GetNumber(); pos=p.GetPosition(); x=ToMM(pos.x); y=ToMM(pos.y)
    if n and n[0] in "AB":
        w=ToMM(p.GetSize(pcbnew.F_Cu).x); p.SetSize(pcbnew.F_Cu,V(w,1.14)); p.SetPosition(V(x,-3.67))
    elif n=="SH":
        if y<0: p.SetDrillSize(V(0.6,1.7)); p.SetSize(pcbnew.F_Cu,V(1.0,2.1)); p.SetPosition(V(x,-3.10))
        else:   p.SetDrillSize(V(0.6,1.4)); p.SetSize(pcbnew.F_Cu,V(1.0,1.8)); p.SetPosition(V(x,1.08))
    elif n=="":
        p.SetDrillSize(V(0.6,0.6)); p.SetSize(pcbnew.F_Cu,V(0.6,0.6))
# referencia de la orilla de la PCB (Cmts.User): la hoja la pone a 5.79 mm del eje de los postes
l=pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT); l.SetStart(V(-5.5,3.19)); l.SetEnd(V(5.5,3.19)); l.SetLayer(pcbnew.Cmts_User); l.SetWidth(MM(0.1)); fp.Add(l)
t=pcbnew.PCB_TEXT(fp); t.SetText("PCB EDGE"); t.SetLayer(pcbnew.Cmts_User); t.SetTextSize(V(0.6,0.6)); t.SetTextThickness(MM(0.09)); fp.Add(t); t.SetPosition(V(0,3.6))
print("USB-C crtyd", rehacer_courtyard(fp, margen=0.5, incluir_viejo=False))
guardar(DASH, fp)

# ---------- 2. Inductor CKCS5040: hoja de CENKER (F 1.4, G 1.8, H 4.2) ----------
fp=pcbnew.FootprintLoad(DASH,"IND-SMD_L5.0-W5.0_1")
for p in fp.Pads():
    x=ToMM(p.GetPosition().x); p.SetPosition(V(1.6 if x>0 else -1.6, 0))
arreglar_modelo(fp)
# cuerpo 5.0 x 5.0: la huella no trae courtyard
xs=bbox_items(fp,[])
s=pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT); s.SetStart(V(-2.5,-2.5)); s.SetEnd(V(2.5,2.5)); s.SetLayer(pcbnew.F_Fab); s.SetWidth(MM(0.1)); fp.Add(s)
print("L1 crtyd", rehacer_courtyard(fp))
guardar(DASH, fp)

# ---------- 3. TPS63021 VSON-14 DSJ: TI SLVS916I, land pattern 4210895-2/E ----------
fp=pcbnew.FootprintLoad(DASH,"VSON-14_L4.0-W3.0-P0.50-BL-EP_TI_DSJ")
pasta=pcbnew.LSET(); pasta.AddLayer(pcbnew.F_Paste)
for p in fp.Pads():
    if p.GetNumber()=="15":
        ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask); p.SetLayerSet(ls)
# pasta del stencil de TI: 4 ventanas de 1.25 x 0.66 separadas 0.2 y 8 dedos de 0.85 x 0.2 (81 % de cobertura)
for sx in (-1,1):
    for sy in (-1,1):
        pad_suelto(fp,"",sx*0.725,sy*0.43,1.25,0.66,pasta)
    for y in (-0.69,-0.23,0.23,0.69):
        pad_suelto(fp,"",sx*1.775,y,0.85,0.2,pasta)
# vias termicas a GND: TI dibuja 15 de 0.2; aqui 8 de 0.3/0.5 (minimo estandar de JLCPCB) en tresbolillo
for (x,y) in [(-1,-0.46),(0,-0.46),(1,-0.46),(-0.5,0),(0.5,0),(-1,0.46),(0,0.46),(1,0.46)]:
    pad_suelto(fp,"15",x,y,0.5,0.5,pcbnew.LSET.AllCuMask(),tipo=pcbnew.PAD_ATTRIB_PTH,forma=pcbnew.PAD_SHAPE_CIRCLE,broca=0.3)
arreglar_modelo(fp)
print("U2 crtyd", rehacer_courtyard(fp))
guardar(DASH, fp)

# ---------- 4. Resto de importadas: courtyard y ruta del modelo 3D ----------
for n in ["SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5","SW-SMD_2P-L5.1-W6.2-P2.54-LS9.4-BL",
          "SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR","BUZ-SMD_3P-L5.2-W5.2-P3.50-BR","CAP-SMD_L7.3-W4.3-R-RD"]:
    fp=pcbnew.FootprintLoad(DASH,n); arreglar_modelo(fp)
    print(n,"crtyd",rehacer_courtyard(fp)); guardar(DASH, fp)
