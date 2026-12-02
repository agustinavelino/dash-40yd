# P1 (2-dic-2026): agrega BZ1 (buzzer magnetico C409843) desde la netlist, como lo haria
# "Update PCB from Schematic", lo coloca en el centro de la reserva de 13 x 13 mm y quita la reserva.
# Tambien copia el valor nuevo de R26 (330). Uso: python.exe agregar_bz1.py <pcb> <netlist.xml> <dash.pretty>
import pcbnew, sys, xml.etree.ElementTree as ET
PCB, NET, DASH = sys.argv[1:4]
MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
board=pcbnew.LoadBoard(PCB)
assert board.FindFootprintByReference('BZ1') is None, "BZ1 ya esta en la PCB"
r=ET.parse(NET).getroot()
c=[c for c in r.iter('comp') if c.get('ref')=='BZ1'][0]
lib,name=c.findtext('footprint').split(':'); assert lib=='dash'
fp=pcbnew.FootprintLoad(DASH,name); assert fp is not None
fp.SetFPID(pcbnew.LIB_ID(lib,name)); fp.SetReference('BZ1'); fp.SetValue(c.findtext('value'))
sp=c.find('sheetpath'); fp.SetPath(pcbnew.KIID_PATH(sp.get('tstamps')+c.findtext('tstamps')))
props={p.get('name'):p.get('value') for p in c.iter('property')}
fp.SetSheetname(props.get('Sheetname','')); fp.SetSheetfile(props.get('Sheetfile',''))
fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
board.Add(fp)
# reserva (100.5,105.5)-(113.5,118.5): centro (107, 112). Pad 1 (+3V3) a la izquierda, pad 2 hacia Q6 (116.5, 112)
fp.SetPosition(V(107.0,112.0)); fp.SetOrientationDegrees(0)
for n in r.iter('net'):
    for nd in n.iter('node'):
        if nd.get('ref')=='BZ1':
            nm=n.get('name'); esc=nm.replace('/','{slash}') if nm.startswith('Net-(') else nm
            ni=board.FindNet(esc); assert ni is not None, esc
            for p in fp.Pads():
                if p.GetNumber()==nd.get('pin'): p.SetNet(ni); print('BZ1.'+p.GetNumber(),'->',esc)
# quitar la reserva (4 segmentos y el texto en Cmts.User dentro del rectangulo)
box=pcbnew.BOX2I(V(100.4,105.4), V(13.2,13.2)); n=0
for d in list(board.GetDrawings()):
    if d.GetLayer()!=pcbnew.Cmts_User: continue
    if box.Contains(d.GetBoundingBox()) or (isinstance(d,pcbnew.PCB_TEXT) and 'BZ1 reservado' in d.GetText()): board.Delete(d); n+=1
print('reserva: borrados',n)
r26=board.FindFootprintByReference('R26'); r26.SetValue([c.findtext('value') for c in r.iter('comp') if c.get('ref')=='R26'][0]); print('R26 =',r26.GetValue())
board.Save(PCB); print('guardado')
