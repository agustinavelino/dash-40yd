#!/usr/bin/env python3
"""
Graficas del Experimento 1 - DASH Timing System.
Lee el crudo del hub (mismo parser que analizar_exp1.py) y genera:
  01_serie_temporal.png   diferencia hub - nodo por cruce, con resyncs
  02_histograma.png       distribucion contra los triangulos del modelo
  03_intervalo_previo.png intervalo que termina en la deteccion, hub y nodo
Tambien imprime los numeros que usa el reporte.

Uso (desde la raiz del repo):
  .venv/bin/python experimentos/exp1/graficar_exp1.py experimentos/exp1/exp1_2026-11-29.txt
"""
import math, os, statistics as st, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analizar_exp1 as A

TINTA, ACENTO, ALERTA, SUAVE = "#1a1a1a", "#0f6f6a", "#c2410c", "#94a3b8"
SIGMA0_US = 168.0
RANURA_MS = 23.28        # ranura medida a IMP 25 (ADR-011)
LARGO_MS = 33.2          # intervalo largo de S2b

ruta = sys.argv[1]
salida = os.path.dirname(os.path.abspath(ruta))
R, H, N, S, I, malas = A.leer(ruta)
off_ref = R[0]["offset"]
H = [h for h in H if h["ciclo"] >= 0]
N = [n for n in N if n["t"] - off_ref >= I]
pares, _, _ = A.emparejar(H, N)
pares.sort(key=lambda p: H[p[0]]["t"])
res = [dif / 1000 for _, _, dif in pares]
t_min = [(H[i]["t"] - I) / 60e6 for i, _, _ in pares]

s = st.stdev(res); m = st.mean(res)
s_sensor = math.sqrt((s ** 2 - (SIGMA0_US / 1000) ** 2) / 2)
w_ef = s_sensor * math.sqrt(12)
n = len(res)
cur = sum((x - m) ** 4 for x in res) / n / st.pstdev(res) ** 4
h1, h2 = res[: n // 2], res[n // 2:]

print(f"pares {n} | sigma {s:.2f} ms | media {m:.2f} ms (error estandar {s / math.sqrt(n):.2f}) | "
      f"mediana {st.median(res):.2f} | min {min(res):.2f} | max {max(res):.2f}")
print(f"sigma_sensor {s_sensor:.2f} ms | ventana efectiva {w_ef:.1f} ms | curtosis {cur:.2f}")
print(f"mitades: {st.stdev(h1):.2f} / {st.stdev(h2):.2f} ms; medias {st.mean(h1):.2f} / {st.mean(h2):.2f}")
print(f"|res - media| > 20 ms: {sum(abs(x - m) > 20 for x in res)}")

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": SUAVE, "axes.labelcolor": TINTA,
    "text.color": TINTA, "xtick.color": TINTA, "ytick.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 140,
})

# ---------- 1. Serie temporal ----------
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(t_min, res, "o", ms=3.2, color=ACENTO, zorder=3)
ax.axhline(0, color=SUAVE, lw=1, ls="--", zorder=1, label="valor verdadero (0)")
ax.axhline(m, color=ALERTA, lw=1.2, zorder=2, label=f"media = {m:.1f} ms")
for k, r in enumerate(R):
    x = (r["t"] - I) / 60e6
    if x >= 0:
        ax.axvline(x, color=SUAVE, lw=.8, ls=":", zorder=1, label="resync" if k == 1 else None)
ax.set_xlabel("Tiempo desde el primer ciclo  [min]")
ax.set_ylabel("t_hub − t_nodo  [ms]")
ax.set_title("Experimento 1 — diferencia entre dos sensores que ven el mismo cruce", pad=12)
ax.legend(frameon=False, loc="lower left", ncol=3)
ax.text(.985, .94, f"$\\sigma$ = {s:.2f} ms\nn = {n}", transform=ax.transAxes, ha="right", va="top",
        fontsize=9, bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=SUAVE, lw=.8))
fig.tight_layout(); fig.savefig(os.path.join(salida, "01_serie_temporal.png")); plt.close(fig)

# ---------- 2. Histograma contra el modelo ----------
# Diferencia de dos errores uniformes de ancho W: triangulo en [-W, W] con
# sigma = W / sqrt(6). Se dibuja centrado en la media medida (el sesgo no es
# parte del modelo de cuantizacion).
ancho = 4
fig, ax = plt.subplots(figsize=(8.5, 4.6))
bins = [x * ancho for x in range(-9, 9)]
ax.hist(res, bins=bins, color=ACENTO, edgecolor="white", lw=.7, zorder=3, label="medido")
def triangulo(W, color, ls, etiqueta):
    xs = [m - W + 2 * W * k / 200 for k in range(201)]
    ys = [n * ancho * max(0.0, (W - abs(x - m)) / W ** 2) for x in xs]
    ax.plot(xs, ys, color=color, ls=ls, lw=1.6, zorder=4, label=etiqueta)
triangulo(RANURA_MS, TINTA, "--", f"prediccion: W = {RANURA_MS} ms ($\\sigma$ 9.5)")
triangulo(LARGO_MS, ALERTA, ":", f"hipotesis S2b: W = {LARGO_MS} ms ($\\sigma$ 13.6)")
triangulo(w_ef, ALERTA, "-", f"ajuste: W = {w_ef:.1f} ms ($\\sigma$ {s:.1f})")
ax.axvline(0, color=SUAVE, lw=1.2, ls="--", zorder=2)
ax.set_xlabel("t_hub − t_nodo  [ms]")
ax.set_ylabel("Cruces")
ax.set_title(f"Distribucion (n = {n}, $\\sigma$ = {s:.2f} ms, curtosis {cur:.2f})", pad=12)
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(salida, "02_histograma.png")); plt.close(fig)

# ---------- 3. Intervalo previo a la deteccion ----------
fig, ax = plt.subplots(figsize=(8.5, 4.2))
iv_h = [A.intervalo_previo_ms(h) for h in H]
iv_n = [A.intervalo_previo_ms(x) for x in N]
b = [20 + 0.5 * k for k in range(34)]
ax.hist(iv_h, bins=b, color=ACENTO, alpha=.85, edgecolor="white", lw=.5, label=f"hub (n = {len(iv_h)})", zorder=3)
ax.hist(iv_n, bins=b, histtype="step", color=ALERTA, lw=1.6, label=f"nodo (n = {len(iv_n)})", zorder=4)
for x, txt in ((RANURA_MS, "1 ranura\n23.3 ms"), (LARGO_MS, "largo (S2b)\n33.2 ms")):
    ax.axvline(x, color=SUAVE, lw=1, ls="--", zorder=1)
    ax.text(x, ax.get_ylim()[1] * .95, txt, ha="center", va="top", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none"))
ax.set_xlabel("Intervalo entre la ultima muestra sin blanco y la deteccion  [ms]")
ax.set_ylabel("Detecciones")
ax.set_title("El intervalo que termina en la deteccion es el largo en ~90 % de los cruces", pad=12)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(salida, "03_intervalo_previo.png")); plt.close(fig)
print("graficas escritas en", salida)
