# Estado del proyecto — dónde vamos y qué sigue

> Única fuente de estado del día a día. Se actualiza al cerrar cada tarea (lo hace la skill `documentar` o se pide "actualiza el estado").
> El Documento Maestro manda sobre la arquitectura; este archivo solo dice en qué paso vamos.
> Cada tarea tiene un **criterio de cierre** medible: si no se cumple, la tarea no está cerrada.

**Última actualización:** 2-dic-2026 (P1: huellas, PCB de 4 capas, colocación en 50 × 80 mm y BZ1 colocado: paridad esquemático ↔ PCB en 0; R26 = 330 Ω; celda sin portapilas (opción A); R31 de 100 kΩ en la base de Q6 y BZ1 DNP (soldado a mano); E1 pasa a la primera placa y se agregan C24/C25 (bulk THT de reserva, DNP); falta la serigrafía; guía v4.14. Camino a la orden de fabricación en "Después")

## Cómo retomar (leer primero en un chat nuevo)

**Esquemático completo (1-dic-2026):** 5 hojas en `hardware/dash_nodo/` (`energy`, `usb_charging`, `esp32`, `sensor`, `ui_test`), ERC con 0 errores y 19 advertencias `pin_to_pin` de las piezas importadas (U2, Q2). Exportado a `hardware/export/` (PDF, netlist, resumen de redes, BOM, ERC). Las hojas 3–5 y las correcciones de la 2 las hizo Claude editando el texto con KiCad cerrado; todo está en la auditoría, secciones 10–12, y los `.bak` junto a los archivos. Guía **v4.9**.

**Siguiente, en paralelo:**
1. **R1: revisión externa con Codex.** Instrucciones en `hardware/REVISION_CODEX.md`. Conexiones, piezas contra hojas de datos, veredicto de las PROPUESTAS, buzzer y códigos LCSC. Codex deja `hardware/revision_codex_resultados.md` y `hardware/lcsc_propuesta.csv`; después se decide con el usuario qué se aplica.
2. **P1: huellas y colocación de la PCB** (tabla "Siguiente"). **Pasos 1–2 hechos el 2-dic** (auditoría, sección 13). Cambian J3 (USB-C corregida en `dash.pretty`), Q2 (SOT-23-6 de KiCad) y C5 (7343-40), además de los pads de L1, la pasta y las vías del TPS63021 y los courtyards de todas las importadas. **Sección B hecha el 2-dic** (auditoría, sección 14): 4 capas (decisión del usuario), contorno de 50 × 70 mm, M3 en las esquinas, plano GND en In1, reglas de JLCPCB y clase Power. U4 y U6 pasan a vías de 0.3 mm (guía v4.11). DRC: 0 errores; paridad: solo BZ1. F8 comprobado por el usuario: sin cambios (solo BZ1 y las pestañas MP de los JST, auditoría 14). **Sección C hecha el 2-dic** (auditoría 15): colocación sin choques; **el contorno pasa a 50 × 80 mm** (en 50 × 70 no cupo; confirmado por el usuario: la PCB manda y el gabinete se diseña alrededor). DRC: 0 errores, solo avisos de serigrafía. Planos en `hardware/export/dash_nodo_pcb_colocacion_*.png`. **Falta:** revisión del usuario y la pasada de serigrafía. Se puede seguir sin esperar a R1: lo que R1 cambie se jala con "Update PCB from Schematic".

**Pendiente del usuario para cerrar H1:**
- Revisar las hojas 3–5 en KiCad.
- Decidir las PROPUESTAS:
  - C23 en el pin 5 del USBLC6 a `+3V3`;
  - R30 de 1.5 Ω en serie con C7;
  - pull-ups de EN e IO0 a `3V3_MOD`.

  Las tres ya están dibujadas; si las acepta, cambiar `PROPUESTA` por `DECIDIDO` en la guía.
- ~~Elegir el buzzer~~ Hecho el 2-dic: C409843, magnético de 12 mm (auditoría 16). ~~100 kΩ en la base de Q6 y BZ1 a mano~~ Decidido el 2-dic: R31 de 100 kΩ agregada y BZ1 DNP, se suelda a mano (auditoría 17, guía v4.13).
- Decidir si excluye las 19 advertencias del ERC (A10).
- Decidir cuándo meter `hardware/dash_nodo/` al repo (hoy en `.gitignore`).

Convenciones ya fijadas en el esquemático:
- **Símbolos de energía (P):** `VBUS`, `+3V3`, `GND`. Las demás redes de energía y las señales van con etiqueta global.
- **`PWR_FLAG`** en VBAT, BAT-, GND, VBUS, VPATH, VSYS, VBB, 3V3_MOD y en el VCC del DW01A; no en BATP ni en `+3V3` (A11).
- **Botones TS-1187A** con `Switch:SW_MEC_5G`, nunca `SW_Push`: A–B y C–D van unidos por dentro.

Cómo se revisa una hoja (así se hicieron las 5):
1. Leer la sección de la guía (`hardware/guia_esquematico/guia_esquematico.html`) y `hardware/datasheets/README.md`.
2. Exportar la netlist y el ERC del archivo del usuario (solo lectura; KiCad puede estar abierto). Funcionó el 28 y el 29-nov:
   `"/mnt/c/Users/aagus/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml -o "$(wslpath -w <scratchpad>/net.xml)" "$(wslpath -w hardware/dash_nodo/dash_nodo.kicad_sch)"`
   `... sch erc --severity-all -o "$(wslpath -w <scratchpad>/erc.txt)" ...` y `... sch export pdf ...` para ver la hoja (pasarla a PNG con pymupdf del `.venv`).
   Los `PWR_FLAG` y los símbolos de energía no salen en la netlist: se ven en el `.kicad_sch` (lib_id `power:*`) o en el ERC.
