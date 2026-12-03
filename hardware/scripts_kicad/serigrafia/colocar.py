"""Paso 2 de la serigrafía: elige dónde va cada texto (WSL, con numpy y PIL del .venv).
Uso: .venv/bin/python colocar.py <geo.json> <etiquetas.json> <colocacion.json>
Rasteriza a 0.05 mm lo que no se puede tapar: pads + 0.15 mm (mínimo de JLCPCB), trazos de serigrafía
+ 0.1 mm y 0.4 mm de orilla. Cada texto va en la posición libre con menor costo: distancia a sus pads,
quedar bajo el cuerpo de una pieza (patio), pasar sobre vías (están tapadas), girarlo, o quedar
más cerca de otra pieza que de la suya."""
import sys, json, numpy as np
from PIL import Image, ImageDraw

geo = json.load(open(sys.argv[1], encoding='utf-8'))
conf = json.load(open(sys.argv[2], encoding='utf-8'))
R = 0.05                                   # mm por celda
x0, y0, x1, y1 = geo['placa']
NX, NY = int(round((x1 - x0) / R)) + 1, int(round((y1 - y0) / R)) + 1
ORILLA, ESPACIO = 0.4, 0.5                 # orilla de placa; entre textos (0.5 para que se lean como palabras separadas)
med = geo['medidas']
H = {h['ref']: h for h in geo['huellas']}

def c(x, y): return ((x - x0) / R, (y - y0) / R)

def lienzo(): return Image.new('L', (NX, NY), 0)

def a_np(im): return (np.array(im) > 0).astype(np.int32)

def integral(m):
    I = np.zeros((m.shape[0] + 1, m.shape[1] + 1), np.int64)
    I[1:, 1:] = m.cumsum(0).cumsum(1); return I

def patio_de(h, L):
    im = lienzo(); d = ImageDraw.Draw(im)
    for p in h['patio'][L]:
        if len(p) > 2: d.polygon([c(*q) for q in p], fill=1)
    return a_np(im)

# --- máscaras por cara ---
duro, vias, patio = {}, {}, {}
for L in 'FB':
    im = lienzo(); d = ImageDraw.Draw(im)
    for h in geo['huellas']:
        for p in h['pads'][L] + h['silk'][L]:
            if len(p) > 2: d.polygon([c(*q) for q in p], fill=1)
    m = a_np(im)
    # orilla y esquinas redondeadas (R 2 mm)
    yy, xx = np.mgrid[0:NY, 0:NX]; X = x0 + xx * R; Y = y0 + yy * R
    fuera = (X < x0 + 0.05 + ORILLA) | (X > x1 - 0.05 - ORILLA) | (Y < y0 + 0.05 + ORILLA) | (Y > y1 - 0.05 - ORILLA)
    rc = 2.0
    for cx, cy in [(x0 + .05 + rc, y0 + .05 + rc), (x1 - .05 - rc, y0 + .05 + rc), (x0 + .05 + rc, y1 - .05 - rc), (x1 - .05 - rc, y1 - .05 - rc)]:
        esq = (np.abs(X - cx) <= rc) & (np.abs(Y - cy) <= rc) & ((X - cx) * np.sign(cx - (x0 + x1) / 2) > 0) & ((Y - cy) * np.sign(cy - (y0 + y1) / 2) > 0)
        fuera |= esq & (np.hypot(X - cx, Y - cy) > rc - ORILLA)
    duro[L] = m | fuera
    im = lienzo(); d = ImageDraw.Draw(im)
    for vx, vy, r in geo['vias']:
        (a, b_), (e, f) = c(vx - r, vy - r), c(vx + r, vy + r); d.ellipse([a, b_, e, f], fill=1)
    vias[L] = integral(a_np(im))
    pm = np.zeros((NY, NX), np.int32)
    for h in geo['huellas']:
        pm += patio_de(h, L)
    patio[L] = pm
    duro[L] = duro[L] | (pm > 0)   # bajo el cuerpo de una pieza el texto queda tapado al ensamblar

