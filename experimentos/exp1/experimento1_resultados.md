# Experimento 1 — Contribución del sensor

**Resultado:** σ_exp1 = **10.93 ms** (IC 95 % 9.98–11.82) → σ por sensor = **7.73 ms** · presupuesto de cuantización ±10 ms (Documento Maestro, sección 6) · **margen de 1.3×** · Estado: **APROBADO**, con dos hallazgos (secciones 6.4 y 6.5)

---

## 1. Objetivo

Aislar la contribución del sensor VL53L1X al error de cada puerta, que hasta ahora era un cálculo (ranura / √12) y no una medición. Es la segunda mitad de la descomposición experimental del presupuesto de error: el Experimento 0 midió la infraestructura de tiempo (168 µs).

La afirmación bajo prueba: *el error del sensor está dominado por la cuantización de su ranura de medición, y cabe en el presupuesto de ±10 ms.*

Pregunta agregada después de S2b (26-oct-2026): *¿cuánto error agrega el cambio de fase de ~9.9 ms que aparece en cada cruce?*

## 2. Principio metrológico

Dos sensores ven **el mismo cruce** de una cartulina, uno conectado al hub y otro al nodo. El valor verdadero de la diferencia entre sus timestamps es **cero por construcción**, sin importar la velocidad del blanco. Todo lo que no sea cero es error de los dos sensores más el de la infraestructura:

$$\sigma_{\text{sensor}} = \sqrt{\frac{\sigma_{\text{exp1}}^2 - \sigma_{\text{exp0}}^2}{2}} \qquad \sigma_{\text{exp0}} = 168\ \mu\text{s}$$

El factor 2 es obligatorio porque hay dos sensores independientes. El término del Experimento 0 es despreciable: cambia σ_sensor en 1 µs.

**Limitación declarada (16.3):** se mide varianza, no sesgo. Un retardo común a los dos sensores se cancela en la resta.

## 3. Montaje

| Señal | Hub (COM7, `A4:F0:0F:64:AC:68`) | Nodo (COM5, `B0:CB:D8:CA:11:F0`) |
|---|---|---|
| VL53L1X VIN / GND | 3V3 / GND | 3V3 / GND |
| SDA / SCL | GPIO21 / GPIO22 | GPIO21 / GPIO22 |
| INT (GPIO1 del módulo) | GPIO16 | GPIO16 |
| XSHUT | GPIO17 | GPIO17 |
| LED de cruce | GPIO18 → 330 Ω → LED | — |

- Un sensor por placa, cada uno en su propio bus I2C con la dirección 0x29. No hay cables entre placas ni tierra común: no comparten ninguna señal eléctrica.
- Los dos módulos en **una protoboard**, uno al lado del otro con dos filas vacías entre ellos y la lente hacia arriba. La línea que une las lentes queda perpendicular al movimiento de la cartulina.
- Separación residual en la dirección del movimiento: **≤ 0.5 mm**, estimada por el usuario a simple vista (foto lateral contra el grosor de la PCB, ~1 mm). No se midió con calibrador.
- Fondo: **cielo abierto**, el mismo lugar que S2b.
- Sensor: modo corto, budget 20 ms, IMP 25 ms, I2C a 100 kHz, arranque en frío por XSHUT (reglas 8–11).
- Blanco: cartulina sostenida a mano, plana, a ~45 cm sobre los sensores.

## 4. Detección y registro

### 4.1 Detección

El sensor interrumpe en cada medición. Una **detección** es la primera muestra con status 0 y distancia < 1000 mm después de al menos 5 muestras sin blanco (~116 ms). Su timestamp es el de la ISR de esa muestra. La regla es la misma en las dos placas.

**Supuesto sin verificar:** da el mismo instante que el umbral por hardware del chip (9.4), porque en los dos casos el INT sale al terminar la medición.

### 4.2 Timestamp, resync y fórmula

Sin cambios respecto al Experimento 0 (regla 4):

$$\text{resultado} = t_{\text{hub}} - (t_{\text{nodo}} - \text{offset})$$

Ráfaga de 7 pings, se conserva el de menor round-trip. **Un solo cambio, de calendario:** la ráfaga solo se lanza entre 2.3 y 3.1 s de cada ciclo de 3.5 s, con el LED apagado. Mientras dura (~200 ms de `delay`), el loop del hub no lee el sensor, y una detección en ese hueco tendría un timestamp que no corresponde a su lectura. El periodo efectivo del resync queda entre 30 y 33.5 s.

### 4.3 Emparejamiento

