"""Resumen legible de la netlist XML de KiCad (hardware/export/dash_nodo_redes.txt).
Uso: python3 resumen_redes.py dash_nodo_netlist.xml > dash_nodo_redes.txt
Componentes: ref | valor | símbolo | huella | hoja | campos extra. Redes: pin(función/tipo)."""
import sys, re, datetime
import xml.etree.ElementTree as ET

def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]

r = ET.parse(sys.argv[1]).getroot()
hoy = datetime.date.today()
print(f'# Resumen legible de dash_nodo_netlist.xml (generado el {hoy.day}-'
      f'{["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"][hoy.month-1]}-{hoy.year}). '
      'Componentes: ref | valor | símbolo | huella | hoja. Redes: pin(función/tipo).')
print('== COMPONENTES')
for c in sorted(r.find('components'), key=lambda c: natural(c.get('ref'))):
    ls = c.find('libsource')
    hoja = c.find('sheetpath').get('names') if c.find('sheetpath') is not None else ''
    extra = {f.get('name'): f.text for f in c.iter('field')
             if f.get('name') not in ('Footprint', 'Description') and f.text not in (None, '', '~')}
    fp = c.findtext('footprint')
    print(f"{c.get('ref')} | {c.findtext('value')} | {ls.get('lib')}:{ls.get('part')} | {fp} | {hoja} | {extra}")
print('== REDES')
for n in sorted(r.find('nets'), key=lambda n: natural(n.get('name'))):
    nodos = sorted(n.iter('node'), key=lambda x: natural(x.get('ref') + '.' + x.get('pin')))
    print(n.get('name'), ':', ' '.join(
        f"{x.get('ref')}.{x.get('pin')}({x.get('pinfunction') or ''}/{x.get('pintype')})" for x in nodos))