def caja_patio(h, L):
    bs = h['patio'][L]
    if not bs: return None
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))

def dist_caja(cx, cy, w, h_, caja):
    """distancia entre el rectángulo del texto (centro cx,cy) y una caja (arrays)."""
    dx = np.maximum(0, np.maximum(caja[0] - (cx + w / 2), (cx - w / 2) - caja[2]))
    dy = np.maximum(0, np.maximum(caja[1] - (cy + h_ / 2), (cy - h_ / 2) - caja[3]))
    return np.hypot(dx, dy)

cajas = {L: [(h['ref'], h['pads_caja']) for h in geo['huellas'] if h['pads_caja'] and (h['lado'] == L or any(h['pads'][L]))] for L in 'FB'}

_pp = {}
def candidatos(texto, alto, L, ancla, propia, ref, extra=2.5, giros=(0, 90), eje=None, tol=0.15):
    """devuelve lista (costo, cx, cy, giro, w, h) de posiciones libres."""
    w0, h0 = med[f'{texto}@{alto}'][:2]
    I = integral(duro[L]); Ip = integral(patio[L])
    # patio propio (para no contarlo como "otra pieza")
    if ref not in _pp: _pp[ref] = integral(patio_de(H[ref], L)) if ref in H else integral(np.zeros((NY, NX), np.int32))
    Ipp = _pp[ref]
    res = []
    for g in giros:
        w, h_ = (w0, h0) if g == 0 else (h0, w0)
        hw, hh = int(np.ceil(w / 2 / R)), int(np.ceil(h_ / 2 / R))
        ax0, ay0, ax1, ay1 = ancla
        xs = np.arange(ax0 - w / 2 - extra, ax1 + w / 2 + extra, 0.1)
        ys = np.arange(ay0 - h_ / 2 - extra, ay1 + h_ / 2 + extra, 0.1)
        CX, CY = np.meshgrid(xs, ys)
        i = np.round((CX - x0) / R).astype(int); j = np.round((CY - y0) / R).astype(int)
        ok = (i - hw >= 0) & (i + hw + 1 < NX) & (j - hh >= 0) & (j + hh + 1 < NY)
        i = np.clip(i, hw, NX - hw - 2); j = np.clip(j, hh, NY - hh - 2)
        def suma(II): return II[j + hh + 1, i + hw + 1] - II[j - hh, i + hw + 1] - II[j + hh + 1, i - hw] + II[j - hh, i - hw]
        libre = ok & (suma(I) == 0)
        if eje == 'x': libre &= np.abs(CX - (ax0 + ax1) / 2) <= tol   # centrado sobre la pieza
        if eje == 'y': libre &= np.abs(CY - (ay0 + ay1) / 2) <= tol   # a la altura de la pieza
        if not libre.any(): continue
        area = (2 * hh + 1) * (2 * hw + 1)
        propio = suma(Ipp) / area
        otros = (suma(Ip) - suma(Ipp)) / area
        v = suma(vias[L]) / area
        costo = dist_caja(CX, CY, w, h_, propia) + 3.0 * propio + 4.0 * otros + 1.5 * v + (0.4 if g else 0)
        # ambigüedad: otra pieza más cerca del texto que la propia
        dp = dist_caja(CX, CY, w, h_, propia)
        dmin = np.full(CX.shape, np.inf)
        for r2, cj in cajas[L]:
            if r2 == ref: continue
            if cj[0] > ax1 + 8 or cj[2] < ax0 - 8 or cj[1] > ay1 + 8 or cj[3] < ay0 - 8: continue
            dmin = np.minimum(dmin, dist_caja(CX, CY, w, h_, cj))
        costo = costo + 3.0 * (dmin + 0.3 < dp)
        for k in np.flatnonzero(libre):
            res.append((float(costo.flat[k]), float(CX.flat[k]), float(CY.flat[k]), g, w, h_))
    res.sort()
    return res

