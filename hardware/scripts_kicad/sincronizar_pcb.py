# Sincroniza la PCB con la netlist, como "Update PCB from Schematic", pero solo en lo que se le permite:
# (1) redes de los pads y (2) huella cuando cambia en el esquematico (se conserva posicion, rotacion, cara y textos).
# Imprime cada cambio. Uso: python.exe sincronizar_pcb.py <pcb> <netlist.xml> <dir de librerias: nombre=ruta;...>
import pcbnew, sys, xml.etree.ElementTree as ET
PCB, NET, LIBS = sys.argv[1:4]
libs=dict(x.split('=',1) for x in LIBS.split(';'))
b=pcbnew.LoadBoard(PCB); r=ET.parse(NET).getroot()
want={}  # (ref,pin) -> net
for n in r.iter('net'):
    for nd in n.iter('node'): want[(nd.get('ref'),nd.get('pin'))]=n.get('name')
esc=lambda nm: nm.replace('/','{slash}') if nm.startswith('Net-(') else nm
cambios=0; viejas=[]
for c in r.iter('comp'):
    ref=c.get('ref'); fp=b.FindFootprintByReference(ref)
    if fp is None: continue
    lib,name=c.findtext('footprint').split(':')
    if fp.GetFPIDAsString()!=lib+':'+name:
        nuevo=pcbnew.FootprintLoad(libs[lib],name); assert nuevo is not None,(lib,name)
        nuevo.SetFPID(pcbnew.LIB_ID(lib,name)); nuevo.SetReference(ref); nuevo.SetValue(fp.GetValue())
        nuevo.SetPath(fp.GetPath()); nuevo.SetSheetname(fp.GetSheetname()); nuevo.SetSheetfile(fp.GetSheetfile())
        nuevo.SetDNP(fp.IsDNP()); nuevo.SetExcludedFromBOM(fp.IsExcludedFromBOM())
        nuevo.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
        nuevo.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c.findtext('description') or '')
        b.Add(nuevo); nuevo.SetPosition(fp.GetPosition())
        if fp.IsFlipped(): nuevo.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        nuevo.SetOrientation(fp.GetOrientation())
        nuevo.Reference().SetPosition(fp.Reference().GetPosition()); nuevo.Reference().SetTextAngle(fp.Reference().GetTextAngle())
        print('%s: huella %s -> %s:%s'%(ref,fp.GetFPIDAsString(),lib,name)); viejas.append(fp); fp=nuevo; cambios+=1  # la vieja se quita al final
    for p in fp.Pads():
        k=(ref,p.GetNumber())
        if not p.GetNumber() or k not in want: continue
        nm=esc(want[k])
        if p.GetNetname()!=nm:
            ni=b.FindNet(nm)
            if ni is None: ni=pcbnew.NETINFO_ITEM(b,nm); b.Add(ni)
            print('%s.%s: %s -> %s'%(ref,p.GetNumber(),p.GetNetname(),nm)); p.SetNet(ni); cambios+=1
for v in viejas: b.Remove(v)
b.Save(PCB); print('cambios:',cambios)