Por proximidad temporal (regla 12): la detección del nodo se pasa al reloj del hub con el offset y se une a la del hub si cae a ±100 ms. Es uno a uno, empezando por los pares más cercanos. No se usa el número de secuencia.

### 4.4 Traza

Cada detección guarda 16 muestras: las 10 anteriores, la detección y las 5 posteriores, con tiempo, distancia, status y marca (rescate, ISR doble o lectura tardía). De ahí salen el intervalo previo a la detección (lo pide la 16.3) y la medición de la fase de cada chip (6.5).

## 5. Procedimiento

1. **Control de interferencia** (16.3, obligatorio). Cartulina fija entre dos sillas a ~45 cm. Se midieron tres repeticiones de "hub solo → los dos → nodo solo", 150 muestras por fase.
2. Flasheo en el orden hub → nodo → logger en el hub. El logger se lanzó desprendido, con `--max-s 1100` y `--idle-s 1000`.
3. 30 s de parpadeo rápido para acomodarse. Las detecciones de ese rato quedan con ciclo −1 y el análisis las excluye. El usuario pidió el cambio de 4 a 30 s el 29-nov, antes de correr.
4. 220 ciclos de 3.5 s. Con el LED encendido 1 s, un pase de la cartulina de lado a lado, siempre en el mismo sentido; después la saca del haz.
5. Impresión diferida al final, con checksum por línea.
6. `analizar_exp1.py` (pares, σ, IC y tabla del intervalo previo) y `graficar_exp1.py` (gráficas y números de este reporte).

**Eventos:** 216 detecciones del hub y 216 del nodo; se excluyó 1 de cada una por caer en el parpadeo previo. **215 pares** en 220 ciclos, con 0 sin pareja en las dos placas, 0 mensajes del nodo perdidos (seq 1–216 completa) y 0 ciclos con dos detecciones. Los 5 ciclos sin detección son LEDs que el usuario no alcanzó (confirmado por él).

**Validez (criterio escrito antes de correr en `procedimiento.md`):** al menos 180 pares → 215; como máximo 5 ciclos con más de una detección → 0. **Corrida válida.** Además, 215 de las 215 detecciones válidas ocurrieron con el LED encendido.

## 6. Resultados

![Serie temporal](01_serie_temporal.png)

No hay deriva ni cambio de comportamiento a lo largo de los 12.7 min. Las dos mitades de la corrida dan σ 11.11 y 10.80 ms, con medias de −2.75 y −2.79 ms. El patrón en diente de sierra viene de los relojes de los dos chips (6.5), no del resync: las 26 ráfagas tuvieron un mejor round-trip de 2 362 µs de mediana, 2 455 µs como máximo y ninguna pasó de 3 ms.

![Histograma](02_histograma.png)

La forma es triangular: curtosis 2.55, contra 2.4 de un triángulo y 3.0 de una normal. Es lo que da la resta de dos errores uniformes, uno por sensor. **La cuantización es el mecanismo dominante.** El triángulo que mejor ajusta tiene una ventana W = 26.8 ms por sensor, entre la predicción (23.28 ms) y la hipótesis de S2b (33.2 ms).

### 6.1 Predicción contra resultado

| | Predicción (Documento Maestro 16.3, escrita antes de medir; ESTADO.md la registró sin cambios) | Medido (IC 95 % bootstrap) |
|---|---|---|
| σ_exp1, ventanas uniformes de 23.28 ms | 9.5 ms | **10.93 ms** (9.98–11.82): **fuera del IC** |
| σ_exp1, con la tasa de anómalos de la 9.2 | 10.7 ms | **dentro del IC** |
| Hipótesis de S2b, ventana de 33.2 ms en cada cruce (no era predicción) | 13.6 ms | **fuera del IC: refutada** |
| σ por sensor | 6.72 ms (piso) / ~7.5 ms (esperado) | **7.73 ms** (7.05–8.36) |

Se cumple la predicción de 10.7 ms. El Maestro dice que *"un resultado entre 9.5 y 10.7 ms es confirmación del modelo, no una desviación"*. **El número coincide, pero el mecanismo no está demostrado:** la predicción de 10.7 ms se construyó con ventanas de ancho variable por anómalos, y la sección 6.5 indica que la rejilla de muestreo no cambia de ancho. El exceso sobre 9.5 ms equivale a √(10.93² − 9.5²) = 5.4 ms entre los dos sensores, ~3.8 ms por sensor en cuadratura. Las candidatas están en la 6.6.

### 6.2 Control de interferencia

