# P1 seccion C (2-dic-2026): contorno a 50 x 80 mm y colocacion desde colocacion_v3.py
import pcbnew, sys, math, importlib.util
PCB, LAY = sys.argv[1], sys.argv[2]
spec=importlib.util.spec_from_file_location("lay",LAY); lay=importlib.util.module_from_spec(spec); spec.loader.exec_module(lay)
MM=pcbnew.FromMM; ToMM=pcbnew.ToMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
board=pcbnew.LoadBoard(PCB)
X0,Y0,X1,Y1=lay.BOARD; R=2.0
# contorno nuevo
for d in list(board.GetDrawings()):
    if d.GetLayer() in (pcbnew.Edge_Cuts, pcbnew.Cmts_User): board.Delete(d)
def seg(a,b,layer=pcbnew.Edge_Cuts,w=0.1):
    s=pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetLayer(layer); s.SetWidth(MM(w)); board.Add(s)
def arco(c,a,b):
    s=pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC); m=((a[0]+b[0])/2-c[0],(a[1]+b[1])/2-c[1]); k=R/math.hypot(*m)
    s.SetArcGeometry(V(*a), V(c[0]+m[0]*k, c[1]+m[1]*k), V(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
seg((X0+R,Y0),(X1-R,Y0)); seg((X1,Y0+R),(X1,Y1-R)); seg((X1-R,Y1),(X0+R,Y1)); seg((X0,Y1-R),(X0,Y0+R))
arco((X1-R,Y0+R),(X1-R,Y0),(X1,Y0+R)); arco((X1-R,Y1-R),(X1,Y1-R),(X1-R,Y1)); arco((X0+R,Y1-R),(X0+R,Y1),(X0,Y1-R)); arco((X0+R,Y0+R),(X0,Y0+R),(X0+R,Y0))
try:
    ds=board.GetDesignSettings(); ds.SetAuxOrigin(V(X0,Y1)); ds.SetGridOrigin(V(X0,Y1)); print("origen movido")
except Exception as e: print("origen NO movido:", e)
print("paso: contorno",flush=True)
# reserva del buzzer (Cmts.User)
for (a,b,c,d,txt) in lay.RESERVE:
    seg((a,b),(c,b),pcbnew.Cmts_User,0.15); seg((c,b),(c,d),pcbnew.Cmts_User,0.15); seg((c,d),(a,d),pcbnew.Cmts_User,0.15); seg((a,d),(a,b),pcbnew.Cmts_User,0.15)
    t=pcbnew.PCB_TEXT(board); t.SetText("BZ1 reservado (>= 12 mm, pieza PENDIENTE)"); t.SetLayer(pcbnew.Cmts_User); t.SetTextSize(V(0.8,0.8)); t.SetTextThickness(MM(0.12)); board.Add(t); t.SetPosition(V((a+c)/2,(b+d)/2))
print("paso: reserva",flush=True)
# zona GND al contorno nuevo
for z in board.Zones():
    if z.GetZoneName()=="GND_In1":
        o=z.Outline(); o.RemoveAllContours(); o.NewOutline()
        for (px,py) in [(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]: o.Append(MM(px),MM(py))
print("paso: zona",flush=True)
# colocacion
n=0
for fp in board.GetFootprints():
    r=fp.GetReference()
    if r in lay.P:
        x,y,t=lay.P[r]; fp.SetLocked(False); fp.SetOrientationDegrees(t); fp.SetPosition(V(x,y)); n+=1
        if r.startswith('H'): fp.SetLocked(True)
print("colocadas:",n)
# comprobacion de rotacion contra el planificador: pad 1 de J1, J4, U3
for fp in board.GetFootprints():
    if fp.GetReference() in ('J1','J4','U3','L1'):
        for p in fp.Pads():
            if p.GetNumber() in ('1',): print(fp.GetReference(),'pad1 en', round(ToMM(p.GetPosition().x),3), round(ToMM(p.GetPosition().y),3))
pcbnew.SaveBoard(PCB, board); print("guardada")
