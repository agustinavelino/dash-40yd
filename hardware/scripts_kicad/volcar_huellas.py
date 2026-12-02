# P1 (2-dic-2026): vuelca courtyard y pads de cada huella de la PCB a JSON para planificador.py.
# Mide cada huella con rotacion 0 (en memoria; no guarda), porque planificador.py aplica la rotacion de colocacion_v3.py.
# Uso: python.exe volcar_huellas.py <pcb> <salida.json>
import pcbnew, json, sys
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM; out={}
for fp in b.GetFootprints():
    rot=fp.GetOrientationDegrees(); fp.SetOrientationDegrees(0); o=fp.GetPosition()
    cy=fp.GetCourtyard(pcbnew.F_CrtYd)
    bb=cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    out[fp.GetReference()]={"fp":fp.GetFPIDAsString(),"val":fp.GetValue(),"rot":rot,"dnp":fp.IsDNP(),
      "cy":[T(bb.GetLeft()-o.x),T(bb.GetTop()-o.y),T(bb.GetRight()-o.x),T(bb.GetBottom()-o.y)],
      "pads":[[p.GetNumber(),round(T(p.GetPosition().x-o.x),3),round(T(p.GetPosition().y-o.y),3),p.GetNetname()] for p in fp.Pads() if p.GetNumber()]}
json.dump(out,open(sys.argv[2],'w'),indent=0); print(len(out),"huellas")