| Sensor | Rep. | Solo: media / σ | Con el otro: media / σ | Δ media | Válidas |
|---|---|---|---|---|---|
| Hub | 2 | 385.8 / 1.72 mm | 386.0 / 2.26 mm | +0.1 mm | 100 % |
| Hub | 3 | 385.3 / 1.80 mm | 386.2 / 2.34 mm | +0.9 mm | 100 % |
| Nodo | 2 | 382.8 / 2.03 mm | 382.5 / 2.24 mm | −0.4 mm | 100 % |
| Nodo | 3 | 383.6 / 1.96 mm | 382.9 / 2.32 mm | −0.7 mm | 100 % |

Pasa el criterio propuesto (válidas ≥ 99 %, |Δ media| ≤ 10 mm, σ ≤ 2 × σ solo + 1 mm). Con el otro sensor encendido, σ sube ~0.4 mm en las 4 filas: es real, pero no afecta el tiempo, porque el umbral está en 1000 mm y el blanco a ~385 mm. En la repetición 1 el nodo no reportó muestras (sección 9). **Los sensores no se interfieren de forma que importe.**

### 6.3 Intervalo previo a la detección

![Intervalo previo](03_intervalo_previo.png)

| | Normal (~23.3 ms) | Largo (~33.2 ms) |
|---|---|---|
| Hub | 20 | **195 (90.7 %)** |
| Nodo | 23 | **192 (89.3 %)** |

| Combinación hub / nodo | Pares | σ | Media |
|---|---|---|---|
| largo / largo | 176 | 10.89 ms | −2.73 ms |
| largo / normal | 19 | 11.51 ms | −7.09 ms |
| normal / largo | 16 | 10.28 ms | +1.16 ms |
| normal / normal | 4 | — | — |

El salto de fase de S2b aparece en ~90 % de los cruces, en las dos placas, igual que al cielo (29/29). **No hace que la ventana de cuantización sea el intervalo largo:** si lo fuera, σ_exp1 sería 13.6 ms. Los grupos pequeños no permiten separar el efecto de cada combinación.

### 6.4 Hallazgo 1: los dos chips no tienen el mismo periodo

| | Periodo con blanco (5 intervalos tras cada detección, 1 075 por placa) |
|---|---|
| Sensor del hub | 23.227 ms (σ 66 µs) |
| Sensor del nodo | 23.404 ms (σ 60 µs) |
| Diferencia | **0.76 %** |

Cada periodo se midió con el reloj de su ESP32, y los ESP32 difieren ~10 µs/s (Exp. 0), 76 veces menos: **la diferencia es de los osciladores internos de los VL53L1X.** El factor "IMP × 0.931" de la 9.2 se midió en un solo chip, el del hub (23.28 ms en S1). **Es propio de cada chip, no una constante del modelo.** Consecuencias:
- La corrección de media ventana (9.5) cambia 0.09 ms entre estos dos chips. Es despreciable, pero no es la misma para todos los nodos.
- El margen de IMP 25 contra el salto a 2 ranuras (0.94–2.8 ms, ADR-011) se midió en el chip del hub. Un chip 0.76 % más lento tiene una ranura más larga, y el margen solo puede crecer, así que IMP 25 sigue bien. **Pendiente:** caracterizar la cadencia de cada sensor de producto al armarlo.

### 6.5 Hallazgo 2: la rejilla de cada chip no se mueve con el salto de fase

La fase entre las rejillas de los dos chips avanza a una tasa fija de **7.40 ms/s** (ajustada; la diferencia de periodos de la 6.4 predice 7.58 ms/s). Con esa sola tasa, la fase de cada cruce se predice a partir de la del cruce anterior con error < 1 ms en **206 de 214** casos (mediana 307 µs; por azar sería ~9 %). Entre cruces hay ~3 s de cielo.

1. **El diente de sierra de la serie temporal es aliasing.** La fase avanza 7.4 ms/s y se muestrea cada ~3.5 s: avanza ~3.3 ms por ciclo (módulo 23.2 ms) y recorre todas las fases cada ~7 cruces, unas 30 veces en la corrida. La correlación entre cruces seguidos es 0.03, así que el IC por bootstrap es válido. Como la fase relativa se recorre completa muchas veces, los errores de los dos sensores son independientes en promedio y la fórmula de σ_sensor aplica.
2. **Sin blanco, la rejilla sigue corriendo; solo el INT llega antes.** La fase se conserva a través de ~3 s de cielo en 206/214 casos. Esto apoya la hipótesis de S2b ("sin retorno la medición aborta antes y el INT sale antes"). El intervalo largo es largo porque la última muestra sin blanco llegó ~9.9 ms antes, no porque la detección llegue tarde. Apoya que la ventana que precede a la detección es la ranura nominal, que es lo que la 9.5 dejó pendiente. **No valida el sesgo:** este experimento no mide sesgo.

