#!/usr/bin/env bash
# Regenera hardware/export/ desde el proyecto KiCad (que está en .gitignore),
# para revisar el esquemático y la PCB sin abrir KiCad.
# Uso (desde la raíz del repo, con KiCad cerrado):  bash hardware/scripts_kicad/exportar.sh
set -euo pipefail
cd "$(dirname "$0")/../.."
K="/mnt/c/Users/aagus/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe"
SCH="$(wslpath -w hardware/dash_nodo/dash_nodo.kicad_sch)"
PCB="$(wslpath -w hardware/dash_nodo/dash_nodo.kicad_pcb)"
E=hardware/export
T=$(mktemp -d)
w() { wslpath -w "$1"; }

"$K" sch export bom --fields 'Reference,Value,Footprint,${QUANTITY},${DNP}' --labels 'Refs,Value,Footprint,Qty,DNP' -o "$(w $E/dash_nodo_bom.csv)" "$SCH" >/dev/null 2>&1
"$K" sch erc --severity-all -o "$(w $E/dash_nodo_erc.txt)" "$SCH" >/dev/null 2>&1 || true
"$K" sch export netlist --format kicadxml -o "$(w $E/dash_nodo_netlist.xml)" "$SCH" >/dev/null 2>&1
"$K" sch export pdf -o "$(w $E/dash_nodo_esquematico.pdf)" "$SCH" >/dev/null 2>&1
python3 hardware/scripts_kicad/resumen_redes.py $E/dash_nodo_netlist.xml > $E/dash_nodo_redes.txt

# PCB: DRC con planos rellenados y una imagen por cara de cobre
"$K" pcb drc --refill-zones --schematic-parity --severity-all -o "$(w $E/dash_nodo_drc.txt)" "$PCB" >/dev/null 2>&1 || true
for cara in F B; do
  "$K" pcb export svg --layers $cara.Cu,$cara.SilkS,Edge.Cuts --mode-single --exclude-drawing-sheet \
      -o "$(w $T/$cara.svg)" "$PCB" >/dev/null 2>&1
done
.venv/bin/python -W ignore - "$T" "$E" <<'PY'
import sys, pymupdf
from PIL import Image
t, e = sys.argv[1:]; k = 72/25.4; ims = []
for cara in 'FB':
    p = pymupdf.open('svg', open(f'{t}/{cara}.svg','rb').read())[0]
    r = pymupdf.Rect(99*k, 49*k, 151*k, 131*k)  # placa en (100,50)-(150,130) mm + 1 mm de margen
    p.get_pixmap(dpi=200, clip=r).save(f'{t}/{cara}.png')
    im = Image.open(f'{t}/{cara}.png')
    # la cara B se voltea para verla como desde abajo (igual que al tener la placa en la mano)
    ims.append(im.transpose(Image.FLIP_LEFT_RIGHT) if cara == 'B' else im)
c = Image.new('RGB', (sum(i.width for i in ims)+30, max(i.height for i in ims)), 'white')
x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width + 30
c.save(f'{e}/dash_nodo_pcb_ruteo.png')
PY
# Plano de ensamble: todas las referencias (capas Fab), con los pads en contorno y los DNP tachados.
# Sirve para las referencias que no cupieron en la serigrafía. Cara B espejada (vista desde abajo).
"$K" pcb export pdf --layers F.Fab,Edge.Cuts --mode-single --sketch-pads-on-fab-layers --crossout-DNP-footprints-on-fab-layers --exclude-value \
    --black-and-white -o "$(w $T/ens_F.pdf)" "$PCB" >/dev/null 2>&1
"$K" pcb export pdf --layers B.Fab,Edge.Cuts --mode-single --sketch-pads-on-fab-layers --crossout-DNP-footprints-on-fab-layers --exclude-value \
    --black-and-white --mirror -o "$(w $T/ens_B.pdf)" "$PCB" >/dev/null 2>&1
.venv/bin/python -W ignore - "$T" "$E" <<'PY'
import sys, pymupdf
t, e = sys.argv[1:]; k = 72 / 25.4
out = pymupdf.open()
for cara in 'FB':
    src = pymupdf.open(f'{t}/ens_{cara}.pdf'); pg = src[0]
    # recorte a la placa con 3 mm de margen; en la B espejada la placa queda reflejada en x dentro de la hoja
    x0, x1 = (97, 153) if cara == 'F' else (pg.rect.width / k - 153, pg.rect.width / k - 97)
    pg.set_cropbox(pymupdf.Rect(x0 * k, 47 * k, x1 * k, 133 * k))
    out.insert_pdf(src)
out.save(f'{e}/dash_nodo_ensamble.pdf')
PY
rm -rf "$T"
echo "ERC:  $(grep -c '^\[' $E/dash_nodo_erc.txt) avisos"
grep -E '^\*\* Found' $E/dash_nodo_drc.txt