3. Comparar cada pieza contra la hoja **del fabricante de su código LCSC** y revisar la revisión de la hoja (la de LCSC puede ser vieja: TPS63021, USBLC6). Comparar también los pines del símbolo y la huella de KiCad.
4. Registrar como en la auditoría, secciones 7–9; corregir la guía, subir la versión y regenerar el PDF. El usuario hace los commits.

Dónde quedó todo al 26-oct-2026:
- **Hecho y documentado:** Exp. 0 y 0b, sensor (barridos, corrida larga con vidrio y **al cielo abierto, S2b**), Documento Maestro **v2.3**, página del coach (W1), guía del esquemático v2, ADR-013.
- **Esquemático (H1):** completo el 1-dic-2026; guía `hardware/guia_esquematico/guia_esquematico.pdf` **v4.9** (1-dic-2026; v4.9: hojas 4 y 5, J7 DNP; v4.8: hoja 3 y botones con SW_MEC_5G; v4.7: hoja 2 contra su netlist; v4 del 12-nov: auditoría y ADR-014; v4.2: VINA sin unir a VIN; v4.3: hoja de energía contra datasheets, R3 = 1 kΩ; v4.4: C19 de polímero; v4.5: hoja 2 contra datasheets; v4.6: hoja 1 contra su netlist, `PWR_FLAG` en el VCC del DW01A). La PCB no se manda a fabricar antes de E1 y del Exp. 2 (el Exp. 1 ya está aprobado); el diseño de la PCB sí puede avanzar.
- **Lo siguiente en banco, en este orden:**
  1. **E1**: riel de 3.3 V con osciloscopio.
  2. **Experimento 1**: necesita un segundo sensor cableado al nodo. Ahora tiene una pregunta concreta: el cambio de fase de ~9.9 ms en cada cruce (sensor, sección 12.5).
- **Decisiones del usuario pendientes:** reintento de ráfagas (ADR-012), cotización JLCPCB (H2).
- **Compras para E1 (31-oct-2026):** 2 celdas 18650 originales (~3000 mAh, descarga ≥ 10 A), portapilas, TP4056 con protección (azul, USB-C), módulo buck-boost 3.3 V, cargador 5 V / 2 A. El usuario ya tiene osciloscopio. Ver "Decisiones abiertas".
- Documento Maestro **v2.3** (26-oct-2026) ya incluye S2b, la corrida con vidrio y el ADR-013 (sección 0.4 del Maestro). La v2.2 se movió a `docs/history/` el 31-oct-2026 (autorizado por el usuario).

Cómo correr lo que ya existe:
- **Página del coach sin placas:** `python3 -m http.server 8000 -d webapp` y abrir `http://localhost:8000/index.html?sim=1&rapido=1`. Prueba automática: `.venv/bin/python webapp/probar.py` (Playwright ya instalado en el `.venv`).
- **Corrida al cielo (repetirla si hace falta):** el runner flashea `experimentos/sensor_vl53l1x/corrida_cielo/` en el hub y captura con `--fin "^# fin$" --max-s 400` (**sin `--idle-s`**: el sketch calla ~116 s) a `corrida_cielo_IMP25_<fecha>.txt`. Después: `analizar_cielo.py <archivo>` y `fase_cruces.py <archivo>` (en `experimentos/sensor_vl53l1x/`). Antes de correr, registrar aquí la predicción (o que no la hay).
- **Regenerar el PDF de la guía:** `.venv/bin/python hardware/guia_esquematico/a_pdf.py`.

## Ahora

| # | Tarea | Criterio de cierre | Estado |
|---|---|---|---|
| E1 | Riel de 3.3 V con osciloscopio bajo carga S3. **Cambio (2-dic-2026): no se hizo antes de pedir la placa; se hace con la primera placa** (TP7 = `3V3_MOD`; auditoría 18 y 19) | Vmin en TP7 con celda llena y con celda a ~3.0 V; criterio propuesto ≥ 3.1 V; predicción escrita antes (la de Claude, en la auditoría 18: caída < 100 mV con celda llena). Si no cumple: soldar C24, luego C25 | Espera la primera placa |
| H1 | Esquemático de la placa de nodo en KiCad (`hardware/dash_nodo/`); lo dibuja el usuario con la **guía v4** para KiCad 10, con hoja de referencia rápida (`hardware/guia_esquematico/guia_esquematico.pdf`, ADR-013, ADR-014) | ERC sin errores y revisión contra "Cómo lo revisamos" (sección 9 de la guía) | Esquemático completo con ERC en 0 errores (1-dic, v4.9). Falta para cerrar: revisión del usuario en KiCad y sus decisiones (ver "Cómo retomar") |
| R1 | Revisión externa del esquemático con Codex (`hardware/REVISION_CODEX.md`) | `hardware/revision_codex_resultados.md` con veredicto por sección (conexiones, piezas contra hojas, PROPUESTAS, buzzer, LCSC) y `hardware/lcsc_propuesta.csv`; cada hallazgo, aplicado o descartado con su razón en la auditoría | Resultados entregados (`hardware/revision_codex_resultados.md`, 2-dic). Aplicados: huellas de P1, buzzer (auditoría 16), Q1 por la opción A (auditoría 15). Falta revisar con el usuario el resto (consumo del USB, F1, LED KENTO, R14 abierta) |

## Siguiente