### 6.6 Lo que no es cuantización (~3.8 ms por sensor)

No se puede separar con estos datos. Candidatas:
- **La cartulina** (observación del usuario): se dobla, y el borde no siempre entra recto ni paralelo a la línea de las lentes. Un sensor puede verla antes que el otro.
- **La cobertura parcial del haz:** el chip necesita que el blanco cubra cierta fracción del campo de visión para dar status 0, y en un cruce dado esa fracción puede alcanzarse en una muestra para un sensor y en la siguiente para el otro.
- **La diferencia entre chips**, en sensibilidad o alineación.

Todo lo que no es cuantización hace que **7.73 ms sea una cota superior del sensor**. En campo el blanco es un cuerpo, no un borde recto: esa parte la mide el Experimento 4.

### 6.7 Sesgo

Media = **−2.77 ms** (error estándar 0.75 ms): el hub detecta antes, de forma significativa. Explicaciones compatibles, que no se pueden separar:
- Inclinación de un módulo de **~0.36°**: corre su haz ~2.8 mm a 45 cm, ~2.8 ms a 1 m/s. Son ~0.1 mm de altura entre un extremo y otro de un módulo de 2 cm, que no se ve.
- Adelanto de ≤ 0.5 mm en la dirección del movimiento: ~0.5 ms.
- La cartulina sostenida siempre algo girada en el mismo sentido.
- La diferencia entre chips.

**No contamina la σ:** con ±30 % de variación de velocidad entre pases, un sesgo de 2.8 ms varía ±0.8 ms y aporta ~0.03 ms en cuadratura.

### 6.8 Interpolación del flanco (Maestro 9.5)

**No aplica con este blanco.** La 9.5 propone interpolar la rampa de distancia alrededor del cruce. Con una cartulina plana a altura constante la distancia no cambia: pasa del cielo (inválido) a ~385–600 mm de golpe.

Se probó una alternativa y **se descartó con datos**: usar la muestra anterior a la detección cuando reporta < 1000 mm con status 1 o 2. Pasa en ~76 % de las detecciones, pero el 65 % de las muestras al cielo (2 530 de 3 870, de det−10 a det−2) también da status 1/2 con < 1000 mm. Esa distancia es basura del chip, y con esa regla σ_exp1 sube a 21.0 ms. **Pendiente:** medir la interpolación con un blanco que tenga rampa de distancia (cartulina inclinada o un cuerpo), en el Experimento 3 o el 4.

## 7. Contexto en el presupuesto de error

| Fuente | Estimado (Maestro v2.3, sección 6) | Medido |
|---|---|---|
| Geometría corporal | ±20–50 ms | — (dominante; Exp. 3–4) |
| **Cuantización del sensor** | ±6.7 ms piso, ~7.5 ms esperado | **7.73 ms** (IC 7.05–8.36), cota superior: incluye blanco y cobertura |
| Sincronización entre nodos | ±0.17 ms; ≤ 0.49 ms con carga web | ±0.17 ms (Exp. 0); en esta corrida, round-trip máx. 2 455 µs |
| Latencia del radio | 0 ms | 0 (confirmado en el Exp. 0) |

El sensor queda **dentro del presupuesto de ±10 ms con margen de 1.3×**. Sumado en cuadratura con la geometría corporal (20–50 ms), el error por puerta sube menos de 1.5 ms respecto a la geometría sola (con 20 ms: de 20.0 a 21.4 ms). La conclusión de la 6.1 del Maestro se sostiene: el sistema distingue 5.10 de 5.20, no 5.10 de 5.12. Invertir en más resolución temporal no mueve el total.

## 8. Conclusiones

