# P1 seccion B (2-dic-2026). Uso: python.exe de KiCad vias03.py <dash.pretty>
# Copias de dos huellas de KiCad con las vias termicas de 0.2 subidas a 0.3 mm (taladro estandar de JLCPCB)
import pcbnew, sys, math
DASH=sys.argv[1]; KI=r"C:\Users\aagus\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
MM=pcbnew.FromMM; ToMM=pcbnew.ToMM; IO=pcbnew.PCB_IO_KICAD_SEXPR()
for lib,name,nuevo in [("RF_Module","ESP32-WROOM-32UE","ESP32-WROOM-32UE_Via0.3"),
                       ("Package_SO","SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias","SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias0.3")]:
    fp=pcbnew.FootprintLoad(KI+"\\"+lib+".pretty",name)
    n=0; hs=[]
    for p in fp.Pads():
        if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH and ToMM(p.GetDrillSize().x)<0.3:
            p.SetDrillSize(pcbnew.VECTOR2I(MM(0.3),MM(0.3))); n+=1
            hs.append((ToMM(p.GetPosition().x),ToMM(p.GetPosition().y),ToMM(p.GetSize(pcbnew.F_Cu).x)))
    dmin=min(math.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(hs) for b in hs[i+1:])
    fp.SetFPID(pcbnew.LIB_ID("dash",nuevo)); fp.SetValue(nuevo)
    fp.SetLibDescription(fp.GetLibDescription()+" | DASH: copia de "+lib+":"+name+" con las vias de 0.2 a 0.3 mm (JLCPCB estandar), 2-dic-2026")
    IO.FootprintSave(DASH, fp)
    print(nuevo, "vias:",n, "pad:",hs[0][2], "anillo:",round((hs[0][2]-0.3)/2,3), "dist. min entre centros:",round(dmin,3), "-> pared entre agujeros:",round(dmin-0.3,3))