| # | Tarea | Depende de | Criterio de cierre |
|---|---|---|---|
| P1 | Huellas y colocación de la PCB (`hardware/dash_nodo/dash_nodo.kicad_pcb`). **Pasos 1–5 hechos (2-dic-2026; auditoría 13–15; guía v4.11). Contorno de 50 × 80 mm (confirmado). Falta la serigrafía. BZ1 hecho (2-dic): huella propia del C409843 colocada en la reserva, R26 = 330 Ω, paridad en 0 (auditoría 16, guía v4.12). R31 (100 kΩ, base de Q6 a GND) colocada a la derecha de Q6 y BZ1 DNP: DRC 0 errores, paridad 0 (auditoría 17, guía v4.13). C24 (`3V3_MOD`) y C25 (`VBB`): radiales THT de reserva, DNP, con el cuerpo por abajo; DRC 0 errores, paridad 0 (auditoría 18–19, guía v4.14). Q1 de la R1: resuelto sin cambiar el circuito (opción A, celda con lengüetas y JST polarizado, sin portapilas; auditoría 15).** Pasos: (1) copiar la huella del USB-C a `dash.pretty` y corregir las ranuras a 1.4 mm y los postes a Ø 0.60 (guía, sección 10); (2) comparar contra su hoja las huellas importadas (FS8205A, TPS63021 VSON-14, L1 con separación de 1.6 contra 1.4 mm) y la JST de J4; (3) "Update PCB from Schematic"; (4) decidir con el usuario capas (2 o 4) y contorno; (5) colocar: USB-C en una orilla (DECIDIDO), antena U.FL con espacio libre, LED D4 en una orilla, J4 hacia la cuña del sensor, TPS63021 con L1 y sus capacitores según el layout de su hoja (SLVS916I), CH340C y USBLC6 junto al USB-C, test points accesibles, H1–H4 | H1 para las huellas (R1 puede correr en paralelo); el contorno depende del gabinete (se diseña alrededor de la placa) | Todas las huellas comparadas contra su hoja y registradas en la auditoría; colocación revisada con el usuario; DRC sin errores con las reglas de JLCPCB. El ruteo final y la fabricación esperan a E1, H2 y el Exp. 2 |
| W2 | Embeber `webapp/index.html` en el hub (gzip en PROGMEM o LittleFS) e implementar PROTOCOLO.md en el firmware | Firmware de producto (o el hub del 0b como banco) | La página carga desde el teléfono en el SoftAP sin datos móviles; `probar.py` adaptado contra el hub real pasa |
| H2 | Códigos LCSC de cada pieza y cotización de 5 placas ensambladas (JLCPCB); arranca de `hardware/lcsc_propuesta.csv` de R1 | H1, R1 | Costo real contra los $600 MXN del Maestro 15.2; piezas sin stock sustituidas. Incluye las piezas que la v4 dejó sin código: D6 (C8598, hoja verificada el 16-nov), 22 µF 0805, R9 de 3 kΩ, NTC de 100 kΩ en 0603 el buzzer (C409843, elegido el 2-dic) y R26 de 330 Ω (C23138); y el precio del módulo N4 contra el N8 |

## Después

Experimento 2 (sol y alcance) → ruteo final y fabricación de la PCB (cuando estén E1, H2, P1 y el Exp. 2) → firmware de producto (binario único, rol por jumpers) → embeber la webapp (W2) → Experimento 3 (gabinete) → Experimento 4 (campo) → nube.

### Camino a la orden de fabricación (2-dic-2026)

Lo que falta, en orden; cada paso con su criterio en la tabla de arriba o en la auditoría:
1. **Decisiones rápidas del usuario:** las tres PROPUESTAS de H1 (C23, R30, pull-ups); excluir o no las 19 advertencias del ERC; ~~100 kΩ en la base de Q6 y BZ1 a mano~~ (hecho el 2-dic, auditoría 17); referencias de pasivos en serigrafía o solo en F.Fab; meter `hardware/dash_nodo/` al repo (hoy en `.gitignore`: la PCB no está versionada).
2. **Resto de la R1:** cada hallazgo, aplicado o descartado con su razón en la auditoría (consumo del USB ≈ 0.87 A, huella y margen en caliente de F1, pin 1 de los LED KENTO en el CPL, prueba con R14 abierta).
3. ~~**E1** antes de rutear~~ (2-dic-2026: no se hizo; C5 se fijó con las hojas en 470 µF y se agregaron C24/C25 de reserva; E1 se hace con la primera placa. Auditoría 18 y 19).
4. **Exp. 2** (sol y alcance): puede cambiar la interfaz del sensor (J4, ventana, filtro). **Pendiente (2-dic-2026): el usuario quiere pedir la placa ya; falta que decida si la pide antes del Exp. 2.** Lo que el Exp. 2 decide (alcance, carril, montaje) es de firmware y del gabinete. En la placa solo tocaría J4 si hiciera falta otra interfaz o un filtro.
5. **Ruteo:** energía primero (TPS63021 según SLVS916I, lazo de L1 corto), par USB D+/D−, antena U.FL libre, In1 GND entero, costura de vías a GND. DRC en 0 y paridad en 0.
6. **Serigrafía:** referencias sin encimarse, versión y fecha, "DO NOT CHARGE IN THE FIELD", tabla de roles, nombre y pin 1 de cada conector, "+" de BZ1.
7. **H2:** código LCSC de cada pieza, existencias (TPS63021) y cotización de 5 placas ensambladas contra los $600 MXN del Maestro 15.2.
8. **Archivos de fabricación:** Gerbers y taladros, BOM con códigos LCSC, CPL. En el visor de JLCPCB, quitar los DNP de la BOM y del CPL (`--exclude-dnp`); revisar rotación y polaridad de U2, U4, U5, U6, Q1–Q7, D1–D6, LED y USB-C antes de pagar.
9. **Maestro v2.4** (lista de la auditoría §4) para que el documento describa la placa que se va a pedir.
10. **Orden.** Aparte: buzzers C409843 (DNP, se sueldan a mano), 2 electrolíticos low-ESR Ø 8 mm paso 3.5 por placa por si E1 los pide (C24 ≥ 10 V, C25 ≥ 16 V), packs 18650 con lengüetas, cables JST PH armados, interruptor, módulos del sensor, antenas U.FL–SMA, buzzers y tornillería.

