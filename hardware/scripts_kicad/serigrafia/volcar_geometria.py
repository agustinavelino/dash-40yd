"""Paso 1 de la serigrafía: vuelca a JSON la geometría que estorba a los textos.
Corre con el Python de KiCad:  python.exe volcar_geometria.py <pcb> <etiquetas.json> <salida.json>
etiquetas.json: {"etiquetas": {ref: texto}, "textos": [cadenas a medir con su alto]}"""
import pcbnew, sys, json
MM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
conf = json.load(open(sys.argv[2], encoding='utf-8'))
LADOS = {'F': (pcbnew.F_Cu, pcbnew.F_Mask, pcbnew.F_SilkS, pcbnew.F_CrtYd),
         'B': (pcbnew.B_Cu, pcbnew.B_Mask, pcbnew.B_SilkS, pcbnew.B_CrtYd)}

def polys(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        out.append([(o.CPoint(j).x / MM, o.CPoint(j).y / MM) for j in range(o.PointCount())])
    return out

def forma(item, capa, holgura):
    ps = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(ps, capa, int(holgura * MM), int(0.005 * MM), pcbnew.ERROR_OUTSIDE)
    return polys(ps)

def medir(texto, alto):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(texto); t.SetTextSize(pcbnew.VECTOR2I(int(alto * MM), int(alto * MM)))
    t.SetTextThickness(int(0.15 * MM)); t.SetTextAngleDegrees(0)
    t.SetPosition(pcbnew.VECTOR2I(0, 0)); t.SetLayer(pcbnew.F_SilkS)
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(ps, pcbnew.F_SilkS, 0, int(0.005 * MM), pcbnew.ERROR_OUTSIDE)
    bb = ps.BBox()   # tinta real del trazo, no la caja de renglón
    # ancho, alto y desplazamiento del centro de la tinta respecto al ancla del texto
    return (bb.GetWidth() / MM, bb.GetHeight() / MM,
            (bb.GetLeft() + bb.GetRight()) / 2 / MM, (bb.GetTop() + bb.GetBottom()) / 2 / MM)

salida = {'huellas': [], 'vias': [], 'medidas': {}}
for f in b.GetFootprints():
    lado = 'B' if f.GetLayer() == pcbnew.B_Cu else 'F'
    h = {'ref': f.GetReference(), 'lado': lado, 'pos': (f.GetPosition().x / MM, f.GetPosition().y / MM),
         'oculta': not f.Reference().IsVisible(), 'pads': {'F': [], 'B': []}, 'silk': {'F': [], 'B': []},
         'patio': {'F': [], 'B': []}, 'pads_caja': None,
         'pads_num': {p.GetNumber(): (p.GetPosition().x / MM, p.GetPosition().y / MM) for p in f.Pads()}}
    xs, ys = [], []
    for p in f.Pads():
        for L, (cu, mask, silk, crt) in LADOS.items():
            if p.IsOnLayer(mask) or (p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH):
                h['pads'][L] += forma(p, cu, 0.15)     # 0.15 mm pad-serigrafía (JLCPCB)
        bb = p.GetBoundingBox(); xs += [bb.GetLeft() / MM, bb.GetRight() / MM]; ys += [bb.GetTop() / MM, bb.GetBottom() / MM]
    if xs: h['pads_caja'] = (min(xs), min(ys), max(xs), max(ys))
    for g in f.GraphicalItems():
        for L, (cu, mask, silk, crt) in LADOS.items():
            if g.GetLayer() == silk and g.GetClass() != 'PCB_TEXT':
                h['silk'][L] += forma(g, silk, 0.1)    # 0.1 mm entre trazos de serigrafía
    # courtyard relleno (el polígono que arma KiCad, no las líneas sueltas)
    f.BuildCourtyardCaches()
    for L, (cu, mask, silk, crt) in LADOS.items():
        h['patio'][L] = polys(f.GetCourtyard(crt))
    # textos de usuario de la huella que se quedan (no referencia/valor)
    h['textos_usuario'] = [(g.GetText(), b.GetLayerName(g.GetLayer())) for g in f.GraphicalItems() if g.GetClass() == 'PCB_TEXT']
    for L, (cu, mask, silk, crt) in LADOS.items():
        for g in f.GraphicalItems():
            if g.GetClass() == 'PCB_TEXT' and g.GetLayer() == silk and g.GetText() not in conf.get('borrar_textos', {}).get(f.GetReference(), []):
                h['silk'][L] += forma(g, silk, 0.1)
    salida['huellas'].append(h)
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        salida['vias'].append((t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2))
for ref, texto in conf['etiquetas'].items():
    salida['medidas'][texto + '@1.0'] = medir(texto, 1.0)
for texto, alto in conf['textos']:
    salida['medidas'][f'{texto}@{alto}'] = medir(texto, alto)
for f in b.GetFootprints():
    salida['medidas'][f.GetReference() + '@1.0'] = medir(f.GetReference(), 1.0)
bb = b.GetBoardEdgesBoundingBox()
salida['placa'] = (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)
json.dump(salida, open(sys.argv[3], 'w', encoding='utf-8'))
print(len(salida['huellas']), 'huellas,', len(salida['vias']), 'vías, placa', salida['placa'])
