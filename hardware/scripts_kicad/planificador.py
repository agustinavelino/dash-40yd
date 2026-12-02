# P1 seccion C (2-dic-2026). Uso: .venv/bin/python planificador.py fps.json colocacion_v3.py salida.png (fps.json sale de la PCB con pcbnew)
# Nota (2-dic-2026): los courtyards circulares (BZ1) se tratan como su caja; BZ1-U4 sale como choque falso. Manda el DRC de KiCad.
# Planificador de colocacion: courtyard rotado, choques, orilla y dibujo con ratsnest (MST por red)
import json, math, sys, importlib.util
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
D=json.load(open(sys.argv[1])); spec=importlib.util.spec_from_file_location("lay",sys.argv[2]); lay=importlib.util.module_from_spec(spec); spec.loader.exec_module(lay)
P=lay.P; X0,Y0,X1,Y1=lay.BOARD; OUT=sys.argv[3]
def rot(x,y,t):
    c,s=math.cos(math.radians(t)),math.sin(math.radians(t)); return (x*c+y*s, -x*s+y*c)
def box(r):
    x,y,t=P[r]; c=D[r]['cy']; pts=[rot(a,b,t) for a in (c[0],c[2]) for b in (c[1],c[3])]
    return (x+min(p[0] for p in pts), y+min(p[1] for p in pts), x+max(p[0] for p in pts), y+max(p[1] for p in pts))
def pads(r):
    x,y,t=P[r]; return [(p[0], *[a+b for a,b in zip((x,y),rot(p[1],p[2],t))], p[3]) for p in D[r]['pads']]
falt=[r for r in D if r not in P]; print("sin colocar:",falt)
B={r:box(r) for r in P}
ch=[]
rs=sorted(P)
for i,a in enumerate(rs):
    for b in rs[i+1:]:
        A,Bb=B[a],B[b]
        if A[0]<Bb[2]-1e-6 and Bb[0]<A[2]-1e-6 and A[1]<Bb[3]-1e-6 and Bb[1]<A[3]-1e-6:
            if a[0]=='H' or b[0]=='H':  # agujeros: courtyard circular
                h,o=(a,b) if a[0]=='H' else (b,a); hx,hy=P[h][0],P[h][1]; O=B[o]
                cx=min(max(hx,O[0]),O[2]); cy=min(max(hy,O[1]),O[3])
                if math.hypot(cx-hx,cy-hy)>=3.48: continue
            ch.append((a,b))
print("choques:",ch)
fuera=[r for r in P if r not in getattr(lay,'EDGE_OK',[]) and (B[r][0]<X0-1e-6 or B[r][1]<Y0-1e-6 or B[r][2]>X1+1e-6 or B[r][3]>Y1+1e-6)]
print("fuera de la placa:",fuera)
fig,ax=plt.subplots(figsize=(10,10*(Y1-Y0+6)/(X1-X0+6)))
ax.add_patch(Rectangle((X0,Y0),X1-X0,Y1-Y0,fill=False,lw=2,ec='k'))
for r in P:
    b=B[r]; col='tab:red' if any(r in c for c in ch) else ('0.6' if D[r]['dnp'] else 'tab:blue')
    if r[0]=='H': ax.add_patch(Circle((P[r][0],P[r][1]),3.48,fill=False,ec='0.4'))
    else: ax.add_patch(Rectangle((b[0],b[1]),b[2]-b[0],b[3]-b[1],fill=False,ec=col,lw=0.8))
    ax.text((b[0]+b[2])/2,(b[1]+b[3])/2,r,ha='center',va='center',fontsize=5.5 if b[2]-b[0]<4 else 7)
    for n,px,py,net in pads(r):
        ax.plot(px,py,'.',ms=1.5,color='k')
for (x0,y0,x1,y1,txt) in getattr(lay,'RESERVE',[]):
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec='tab:green',ls='--')); ax.text((x0+x1)/2,(y0+y1)/2,txt,color='tab:green',ha='center',fontsize=7)
# ratsnest
nets={}
for r in P:
    for n,px,py,net in pads(r):
        if net and not net.startswith('unconnected') and net!='GND': nets.setdefault(net,[]).append((px,py))
tot=0
for net,pts in nets.items():
    pts=list(dict.fromkeys(pts)); used=[pts[0]]; rest=pts[1:]
    while rest:
        best=min(((math.dist(a,b),a,b) for a in used for b in rest)); tot+=best[0]
        ax.plot([best[1][0],best[2][0]],[best[1][1],best[2][1]],lw=0.4,color='tab:orange' if net in lay.POWER else 'tab:purple',alpha=0.7)
        used.append(best[2]); rest.remove(best[2])
print("largo total del ratsnest (sin GND): %.0f mm"%tot)
ax.set_xlim(X0-3,X1+3); ax.set_ylim(Y1+3,Y0-3); ax.set_aspect('equal'); ax.grid(lw=0.2)
plt.savefig(OUT,dpi=170,bbox_inches='tight')