No hace falta para pedir: el gabinete (se diseña alrededor de la placa) ni el firmware de producto (la placa se prueba con sketches de banco).

## Decisiones abiertas

- **¿IMP = 12 ms en lugar de 25 ms?** (hallazgo del v5, ver abajo). IMP 12 da 22.41 ms de periodo (2 ranuras) contra 23.31 ms de IMP 25: 0.9 ms menos, lo que baja la cuantización por sensor de 6.73 a 6.47 ms (−4 %). A cambio, su margen hacia el siguiente salto es menor (≥ 0 ms contra ≥ 0.94 ms de IMP 25). **Recomendación: quedarse en IMP 25.** Las corridas largas dieron 0 saltos a 2 ranuras con blanco (vidrio 0/1 054, cielo 0/1 022); la ganancia de IMP 12 no mueve el presupuesto de error. Es decisión del usuario.
- **Predicción del Exp. 0b (escribirla ANTES de la primera corrida; no se ajusta después):** **el usuario no hace predicción** (registrado el 23-oct-2026, antes de la primera corrida). Rigen los criterios del plan (3.3). Prueba de ráfagas (agregada tras ver C0–S3, ver `experimentos/exp0b/procedimiento.md`): también **sin predicción**, registrado antes de correrla. Referencias: C0 de hoy ≈ repetición del Exp. 0 (σ = 87 µs, rtt filtrado del Exp. 0: mediana 2 483 µs, piso F = 2 332 µs).
- **¿ADR de reintento de ráfagas?** (conclusión 4 del Exp. 0b). Descartar y repetir una ráfaga cuyo mejor rtt pase de ~3 ms. En las ráfagas ≤ 3 ms el error del offset es σ 58 µs (C0) / 93 µs (S3); en las > 3 ms, 669 / 369 µs. Ataca el mecanismo dominante con o sin WiFi y es más barato que aislar núcleos. Falta: decidir el umbral y cuántos reintentos; medir con la prueba de ráfagas. Es decisión del usuario.
- **Energía del hub (Exp. 0b):** se mide en E1. 422 reinicios por brownout bajo la carga de S3 alimentado por USB; causa física sin aislar (puerto, cable o fuente). Sube la prioridad de las capturas del riel de 3.3 V (DM 20) y del margen del regulador en la PCB; repetir con batería 18650.
- **Predicción de S2 (corrida al cielo, IMP 25): el usuario no hace predicción** (registrado el 24-oct-2026, antes de correr; para S2b, el 26-oct-2026). Fondo: cortina a ~2 m (más allá del alcance del modo corto, 1.38 m). Referencia: a IMP 20 el régimen inválido dio 13.7 % de anómalos; en régimen válido a IMP 25, 0 saltos en 51 + 119 intervalos.
- **Idea anotada, fuera de alcance (Maestro 4.1):** recomendaciones por reglas sobre los splits (sección 14.1) en la capa de nube. El Maestro pone la interpretación automática del desempeño como no-objetivo; requeriría un ADR. Los datos llegarían a la nube por el teléfono como puente (descarga de `/api/sesion`) o por el hub como cliente WiFi; ambos usan el formato de `webapp/PROTOCOLO.md`.
- **Auditoría de la guía del esquemático (9–12 nov-2026)** (`hardware/auditoria_guia_v3.md`). Hallazgos verificados contra hojas de datos antes de documentarlos; los exagerados quedan como retirados. Decidido por el usuario:
  - **Gabinete:** uno solo, con el sensor adentro en una cuña impresa (ventana paralela al sensor, visera, cuñas de 15/20/25°); ASA beige; el gabinete se diseña alrededor de la PCB; tapones de TPU en las entradas.
  - **Rol:** DIP de 2 posiciones con rótulo por fuera (se descartaron el rotativo y el rol en el código).
  - **Placa:** NTC de la celda **poblado**; NTC de placa a GPIO35 (100 kΩ si hay pieza); buzzer en las 4 unidades, más grande y con orificio acústico; header de programación de respaldo; agujeros de montaje.
  - **Carga compartida (ADR-014, aceptado).**
  - **Buzzer (2-dic-2026):** C409843 elegido. Decidido por el usuario: (a) **R31 de 100 kΩ** de la base de Q6 a GND (agregada); (c) **BZ1 a mano**, DNP en JLCPCB (la hoja prohíbe la ola). Auditoría 17, guía v4.13. Sigue abierto: (b) regla de firmware: buzzer solo por LEDC, en reposo el pin en BAJO, con duración máxima por nota (si GPIO26 se queda en alto, 165–275 mA en directa contra 200 mA de Q6); se decide con el firmware de producto.
  - **Celda (2-dic-2026, opción A):** sin portapilas. 18650 con lengüetas soldadas de fábrica y cable con JST PH polarizado a J1; polaridad del cable verificada con multímetro al armarlo. Cierra el hallazgo crítico de Q1 de la R1 sin cambiar el circuito (auditoría 15). Pendiente para el Maestro v2.4 (BOM 15.1).
  - **Pendientes:** header de expansión (decisión del usuario); OTA y flash N4/N8 (cuando esté el firmware del hub); ventilación (después de medir la celda al sol en el Exp. 2; criterio propuesto ≤ 60 °C tras 2 h).
  - **Carga a 400 mA (R9 = 3 kΩ): decidido el 15-nov-2026.**