1. **La contribución del sensor queda medida: 7.73 ms por sensor** (IC 7.05–8.36), dentro de los ±10 ms del presupuesto (sección 6 del Maestro). La cifra deja de ser estimada y pasa a medida, como cota superior.
2. **La predicción escrita de 10.7 ms se cumple** (σ_exp1 = 10.93 ms, IC 9.98–11.82), y la de 9.5 ms queda fuera. La forma triangular confirma que la cuantización domina, pero el mecanismo con el que se construyó el 10.7 (ventanas de ancho variable) no es el que muestran los datos (6.5). El exceso, ~3.8 ms por sensor, queda sin atribuir.
3. **La hipótesis de S2b, una ventana de 33.2 ms en cada cruce, queda refutada** (13.6 ms fuera del IC). El salto de fase aparece en ~90 % de los cruces, pero solo adelanta el INT sin blanco; la rejilla de muestreo no se mueve (fase predicha con < 1 ms en 206/214 cruces).
4. **Hallazgo: el periodo de muestreo es propio de cada chip.** Difiere 0.76 % entre los dos sensores (23.227 contra 23.404 ms). El ADR-011 (IMP 25) se sostiene, porque un chip más lento tiene más margen, pero el factor 0.931 de la 9.2 no es universal. La cadencia se caracteriza por nodo.
5. **Los dos sensores no se interfieren**: Δ media ≤ 0.9 mm y 100 % válidas con el otro encendido. Dos sensores en la misma puerta son viables.
6. **El sesgo de −2.77 ms viene del montaje**, probablemente de la inclinación de un módulo, no del sistema: no afecta la σ. En campo cada puerta tendrá su propio sesgo de montaje por la misma razón; es tema del Experimento 3 (geometría de montaje).
7. **El emparejamiento por proximidad funciona**: 215/215 pares sin ambigüedad, 0 pérdidas de radio. Adelanto parcial de REQ-NF-03: 0 detecciones perdidas por el sistema en 215 pases detectados por la otra placa. No es la prueba de REQ-NF-03, que pide un atleta.
8. **La interpolación del flanco (9.5) no se pudo medir con una cartulina plana**, y usar la muestra inválida previa empeora σ a 21 ms. Queda para un blanco con rampa de distancia.

## 9. Incidencias resueltas durante la ejecución

| Síntoma | Causa raíz | Solución |
|---|---|---|
| El hub no enlazaba: `dram0_0_seg overflowed by 3912 bytes` | Los arreglos de eventos (~78 KB) no caben en la DRAM estática junto con WiFi | Se reservan con `malloc` en `setup()`; globales 50 KB |
| Control, rep. 1: el nodo reportó 0 muestras en sus dos fases | Probable desfase de comandos al arrancar: el hub aceptó un reporte que el nodo había reiniciado justo antes. Sin confirmar | Las rep. 2 y 3 salieron limpias y bastan. En la rep. 1 el hub "con el otro" dio σ 1.93 mm, como solo: el nodo probablemente no emitía |
| Primer flasheo del hub en el control: `No serial data received` | Fallo transitorio del puerto | Reintento. El nodo se reflasheó después para respetar el orden hub → nodo |
| El hub imprime `STA 00:00:00:00:00:00` | `WiFi.macAddress()` antes de que el WiFi arranque del todo | Cosmético: el runner identifica por MAC con esptool. Sin cambio |
| Afirmación retirada: "la muestra previa ya ve la cartulina" | El 65 % de las muestras al cielo también da status 1/2 con < 1000 mm | Descartada con datos (6.8) |
| Primer intento de predecir la fase: 0/214 aciertos | Signo de la tasa invertido en el script exploratorio | Con el signo correcto, 206/214 (6.5) |
| Hipótesis "el diente de sierra viene del resync" | Descartada: rtt máx. 2 455 µs y los saltos no coinciden con las ráfagas | La explica la diferencia de periodo entre chips (6.5) |

## 10. Archivos

| Archivo | Contenido |
|---|---|
| `procedimiento.md` | Cableado, montaje, criterios y procedimiento, escritos antes de correr |
| `exp1_hub/exp1_hub.ino` | Hub: resync del Exp. 0, detección, trazas, LED de cruce, impresión diferida |
| `exp1_nodo/exp1_nodo.ino` | Nodo: responde pings y reporta cada detección con su traza por ESP-NOW |
| `control_interferencia/control_interferencia.ino` | Control de interferencia; mismo binario en las dos placas, rol por MAC |
| `analizar_exp1.py` | Emparejamiento, σ, IC por bootstrap, tabla del intervalo previo, CSV de pares |
| `graficar_exp1.py` | Gráficas 01–03 y números del reporte |
| `exp1_2026-11-29.txt` | Crudo del hub (líneas I, R, H, N y S con checksum) |
| `exp1_pares_2026-11-29.csv` | 215 pares: ciclo, tiempos, offset, resultado, intervalo previo, marcas |
| `control_interferencia_2026-11-29.txt` | Crudo del control |
| `01_serie_temporal.png` | Diferencia por cruce en el tiempo, con resyncs |
| `02_histograma.png` | Distribución contra los triángulos del modelo |
| `03_intervalo_previo.png` | Intervalo que termina en la detección, por placa |
