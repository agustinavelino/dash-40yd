# Ruteo (2-dic-2026): planos internos y pre-ruteo bloqueado de la etapa del TPS63021 (SLVS916I, 10.1/10.2:
# lazo de entrada C2/C3/C19-VIN-PGND corto, salida C20-C22 junto a VOUT, inductor con pistas cortas y anchas).
# Despues corre Freerouting para el resto. Auditoria, seccion 22.
# Uso: python.exe preruteo_energia.py <pcb>
import pcbnew, sys
PCB=sys.argv[1]; b=pcbnew.LoadBoard(PCB)
MM=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(MM(x),MM(y))
# 1) In1 = GND y In2 = +3V3, los dos como capa "power" para que el autorruteador no trace pistas adentro
b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER); b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
if not any(z.GetLayer()==pcbnew.In2_Cu for z in b.Zones()):
    gnd=[z for z in b.Zones() if z.GetLayer()==pcbnew.In1_Cu][0]
    z=pcbnew.ZONE(b); z.SetLayer(pcbnew.In2_Cu); z.SetNet(b.FindNet('+3V3'))
    ol=z.Outline(); ol.NewOutline()
    for x,y in ((100,50),(150,50),(150,130),(100,130)): ol.Append(MM(x),MM(y))
    z.SetLocalClearance(gnd.GetLocalClearance()); z.SetPadConnection(gnd.GetPadConnection())
    z.SetMinThickness(gnd.GetMinThickness()); z.SetZoneName('PWR_3V3'); b.Add(z); print('zona +3V3 en In2')
F=pcbnew.F_Cu
def pista(net,pts,w):
    ni=b.FindNet(net); assert ni, net
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(MM(w)); t.SetLayer(F); t.SetNet(ni); t.SetLocked(True); b.Add(t)
def via(net,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu)
    v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
# VBB (entrada): C3.1 -> C2.1 -> barra a y 81.1 -> pines 10-13 (y 82.55); C19.1 a la misma barra
# (la barra no baja junto a C2: el pad 2 de L1 llega hasta (129.4, 81.5); se cierra en diagonal hacia C2)
pista('VBB',[(131.2,79.95),(129.0,79.95)],1.0)
pista('VBB',[(129.0,80.2),(128.2,81.0),(125.0,81.0)],0.8)
pista('VBB',[(122.96,78.8),(122.96,81.0),(125.0,81.0)],0.8)
for x in (125.0,125.5,126.0,126.5): pista('VBB',[(x,81.0),(x,82.55)],0.25)
# Nodo L1 (pines 8/9, arriba) -> pad 2 de L1 (arriba); nodo L2 (pines 6/7, abajo) -> pad 1 de L1 (abajo)
pista('Net-(L1-Pad2)',[(127.0,82.55),(127.5,82.55)],0.25); pista('Net-(L1-Pad2)',[(127.5,82.55),(130.5,82.45)],0.8)
pista('Net-(L1-Pad1)',[(127.0,85.45),(127.5,85.45)],0.25); pista('Net-(L1-Pad1)',[(127.5,85.45),(130.5,85.55)],0.8)
# +3V3 (salida): pines 3-5 -> barra a y 86.9 -> C20.1 y C21.1; C22.1 por via al plano de In2
for x in (125.5,126.0,126.5): pista('+3V3',[(x,85.45),(x,86.9)],0.25)
pista('+3V3',[(122.55,86.9),(126.55,86.9)],0.8)
pista('+3V3',[(122.55,86.9),(122.55,88.5)],0.8); pista('+3V3',[(126.55,86.9),(126.55,88.5)],0.8)
via('+3V3',123.8,86.9); via('+3V3',130.55,90.0); pista('+3V3',[(130.55,88.5),(130.55,90.0)],0.8)
# GND: pin 2 al pad expuesto; dos vias a In1 junto a cada pad de tierra de los capacitores de la etapa
pista('GND',[(125.0,85.45),(125.0,84.46)],0.25)
for (x,y,dx,dy) in ((129.0,78.05,0,-1.1),(131.2,78.05,0,-1.1),(126.04,78.8,1.25,0),(124.45,88.5,0,1.2),(128.45,88.5,0,1.2),(132.45,88.5,0,1.2),(122.0,85.28,-1.0,0)):
    pista('GND',[(x,y),(x+dx,y+dy)],0.6); via('GND',x+dx,y+dy)
    if dx==0: x2,y2=x+dx+(0.75 if x<132 else -0.75),y+dy
    else: x2,y2=x+dx,y+dy+0.75
    via('GND',x2,y2); pista('GND',[(x+dx,y+dy),(x2,y2)],0.6)
# --- Camino principal de la bateria (auditoria 22): corto y ancho, para no sumar resistencia a la cadena de la seccion 18
def pistaL(net,pts,w,capa):
    ni=b.FindNet(net); assert ni, net
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(MM(w)); t.SetLayer(capa); t.SetNet(ni); t.SetLocked(True); b.Add(t)
Bc=pcbnew.B_Cu
# VBAT: J1.1 -> por arriba de Q1 -> Q1.3 (drain)
pista('VBAT',[(109.3,77.3),(110.2,76.4),(110.2,73.9),(113.94,73.9),(113.94,76.0)],0.8)
# Q1.S -> por debajo de Q1 -> F1.1
pista('Net-(Q1-S)',[(112.06,76.95),(112.06,77.75),(115.2,77.75),(116.1,76.9)],0.8)
# BATP: F1.2 -> 2 vias -> B.Cu recta -> 2 vias -> Q7.3 (source del load sharing)
pista('BATP',[(119.1,76.0),(119.1,77.9),(119.9,77.9)],1.0); via('BATP',119.1,77.9); via('BATP',119.9,77.9)
pistaL('BATP',[(119.1,77.9),(119.9,77.9),(119.9,93.2),(115.3,94.2),(114.44,94.2)],1.0,Bc)
via('BATP',114.44,94.2); via('BATP',115.3,94.2); pista('BATP',[(115.3,94.2),(114.44,94.2),(114.44,95.8)],0.8)
# VPATH: Q7.2 -> J2.1
pista('VPATH',[(112.3,96.75),(110.6,96.75),(110.6,88.0),(109.3,88.0)],1.0)
# VSYS: J2.2 -> via -> B.Cu por debajo de J2/J1 -> via -> R4.1
pista('VSYS',[(109.3,90.3),(109.5,91.4)],0.8); via('VSYS',109.5,91.4)
pistaL('VSYS',[(109.5,91.4),(109.5,80.0),(111.6,73.8),(120.4,73.8),(120.84,73.3)],1.0,Bc)
via('VSYS',120.84,73.3); pista('VSYS',[(120.84,73.3),(120.84,74.9)],1.0)
# VBB: R4.2 -> C19.1
pista('VBB',[(123.76,74.9),(123.2,77.8)],1.0)
# BAT-: J1.2 -> R1.1 -> Q2.1 (source 1); Q2.3 (source 2) -> 2 vias a GND
pista('BAT-',[(109.3,79.3),(111.8,79.3),(111.8,81.35),(112.36,81.35)],0.8)
pista('GND',[(112.36,83.25),(110.9,83.25),(110.9,84.05)],0.6); via('GND',110.9,83.25); via('GND',110.9,84.05)
b.Save(PCB); print('guardado')