- **Para el Exp. 2 (anotado en la auditoría):** registrar la temperatura interna con el NTC de placa (o un termómetro mientras no haya placa) y rociar la ventana del sensor (REQ-NF-06). Criterio: detección ≥ 99 % (REQ-NF-03) y cero disparos falsos.
- **ADR-013 (24-oct-2026, aceptado): módulo WROOM-32UE soldado y placa ensamblada por el fabricante** (`docs/adr/ADR-013-modulo-soldado-pcba.md`). Reemplaza la placa portadora con la tarjeta en headers del Maestro 12.1. Un solo USB-C para cargar y programar resuelve la trampa de las dos fuentes en 3V3. ADR-012 queda reservado para el reintento de ráfagas. Pendiente: H2 (códigos LCSC y cotización de 5 placas ensambladas). **NTC decidido (31-oct-2026, usuario):** el circuito va dibujado aunque salga sin poblar (R23 6.8 kΩ DNP, J5 conector DNP, R24 0 Ω poblada a GND); criterio del usuario: la placa lleva todas las protecciones posibles. **Actualizado el 11-nov-2026: el NTC se pobla** (R23 y J5 poblados, R24 DNP); guía v4.
- **Cambios para el Documento Maestro:** los pendientes de la v2.3 (corrida con vidrio, S2b, ADR-013, nota del cruce en 16.3) se aplicaron el 26-oct-2026; la sección 0.3 de la v2.3 los lista. **Para la v2.4** (lista completa en la auditoría, sección 4):
  - 12.1: un solo gabinete; el conector del sensor es interno.
  - 15.1: quitar los prensaestopas y el cable de 6 hilos; "Cable Micro USB" pasa a USB-C.
  - 12.1 y 12.2: carga compartida, que cambia "los 5 V solo van al cargador".
  - 12.1: buzzer en las 4 unidades, NTC de placa y header de programación.
  - 18: agregar el ADR-014.
  - **Del Exp. 1:** 6 (cuantización medida: 7.73 ms por sensor, cota superior); 9.2 (la ranura es propia de cada chip, 0.76 % entre dos; la rejilla no se mueve con el salto de fase); 9.5 (interpolación: no aplica con blanco plano; la ventana previa a la detección es la ranura nominal, apoyado pero sin validar el sesgo); 16.3 (resultado; un sensor por placa en su propio bus, aclarar el párrafo de XSHUT "en el mismo bus"; control de interferencia); 0.2 (firmeza: cuantización pasa a medida).
  - 11.2, 12.4 y 17: regla de carga. Se propone "no cargar en campo, al sol ni mojado" en lugar de "no cargar con el gabinete cerrado". **Falta que el usuario la confirme.**
- **Cambio de fase de ~9.9 ms en cada cruce (S2b): resuelto por el Exp. 1 (29-nov-2026).** Aparece en ~90 % de los cruces, pero la rejilla de muestreo no se mueve; solo el INT llega antes cuando no hay blanco. La ventana de 33.2 ms queda refutada (σ_exp1 sería 13.6 ms; se midió 10.93).
- **Del Exp. 1, pendientes sin decisión:** (a) el periodo de muestreo es propio de cada chip (23.227 contra 23.404 ms, 0.76 %): caracterizar la cadencia de cada sensor de producto al armarlo; (b) la interpolación del flanco (9.5) no se pudo medir con una cartulina plana: hace falta un blanco con rampa de distancia (Exp. 3 o 4); (c) ~3.8 ms por sensor no son cuantización (cartulina que se dobla, cobertura parcial del haz, diferencias entre chips) y no se separaron.

## Hecho

