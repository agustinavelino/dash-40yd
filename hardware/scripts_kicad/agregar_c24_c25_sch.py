# P1 (2-dic-2026): agrega C24 (3V3_MOD) y C25 (VBB), bulk THT de reserva, DNP, en la hoja 1_power.
# Clona C5, su GND y sus etiquetas, y los desplaza. Auditoria, seccion 19. Uso: python3 agregar_c24_c25_sch.py energy.kicad_sch
import re, sys, uuid
f=sys.argv[1]; s=open(f,encoding='utf-8').read()
assert '"C24"' not in s, "C24 ya existe"
def blocks(kind):
    for m in re.finditer(r'\n\t\(%s\b'%kind,s):
        j=m.start()+1; d=0
        for k in range(j,len(s)):
            if s[k]=='(':d+=1
            elif s[k]==')':
                d-=1
                if d==0: yield s[j:k+1]; break
def one(kind,pat):
    b=[x for x in blocks(kind) if pat in x]; assert len(b)==1,(kind,pat,len(b)); return b[0]
def shift(b,dx,dy):
    return re.sub(r'\(at ([-\d.]+) ([-\d.]+)',lambda m:'(at %s %s'%(fmt(float(m.group(1))+dx),fmt(float(m.group(2))+dy)),b)
fmt=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
newu=lambda b: re.sub(r'\(uuid "[^"]+"\)',lambda m:'(uuid "%s")'%uuid.uuid4(),b)
C5=one('symbol','(property "Reference" "C5"'); G5=one('symbol','(at 125.73 57.15 0)')
L5=one('global_label','"3V3_MOD"\n\t\t(shape input)\n\t\t(at 125.73 48.26'); LV=one('global_label','(at 231.14 110.49 0)')
def cap(ref,val,x,y,pwr):
    c=shift(C5,x-125.73,y-53.34).replace('"C5"','"%s"'%ref).replace('"470uF 6.3V"','"%s"'%val)
    c=c.replace('"Capacitor_Tantalum_SMD:CP_EIA-7343-40_Kemet-Y"','"Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"').replace('(dnp no)','(dnp yes)')
    g=shift(G5,x-125.73,y-53.34); g=re.sub(r'#PWR\d+',pwr,g)
    return newu(c),newu(g)
def wire(x,y1,y2):
    return '\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'%(fmt(x),fmt(y1),fmt(x),fmt(y2),uuid.uuid4())
def nota(t,x,y):
    return '\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'%(t,fmt(x),fmt(y),uuid.uuid4())
out=[]
# C24: a la derecha de C5, mismo riel 3V3_MOD
c,g=cap('C24','470uF 10V',147.32,53.34,'#PWR063'); out+= [c,g,newu(shift(L5,147.32-125.73,0)),wire(147.32,48.26,49.53)]
# C25: debajo de C19, en VBB (etiqueta global; la hoja no tiene lugar a la derecha de C19)
c,g=cap('C25','470uF 16V',265.43,135.89,'#PWR064')
lv=newu(shift(LV,265.43-231.14,130.81-110.49))
out+= [c,g,lv,wire(265.43,130.81,132.08)]
out.append(nota('C24, C25: spare bulk, THT radial D8 P3.5, DNP. Body on the BOTTOM side.',139.7,35.56))
out.append(nota('Solder only if 3V3_MOD dips below 3.1 V on the first board (E1, TP7).',139.7,38.1))
k=s.rindex('\n\t(embedded_fonts') if '\n\t(embedded_fonts' in s else s.rstrip().rindex('\n)')  # la hoja del usuario no trae embedded_fonts
s=s[:k+1]+''.join(x if x.startswith('\t') else '\t'+x for x in out).replace(')\t(',')\n\t(')+('' if out[-1].endswith('\n') else '\n')+s[k+1:]
open(f,'w',encoding='utf-8').write(s); print('ok')
