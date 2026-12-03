"""Paso 3 de la serigrafía: aplica colocacion.json a la PCB (Python de KiCad, con KiCad cerrado).
Uso: python.exe aplicar.py <pcb> <etiquetas.json> <colocacion.json>
- Referencias: a su posición en la serigrafía; las que no caben, a F.Fab/B.Fab (siguen en el plano de ensamble).
- Conectores, botones y puntos de prueba: la referencia pasa a Fab y se agrega su función como texto de la huella.
- Textos de tablero (cara B): título, advertencia, URL y tabla de roles.
Se puede correr otra vez: borra antes lo que agregó."""
import pcbnew, sys, json
MM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
conf = json.load(open(sys.argv[2], encoding='utf-8'))
col = json.load(open(sys.argv[3], encoding='utf-8'))
SILK = {'F': pcbnew.F_SilkS, 'B': pcbnew.B_SilkS}
FAB = {'F': pcbnew.F_Fab, 'B': pcbnew.B_Fab}
MARCA = '__dash_serigrafia'   # no se imprime: solo identifica los textos que agrega este script

def formato(t, alto, lado, x, y, giro):
    t.SetTextSize(pcbnew.VECTOR2I(int(alto * MM), int(alto * MM)))
    t.SetTextThickness(int(0.15 * MM))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetLayer(SILK[lado]); t.SetMirrored(lado == 'B')
    t.SetPosition(pcbnew.VECTOR2I(int(x * MM), int(y * MM)))
    t.SetTextAngleDegrees(giro)
    try: t.SetKeepUpright(False)
    except AttributeError: pass

# limpiar lo agregado antes y los textos que se quitan de huellas
# (se junta todo y se borra al final: borrar mientras se recorre deja objetos SWIG inválidos)
por_borrar = []
for f in b.GetFootprints():
    quitar = set(conf.get('borrar_textos', {}).get(f.GetReference(), []))
    for g in [g for g in f.GraphicalItems()]:
        if g.GetClass() == 'PCB_TEXT' and g.GetLayer() in SILK.values():
            etiqueta = conf['etiquetas'].get(f.GetReference())
            if g.GetText() in quitar or g.GetText() == etiqueta or (g.GetText() == '+' and f.GetReference() in [m['ref'] for m in conf['mas']]):
                por_borrar.append((f, g))
for d in [d for d in b.GetDrawings()]:
    if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in SILK.values():
        por_borrar.append((b, d))
for dueño, g in por_borrar:
    dueño.Remove(g)

def a_fab(f):
    """La referencia sale de la serigrafía. Si la huella ya trae ${REFERENCE} en Fab, se oculta el campo
    (si no, saldría dos veces en el plano de ensamble); si no lo trae, el campo va a Fab al centro de la huella."""
    r = f.Reference(); abajo = f.GetLayer() == pcbnew.B_Cu
    tiene = any(g.GetClass() == 'PCB_TEXT' and g.GetText() == '${REFERENCE}' and g.GetLayer() == FAB['B' if abajo else 'F']
                for g in f.GraphicalItems())
    r.SetLayer(FAB['B' if abajo else 'F']); r.SetMirrored(abajo)
    if tiene: r.SetVisible(False)
    else: r.SetPosition(f.GetPosition()); r.SetVisible(True)

colocadas = set()
for s in col['textos']:
    if s['tipo'] == 'tablero':
        t = pcbnew.PCB_TEXT(b); t.SetText(s['texto']); formato(t, s['alto'], s['lado'], s['x'], s['y'], s['giro']); b.Add(t); continue
    f = b.FindFootprintByReference(s['ref']); lado = s['lado']
    if s['tipo'] == 'ref':
        r = f.Reference(); r.SetVisible(True); formato(r, s['alto'], lado, s['x'], s['y'], s['giro']); colocadas.add(s['ref'])
    else:
        t = pcbnew.PCB_TEXT(f); t.SetText(s['texto']); formato(t, s['alto'], lado, s['x'], s['y'], s['giro']); f.Add(t)
        if s['tipo'] == 'etiqueta':
            a_fab(f); colocadas.add(s['ref'])
for ref in col['sin_lugar']:
    f = b.FindFootprintByReference(ref)
    if f is None: continue
    a_fab(f)
    print('sin lugar en serigrafía, referencia a Fab:', ref)
b.Save(sys.argv[1])
print('textos aplicados:', len(col['textos']))