| Fecha | Qué | Evidencia |
|---|---|---|
| 2-dic-2026 | **P1: bulk sin E1 (guía v4.14).** Investigación con las hojas (ESP32: 379 mA de pico; TPS63021: ~45 mV de caída con un escalón de 1 A y solo 3 × 22 µF): C5 se queda en 470 µF. Se agregan C24 (`3V3_MOD`) y C25 (`VBB`), radiales THT de reserva, DNP, con el cuerpo por la cara de abajo y ≥ 1 mm de holgura para soldarlos a mano. Nada más pasa a THT. ERC 0 errores; DRC 0 errores, paridad 0 | `hardware/auditoria_guia_v3.md` secciones 18 y 19; `hardware/scripts_kicad/agregar_c24_c25_*.py` |
| 2-dic-2026 | **P1: R31 y BZ1 DNP (guía v4.13).** Decisiones del usuario: R31 de 100 kΩ (C25803, Basic) de la base de Q6 a GND, colocada a la derecha de Q6; BZ1 DNP, se suelda a mano. ERC 0 errores; DRC 0 errores, paridad 0, mismos 135 avisos de serigrafía | `hardware/auditoria_guia_v3.md` sección 17; `hardware/scripts_kicad/agregar_r31.py` |
| 2-dic-2026 | **P1: buzzer BZ1 (guía v4.12).** Fengming YS-MBZ12085C03R16 (C409843): huella propia (Ø 12, patas a 6.5 mm, taladro 1.0) colocada en la reserva; R26 de 1 kΩ a 330 Ω para que Q6 sature a 50 mA (beta forzada 10.9 en el peor caso). DRC: 0 errores, **paridad 0**. La hoja prohíbe la soldadura de ola. **Celda: opción A** (lengüetas de fábrica y JST polarizado, sin portapilas) cierra el hallazgo crítico de Q1 sin cambiar el circuito | `hardware/auditoria_guia_v3.md` secciones 15 y 16; `hardware/scripts_kicad/agregar_bz1.py` |
| 2-dic-2026 | **P1, sección C: colocación.** 106 huellas sin choques de courtyard en **50 × 80 mm** (en 50 × 70, más de 50 choques). U6 arriba con el U.FL libre; JST con la entrada hacia las orillas; USB-C abajo con el ESD pegado; TPS63021 con sus capacitores según TI; reserva para el buzzer. DRC: 0 errores; 135 avisos de serigrafía pendientes | `hardware/auditoria_guia_v3.md` sección 15; `hardware/export/dash_nodo_pcb_colocacion_plano.png`, `…_3d.png` |
| 2-dic-2026 | **P1, sección B: PCB creada desde el esquemático (guía v4.11).** 4 capas (F.Cu / In1 GND / In2 PWR / B.Cu), contorno de 50 × 70 mm con R 2, H1–H4 a 4 mm de las orillas, plano GND en In1. Reglas del proceso estándar de JLCPCB y clase Power (0.5 mm). U4 y U6 pasan a copias con vías de 0.3 mm (KiCad las trae de 0.2). DRC: 0 errores, 223 sin rutear, paridad solo BZ1 | `hardware/auditoria_guia_v3.md` sección 14; `hardware/scripts_kicad/crear_pcb.py` |
| 2-dic-2026 | **P1, pasos 1–2: huellas contra sus hojas (guía v4.10).** USB-C: copia corregida (pads de señal de 1.14 mm de −4.24 a −3.10, que KiCad pone de 1.45 de −4.77 a −3.32; ranuras de 1.4; postes de 0.60). Q2 a la SOT-23-6 de KiCad (la importada no cubre el talón en el peor caso). C5 a 7343-40 (3.8 mm de alto). L1 con 1.4 mm de separación. TPS63021 con la pasta de TI (81 %) y 8 vías térmicas. Courtyards de las 7 importadas rehechos (eran más chicos que los pads). ESP32, TP4056 y C19 coinciden con su hoja. ERC 0 errores | `hardware/auditoria_guia_v3.md` sección 13; `hardware/dash_nodo/lib/dash.pretty/` |
| 29-nov-2026 | **S3: Experimento 1 APROBADO. σ_exp1 = 10.93 ms (IC 95 % 9.98–11.82) → σ por sensor 7.73 ms** (presupuesto ±10 ms, margen 1.3×). 215 pares en 220 ciclos, 0 pérdidas, corrida válida. Predicción escrita: 10.7 ms dentro del IC, 9.5 fuera; la hipótesis de S2b (13.6 ms) queda refutada. Distribución triangular (curtosis 2.55): domina la cuantización. Hallazgos: el periodo difiere 0.76 % entre los dos chips, y la rejilla de cada uno sigue sin moverse durante el cielo (fase predicha con < 1 ms en 206/214 cruces); el diente de sierra de la serie es aliasing. Control de interferencia: Δ media ≤ 0.9 mm. Sesgo −2.77 ms por el montaje | `experimentos/exp1/experimento1_resultados.md`; `exp1_2026-11-29.txt` |
| 29-nov-2026 | **Hoja 1 (`1_power`) del esquemático verificada contra su netlist (guía v4.6).** Todas las conexiones coinciden con la sección 4 de la guía; símbolos y huellas importados (FS8205A, TPS63021, L1) contra su hoja. Corregido por el usuario: el − de C5 iba a una etiqueta `VDD` suelta (ahora GND); `VBUS` y `+3V3` como símbolos de energía; `PWR_FLAG` completos; hoja renombrada a `1_power`. Guía: `PWR_FLAG` en el VCC del DW01A (faltaba en A11). ERC: 1 error esperado (`+3V3` sin el CH340C) | `hardware/auditoria_guia_v3.md` sección 9 |
| 23-nov-2026 | **Guía v4.5: hoja 2 (USB y carga) contra datasheets.** Sin netlist (la hoja estaba vacía): se revisó la guía. Hallazgo: el pull-up interno de D+ del CH340C (alimentado de +3V3) alimentaría `VBUS` por el diodo interno del USBLC6 (~2.2 V estimado) y dejaría a Q7 medio apagado en campo (VGS ≈ −1.1 a −1.4 V contra un umbral de −0.5 a −1.3 V). PROPUESTA: pin 5 del USBLC6 a +3V3 con C23 (figura 15 de ST). PROPUESTA: R30 de 1.5 Ω en serie con C7 contra el sobretiro al enchufar (TP4056 p. 13). Sin PWR_FLAG en BATP ni +3V3 (choque de `power_out`). R232 del CH340C puede quedar al aire. Huella del USB-C de KiCad: ranuras de 1.2 mm contra 1.4 mm de la hoja HRO | `hardware/auditoria_guia_v3.md` sección 8; `hardware/datasheets/README.md` |
| 23-nov-2026 | **Guía v4.4: C19 de polímero.** El bulk de 47 µF de entrada del TPS63021 pasa de cerámico (sin justificar) a polímero de tántalo Panasonic 10TPE47MAZB (C147768), como pide TI (8.2.2.4). Tántalo MnO2 descartado: su hoja pide 1/3 del nominal en baja impedancia y falla en corto | `hardware/auditoria_guia_v3.md` sección 7; `hardware/datasheets/1_energia/` |
| 22-nov-2026 | **Carpeta de datasheets** por hoja del esquemático, una hoja por código LCSC, con índice de qué se verificó. La copia de LCSC del TPS63021 es la rev. E (VINA unida a VIN); se guarda la rev. I de TI | `hardware/datasheets/README.md` |
| 16-nov-2026 | **Hoja de energía contra datasheets (guía v4.2 y v4.3).** VINA del TPS63021 sin unir a VIN (tarjeta de evaluación SLVU365 y rev. I de la hoja). R3 del DW01A de 2 kΩ a 1 kΩ (PUOLOP y H&M). Retirado: "TD va a OD" (era el contorno del integrado). Corregidos en el texto: caída del B5819W (hasta 0.6 V) y carga con 3 kΩ (~370 mA) | `hardware/auditoria_guia_v3.md` sección 7; commit `a77928d` |
| 12-nov-2026 | **Auditoría de la guía del esquemático v3 → guía v4 y ADR-014.** 8 hallazgos confirmados, entre ellos el TPS63021 incompleto según SLVS916I (PS/SYNC al aire, salida de 10 µF fuera de la tabla 1), R4/R14 incompatibles con el ensamblado de fábrica, R23/R24 duplicadas y la carga que no termina en el banco. 5 retirados o rebajados (entre ellos el del cable del sensor: todo va en un solo gabinete). Pull-ups del módulo medidos por el usuario: 10 kΩ de SDA a VIN, no se agregan | `hardware/auditoria_guia_v3.md`; `docs/adr/ADR-014-carga-compartida.md`; guía v4 (HTML y PDF) |
| 26-oct-2026 | Documento Maestro v2.3: corridas largas del sensor (9.2 con el hallazgo de las dos fases, nota provisional cerrada), ADR-013 en 12, 15, 17 y 18, nota para el Exp. 1 en 16.3, pasos de 19 | `docs/DASH_Documento_Maestro_v2.3.docx` (0.4 lista los cambios) |
| 26-oct-2026 | **S2b cerrada (S2 cerrada): corrida larga a IMP 25 al cielo abierto. ADR-011 se sostiene.** 5000/5000 muestras en 116.4 s, 30 cruces, sin predicción. Válido: 1022 intervalos, 0 saltos a 46.6 ms. Sin blanco: 3918 intervalos, 3.0 % anómalos (±9.9 ms; vidrio 3.3 %, ±9.5 ms). Fondo: 0/2471 válidas con LED apagado > 1 s. **Hallazgo:** dos fases del INT; en cada cruce la detección llega ~9.9 ms después de la fase sin blanco (29/29); los anómalos sin blanco son una sola interrupción tardía (par + −, 51/60), lo que corrige la lectura de la 11.4 | `experimentos/sensor_vl53l1x/sensor_vl53l1x_resultados.md` sección 12; `corrida_cielo_IMP25_2026-10-26.txt`; `fase_cruces.py` |
| 20-sep-2026 | Experimento 0 aprobado: σ = 168 µs | `experimentos/exp0/experimento0_resultados.md` |
| 11-oct-2026 | Smoke test y barridos v3/v4 del VL53L1X | Documento Maestro 9.2; ahora resumido en `experimentos/sensor_vl53l1x/sensor_vl53l1x_resultados.md` |
| 23-oct-2026 | Repo reorganizado, CLAUDE.md alineado | commits `a1c3931`, `b705d4e` |
| 23-oct-2026 | I1: scripts de banco funcionando desde WSL2 (compilar, flashear, identificar por MAC, logger, resumen) | `tools/`; COM7 = hub; resumen reproduce σ = 168 µs |
| 23-oct-2026 | **I2: runner cerrado.** Repitió el Exp. 0 completo: 200/200 eventos, σ = 87 µs, media −174 µs (original 168 / −311 µs). Deriva 9.4–10.6 µs/s (original 11.4–14.7): menos deriva, menos diente de sierra | `experimentos/exp0/exp0_repeticion_2026-10-23.csv`; intento 1 fallido por orden de flasheo en `exp0_repeticion_intento1_orden_flasheo_2026-10-23.csv` |
| 23-oct-2026 | I3: skill `documentar`; primer uso: reporte del sensor | `experimentos/sensor_vl53l1x/sensor_vl53l1x_resultados.md` |
| 23-oct-2026 | I4: hooks `proteger_datos` y `revisar_webapp` y permisos del proyecto | 13/13 casos de prueba correctos; el hook bloqueó en vivo un comando real |
| 24-oct-2026 | **W1: prototipo de la página del coach.** En vivo (franja de cancha con las puertas a su distancia real), Sesión, Atletas (roster en el hub) y Ajustes (distancias, CSV). Contrato hub ↔ página en `webapp/PROTOCOLO.md`. 26.9 KB, **8.7 KB con gzip** (la del 0b: 237 KB), sin recursos externos. `probar.py`: 23 comprobaciones con hub simulado, todas OK; resultado en pantalla 1–8 ms después de llegar | `webapp/` |
| 24-oct-2026 | **I5 cerrada; S2 con fondo de vidrio (intento 3): corrida larga a IMP 25 con LED de cruce, ADR-011 se sostiene.** Fondo: vidrio a ~2 m (status 4 fuera de rango), no cielo. 4995/5000 muestras en 116 s (el logger cortó a 300 s imprimiendo las últimas 5), 31 cruces. **Régimen válido: 1054 intervalos, 0 anómalos, 0 saltos a 46.6 ms.** Fondo limpio: 1/2473 válidas con el LED apagado hace > 1 s (las válidas del primer segundo son la mano saliendo, ~40 cm). Régimen inválido: 3878 intervalos, 3.3 % anómalos (intento 1: 8.8 %; smoke test a IMP 20: 13.7 %, solo largos). Los anómalos no son ranuras perdidas: 78 cortos (−9.5 ms) y 78 largos (+9.5 ms), casi nunca seguidos; sin blanco el INT se adelanta ~9.5 ms y regresa a su fase al entrar un blanco (transiciones: 47 % anómalos, mediana +9.5 ms). Periodo medio 23.284 ms | `experimentos/sensor_vl53l1x/corrida_cielo_IMP25_2026-10-24_3.txt`; intento 2 cortado a mano (GND del LED) sin muestras: `…_2.txt` |
| 24-oct-2026 | **I5 + S2, intento 1: NO VÁLIDO como medición.** Sin referencia visible: el LED integrado (GPIO2) no se vio parpadear y los cruces fueron pocos e irregulares. Solo 12.7 % de las muestras fue válido (633/5000), así que no se puede distinguir cruces de lecturas intermitentes de la cortina. Los números (0 saltos, 8.8 % anómalos de ±9.5 ms) quedan como **observación sin confirmar**, no como resultado. Se repite con LED externo en GPIO18 que se enciende 1 s cada 4 s y columna `cue` | `experimentos/sensor_vl53l1x/corrida_cielo_IMP25_2026-10-24.txt` |
| 31-oct-2026 | v2.2 del Documento Maestro movida a `docs/history/` (autorizado por el usuario) | `git mv` |
| 24-oct-2026 | v2.1 del Documento Maestro movida a `docs/history/` (autorizado por el usuario) | `git mv` |
| 24-oct-2026 | Documento Maestro v2.2: barrido v5, Exp. 0b (nueva 16.2; Exps. 1–4 pasan a 16.3–16.6), margen real de IMP 25, riesgos y ADR candidato | `docs/DASH_Documento_Maestro_v2.2.docx` (0.3 lista los cambios) |
| 24-oct-2026 | **T1: Experimento 0b — HALLAZGO.** σ(S3) 488 µs (REQ-NF-02 con 10×), 0 pérdidas en 1 200 pulsos. Criterio 3.3 no se cumple, pero la σ de 4 ráfagas no es repetible (C0: 263 y 69 µs). Prueba de ráfagas: lentas 14 % → 30 % con carga (p = 0.010), piso F sin cambio, error del offset dentro de la cota 200/200 | `experimentos/exp0b/experimento0b_resultados.md` |
| 23-oct-2026 | **S1: barrido v5 en arranque en frío. IMP 25 → 1.001 ranuras (23.31 ms). ADR-011 se sostiene.** | `experimentos/sensor_vl53l1x/barrido_v5_frio_2026-10-23.txt` |

