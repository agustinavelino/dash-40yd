# P1 (2-dic-2026): agrega R31 (100 k, base de Q6 a GND) desde la netlist, como lo haria
# "Update PCB from Schematic", la coloca a la derecha de Q6 y marca BZ1 como DNP (se suelda a mano:
# la hoja de Fengming prohibe la soldadura de ola). Auditoria, seccion 17.
# Uso: python.exe agregar_r31.py <pcb> <netlist.xml> <Resistor_SMD.pretty>
import pcbnew, sys, xml.etree.ElementTree as ET
PCB, NET, LIBR = sys.argv[1:4]
MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
board=pcbnew.LoadBoard(PCB)
assert board.FindFootprintByReference('R31') is None, "R31 ya esta en la PCB"
r=ET.parse(NET).getroot()
c=[c for c in r.iter('comp') if c.get('ref')=='R31'][0]
lib,name=c.findtext('footprint').split(':'); assert (lib,name)==('Resistor_SMD','R_0603_1608Metric')
fp=pcbnew.FootprintLoad(LIBR,name); assert fp is not None
fp.SetFPID(pcbnew.LIB_ID(lib,name)); fp.SetReference('R31'); fp.SetValue(c.findtext('value'))
sp=c.find('sheetpath'); fp.SetPath(pcbnew.KIID_PATH(sp.get('tstamps')+c.findtext('tstamps')))
props={p.get('name'):p.get('value') for p in c.iter('property')}
fp.SetSheetname(props.get('Sheetname','')); fp.SetSheetfile(props.get('Sheetfile',''))
fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
board.Add(fp)
# Q6 en (116.5, 112), courtyard x 114.53-118.47. Hueco libre a su derecha hasta C23 (x 123.47) y U3 (y 114.7).
# Vertical a 270: pad 1 (base) arriba, porque la base de Q6 es su pad de arriba a la izquierda (115.56, 111.05)
# y la pista pasa sobre Q6 (entre su courtyard y el de C7); pad 2 (GND) abajo, a una via al plano In1.
fp.SetPosition(V(120.0,112.0)); fp.SetOrientationDegrees(270)
for n in r.iter('net'):
    for nd in n.iter('node'):
        if nd.get('ref')=='R31':
            nm=n.get('name'); esc=nm.replace('/','{slash}') if nm.startswith('Net-(') else nm
            ni=board.FindNet(esc); assert ni is not None, esc
            for p in fp.Pads():
                if p.GetNumber()==nd.get('pin'):
                    p.SetNet(ni); print('R31.'+p.GetNumber(),'->',esc,'en',[round(pcbnew.ToMM(v),2) for v in (p.GetPosition().x,p.GetPosition().y)])
# Referencia a la derecha del cuerpo (por defecto cae sobre el pad 3 de Q6: aviso de serigrafia)
rf=fp.Reference(); rf.SetPosition(V(121.6,112.0)); rf.SetTextAngleDegrees(90)
bz=board.FindFootprintByReference('BZ1'); bz.SetDNP(True); print('BZ1 DNP =',bz.IsDNP())
board.Save(PCB); print('guardado')