def ocupar(L, cx, cy, w, h_):
    (i0, j0), (i1, j1) = c(cx - w / 2 - ESPACIO, cy - h_ / 2 - ESPACIO), c(cx + w / 2 + ESPACIO, cy + h_ / 2 + ESPACIO)
    duro[L][max(0, int(j0)):int(np.ceil(j1)) + 1, max(0, int(i0)):int(np.ceil(i1)) + 1] = 1

def ancla_de(texto, alto, cx, cy, g, espejo):
    """posición del ancla del texto en KiCad a partir del centro de la tinta."""
    dx, dy = med[f'{texto}@{alto}'][2:]
    if espejo: dx = -dx
    if g == 90: dx, dy = dy, -dx
    return cx - dx, cy - dy

# --- trabajos ---
trabajos = []
for h in geo['huellas']:
    if h['oculta'] or h['ref'].startswith('H'): continue
    L = h['lado']; texto = conf['etiquetas'].get(h['ref'], h['ref'])
    trabajos.append({'ref': h['ref'], 'tipo': 'etiqueta' if h['ref'] in conf['etiquetas'] else 'ref',
                     'texto': texto, 'lado': L, 'ancla': h['pads_caja']})
for m in conf['mas']:
    h = H[m['ref']]
    trabajos.append({'ref': m['ref'], 'tipo': 'mas', 'texto': m['texto'], 'lado': m['lado'], 'ancla': None, 'pad': m['pad']})
geo_pads = json.load(open(sys.argv[1], encoding='utf-8'))
salida, sin_lugar = [], []

# 1) bloques de la cara B primero (los más grandes)
for bl in conf['bloques_B']:
    if 'lineas' in bl:
        filas = [(t, a, med[f'{t}@{a}'][0], med[f'{t}@{a}'][1]) for t, a in bl['lineas']]
        W = max(f[2] for f in filas); Hh = sum(f[3] for f in filas) + 0.6 * (len(filas) - 1)
    else:
        a = bl['alto']; tab = bl['tabla']
        anchos = [max(med[f'{fila[k]}@{a}'][0] for fila in tab) for k in range(3)]
        W = sum(anchos) + 2 * 1.2; paso = 1.6; Hh = paso * (len(tab) - 1) + 1.16
    texto_falso = f'__bloque_{bl["nombre"]}'
    med[f'{texto_falso}@0'] = (W, Hh, 0, 0)
    cand = candidatos(texto_falso, 0, 'B', (x0, y0, x1, y1), (x0, y0, x1, y1), None, extra=-0.0, giros=(0,))
    # el costo de distancia no sirve aquí: se queda el que menos tapa (patios y vías) y más centrado en x
    cand = [(k[0] + 0.05 * abs(k[1] - (x0 + x1) / 2), *k[1:]) for k in cand]
    cand.sort()
    if not cand: sin_lugar.append(bl['nombre']); continue
    _, cx, cy, g, w, h_ = cand[0]; ocupar('B', cx, cy, w, h_)
    top = cy - Hh / 2; izq = cx - W / 2
    if 'lineas' in bl:
        for t, a, wt, ht in filas:
            yc = top + ht / 2; ax, ay = ancla_de(t, a, cx, yc, 0, True)
            salida.append({'tipo': 'tablero', 'texto': t, 'lado': 'B', 'x': ax, 'y': ay, 'giro': 0, 'alto': a}); top += ht + 0.6
    else:
        for r_, fila in enumerate(tab):
            xc = izq
            for k, t in enumerate(fila):
                wt = med[f'{t}@{a}'][0]
                # cara B se ve espejada: la primera columna queda a la derecha vista desde abajo
                if k == 0: xcen = x0 + x1 - 0 - (xc + wt / 2) if False else xc + wt / 2
                else: xcen = xc + anchos[k] / 2
                yc = top + 0.58 + r_ * paso
                xm = 2 * cx - xcen          # espejo respecto al centro del bloque
                ax, ay = ancla_de(t, a, xm, yc, 0, True)
                salida.append({'tipo': 'tablero', 'texto': t, 'lado': 'B', 'x': ax, 'y': ay, 'giro': 0, 'alto': a})
                xc += anchos[k] + 1.2
    print(f'bloque {bl["nombre"]}: {W:.1f} × {Hh:.1f} mm en ({cx:.1f}, {cy:.1f}), costo {cand[0][0]:.2f}')