### Detalle de S1 (barrido v5, 23-oct-2026)

Placa hub (COM7), cartulina fija a 1105 mm, budget 20 ms, 120 muestras por configuración, un arranque en frío por configuración.

**Predicción escrita antes de correr:** el usuario no hizo predicción numérica; la evidencia previa apuntaba a 2 ranuras. **Resultado: 1 ranura.** La hipótesis de que "en frío todo da 2 ranuras" queda refutada.

| IMP (ms) | Ranura (ms) | Periodo (ms) | Ranuras | Jitter (µs) | Anómalos |
|---|---|---|---|---|---|
| 10 | 9.31 | 28.011 | 3.009 | 265.8 | 0/119 |
| 11 | 10.24 | 30.804 | 3.008 | 175.9 | 0/119 |
| 12 | 11.17 | **22.405** | 2.006 | 64.7 | 0/119 |
| 13 | 12.10 | 24.265 | 2.005 | 105.0 | 0/119 |
| 14 | 13.03 | 26.128 | 2.005 | 185.8 | 0/119 |
| 15 | 13.97 | 27.991 | 2.004 | 241.7 | 0/119 |
| 16 | 14.90 | 29.849 | 2.004 | 266.1 | 0/119 |
| 18 | 16.76 | 33.568 | 2.003 | 71.3 | 0/119 |
| 20 | 18.62 | 37.288 | 2.003 | 56.9 | 0/119 |
| 22 | 20.48 | 41.011 | 2.002 | 48.4 | 0/119 |
| 25 | 23.28 | **23.308** | 1.001 | 235.2 | 0/119 |

