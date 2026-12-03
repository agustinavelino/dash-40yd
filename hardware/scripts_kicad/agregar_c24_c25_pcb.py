# P1 (2-dic-2026): agrega C24 (3V3_MOD) y C25 (VBB) desde la netlist: radial D8 P3.5, DNP, montados por la cara de ABAJO
# (la cara de abajo esta vacia; arriba solo quedan los 2 pads). Lugares buscados con un barrido: pads fuera de los
# courtyards de arriba y circulo de courtyard (R 4.25) libre de pasantes y de los tornillos. Auditoria, seccion 19.
# Uso: python.exe agregar_c24_c25_pcb.py <pcb> <netlist.xml> <Capacitor_THT.pretty>
import pcbnew, sys, math, xml.etree.ElementTree as ET
PCB, NET, LIB = sys.argv[1:4]
MM=pcbnew.FromMM; T=pcbnew.ToMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
board=pcbnew.LoadBoard(PCB); r=ET.parse(NET).getroot()
# ref: (pad 1 = +, pad 2 = -)
# Barrido con 1 mm de holgura extra alrededor de los pads, para soldarlos a mano sin puentes. Los primeros lugares
# (107.2,62 junto a C5; 123.45,72.45 bajo los pads de U6) dejaban ~0.7-0.9 mm de cobre a cobre: se descartaron.
DONDE={'C24':((113.2,68.45),(113.2,71.95)),   # entre R26/TP14 y U6; ~10 mm de C5
       'C25':((124.45,91.45),(127.95,91.45))}  # debajo de C20-C22, cerca de los VIN de U2; ~13 mm de C19
for ref,(p1,p2) in DONDE.items():
    assert board.FindFootprintByReference(ref) is None, ref+" ya esta"
    c=[c for c in r.iter('comp') if c.get('ref')==ref][0]
    lib,name=c.findtext('footprint').split(':'); assert (lib,name)==('Capacitor_THT','CP_Radial_D8.0mm_P3.50mm')
    fp=pcbnew.FootprintLoad(LIB,name); fp.SetFPID(pcbnew.LIB_ID(lib,name))
    fp.SetReference(ref); fp.SetValue(c.findtext('value'))
    sp=c.find('sheetpath'); fp.SetPath(pcbnew.KIID_PATH(sp.get('tstamps')+c.findtext('tstamps')))
    props={p.get('name'):p.get('value') for p in c.iter('property')}
    fp.SetSheetname(props.get('Sheetname','')); fp.SetSheetfile(props.get('Sheetfile',''))
    fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
    board.Add(fp)
    fp.SetPosition(V(*p1)); fp.Flip(V(*p1), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for ang in (0,90,180,270):
        fp.SetOrientationDegrees(ang)
        q=[p for p in fp.Pads() if p.GetNumber()=='2'][0].GetPosition()
        if abs(T(q.x)-p2[0])<0.01 and abs(T(q.y)-p2[1])<0.01: break
    else: raise SystemExit(ref+': ninguna rotacion deja el pad 2 en su lugar')
    for n in r.iter('net'):
        for nd in n.iter('node'):
            if nd.get('ref')==ref:
                ni=board.FindNet(n.get('name')); assert ni is not None, n.get('name')
                for p in fp.Pads():
                    if p.GetNumber()==nd.get('pin'): p.SetNet(ni)
    fp.SetDNP(True)
    print(ref, 'capa', fp.GetLayerName(), 'rot', fp.GetOrientationDegrees(), [(p.GetNumber(),p.GetNetname(),round(T(p.GetPosition().x),2),round(T(p.GetPosition().y),2)) for p in fp.Pads()], 'DNP', fp.IsDNP())
board.Save(PCB); print('guardado')
