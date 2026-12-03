# R1 (2-dic-2026, decision del usuario): R19 y la fuente de Q5 (hoja 4_sensor) y R29 (hoja 1_power) pasan de +3V3 a
# 3V3_MOD, el lado del modulo de R14. Con R14 abierta ya no alimentan al modulo por GPIO27/GPIO35. Auditoria, seccion 21.
# Reemplaza el simbolo de energia +3V3 en (x, y) por una etiqueta global 3V3_MOD apuntando hacia arriba.
# Uso: python3 dominio_modulo.py <carpeta del proyecto>
import re, sys, uuid, os
D=sys.argv[1]
def bloque(s,j):
    d=0
    for k in range(j,len(s)):
        if s[k]=='(':d+=1
        elif s[k]==')':
            d-=1
            if d==0: return k+1
ETQ='''	(global_label "3V3_MOD"
		(shape input)
		(at {x} {y} 90)
		(fields_autoplaced yes)
		(effects
			(font
				(size 1.27 1.27)
			)
			(justify left)
		)
		(uuid "{u}")
		(property "Intersheetrefs" "${{INTERSHEET_REFS}}"
			(at {x} {y} 90)
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
				(justify left)
			)
		)
	)
'''
for f,(x,y) in [('sensor.kicad_sch',('104.14','63.5')),('energy.kicad_sch',('167.64','52.07'))]:
    p=os.path.join(D,f); s=open(p,encoding='utf-8').read()
    m=re.search(r'\n\t\(symbol\n\t\t\(lib_id "power:\+3V3"\)\n\t\t\(at %s %s 0\)'%(re.escape(x),re.escape(y)),s); assert m,(f,x,y)
    j=m.start()+1; k=bloque(s,j)
    s=s[:j]+ETQ.format(x=x,y=y,u=uuid.uuid4())+s[k+1:].lstrip('\n')
    open(p,'w',encoding='utf-8').write(s); print(f,': +3V3 en',x,y,'-> 3V3_MOD')