Lectura:
- El periodo siempre es un número entero de ranuras (IMP × 0.931): el modelo de la 9.2 se confirma en 11 configuraciones.
- El chip usa el **mínimo número de ranuras que alcanza a cubrir la medición**. De ahí sale la duración real T: no cabe en 20.48 ms (IMP 22 da 2 ranuras) y sí cabe en 2 × 11.17 = 22.34 ms (IMP 12).
- 1320/1320 muestras válidas, 0 anómalos, distancia estable (1104–1105 mm): el blanco no se movió.
- Limitación: todo esto es en **régimen válido** (blanco fijo). El régimen inválido (cielo) es S2.

Incidencias resueltas:
- `MAGIC 0xDA5HC001` no es hexadecimal: el v5 no compilaba.
- `RTC_DATA_ATTR` se reinicializa con `ESP.restart()`: el primer intento quedó en un bucle infinito en la config 1. Se cambió a `RTC_NOINIT_ATTR`. Ese intento se conserva en `barrido_v5_intento1_bucle_2026-10-23.txt`: 97 arranques, de los cuales 92 completaron su medición a IMP 10: periodo entre 27.996 y 28.016 ms, σ entre arranques 4.0 µs (corregido por `graficar_sensor.py`; antes aquí decía 97 arranques y hasta 28.006 ms).