# 2) etiquetas y referencias, de la más restringida a la menos
def preparar(t):
    if t['tipo'] == 'mas':
        # pad 1 de la pieza (de geo no tenemos pads por número: usar la posición dada por el aplicador)
        pass
    return t
def opciones(ref):
    a = conf.get('alinear', {}).get(ref)
    return {'giros': (a['giro'],), 'eje': a['eje'], 'extra': 4.0, 'tol': a.get('tol', 0.15)} if a else {}
cuentas = []
for t in trabajos:
    if t['tipo'] == 'mas': continue
    n = len(candidatos(t['texto'], 1.0, t['lado'], t['ancla'], t['ancla'], t['ref'], **opciones(t['ref'])))
    cuentas.append((n, t['ref']))
orden = [r for n, r in sorted(cuentas)]
T = {t['ref']: t for t in trabajos if t['tipo'] != 'mas'}
for ref in orden:
    t = T[ref]
    cand = candidatos(t['texto'], 1.0, t['lado'], t['ancla'], t['ancla'], ref, **opciones(ref))
    if not cand: sin_lugar.append(ref); continue
    costo, cx, cy, g, w, h_ = cand[0]; ocupar(t['lado'], cx, cy, w, h_)
    ax, ay = ancla_de(t['texto'], 1.0, cx, cy, g, t['lado'] == 'B')
    salida.append({'tipo': t['tipo'], 'ref': ref, 'texto': t['texto'], 'lado': t['lado'], 'x': ax, 'y': ay, 'giro': g, 'alto': 1.0, 'costo': round(costo, 2)})

# 3) marcas de polaridad junto al pad 1 (C24/C25 se sueldan desde arriba: el "+" de la cara F)
for m in conf['mas']:
    px, py = H[m['ref']]['pads_num'][m['pad']]
    caja = (px - 0.8, py - 0.8, px + 0.8, py + 0.8)
    cand = candidatos(m['texto'], 1.0, m['lado'], caja, caja, m['ref'], extra=1.2, giros=(0,))
    # que el "+" quede claramente del lado del pad 1 y no a medio camino hacia el otro pad
    otros = [q for k, q in H[m['ref']]['pads_num'].items() if k != m['pad']]
    cand = [k for k in cand if all(np.hypot(k[1] - px, k[2] - py) + 1.2 < np.hypot(k[1] - qx, k[2] - qy) for qx, qy in otros)]
    if not cand: sin_lugar.append(m['ref'] + m['texto']); continue
    costo, cx, cy, g, w, h_ = cand[0]; ocupar(m['lado'], cx, cy, w, h_)
    ax, ay = ancla_de(m['texto'], 1.0, cx, cy, 0, m['lado'] == 'B')
    salida.append({'tipo': 'mas', 'ref': m['ref'], 'texto': m['texto'], 'lado': m['lado'], 'x': ax, 'y': ay, 'giro': 0, 'alto': 1.0, 'costo': round(costo, 2)})

json.dump({'textos': salida, 'sin_lugar': sin_lugar}, open(sys.argv[3], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
caros = sorted([s for s in salida if 'costo' in s], key=lambda s: -s['costo'])[:12]
print(len(salida), 'textos;', 'sin lugar:', sin_lugar)
print('más caros:', [(s['ref'], s['texto'], s['costo']) for s in caros])
