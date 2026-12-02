# DASH Timing System — guía para Claude Code

Cronometraje electrónico del dash de 40 yardas para una liga juvenil de futbol americano en CDMX. Un solo desarrollador; proyecto de servicio social y portafolio. Todo se trabaja en **español** (código comentado, commits, documentos).

**Fuente de verdad:** `docs/DASH_Documento_Maestro_v2.3.docx`. Si algo de este archivo contradice al Documento Maestro, manda el Documento Maestro. Cualquier cambio de arquitectura se registra como ADR nuevo y sube la versión del documento; no se cambia en silencio en el código.

Para leer el .docx sin herramientas extra: descomprimir `word/document.xml` con `zipfile` de Python y extraer los `<w:t>`. Secciones más consultadas: 5 (requisitos), 6 (presupuesto de error), 9.2 (timing del sensor), 13 (software), 16 (plan de experimentos; 16.2 es el Exp. 0b), 18 (ADRs), 19 (próximos pasos).

---

## 1. El sistema en breve

- **4 dispositivos idénticos** (ESP32-WROOM-32U/UE + antena SMA + sensor ToF VL53L1X + batería 18650) en las marcas de **0, 10, 20 y 40 yd**. Una sola PCB y un solo binario; el rol se elige con jumpers (ADR-009).
- **No hay quinto ESP32.** El nodo de **40 yd es meta y hub a la vez**: recibe timestamps por ESP-NOW, calcula splits, levanta un **SoftAP** y **sirve la página web** al teléfono del coach.
- **Timestamp distribuido (ADR-003):** cada nodo marca el evento con su propio reloj en la ISR; el hub aplica el offset. La latencia del radio no entra en la medición.
- **Resync:** ping-pong de 4 timestamps por ESP-NOW cada 30 s; ráfaga de 7 pings separados 20 ms; se conserva el de **menor round-trip** y se descartan los demás (no se promedian).
- **La nube nunca está en la ruta de medición.** Es una capa opcional posterior.

### Nomenclatura

| Experimento 0 | Sistema final | Qué hace |
|---|---|---|
| Placa **A** (`prueba_0_A.ino`) | **Hub** = nodo de 40 yd | Pulso de prueba, resync, recibe timestamps, calcula resultado, sirve la página |
| Placa **B** (`prueba_0_B.ino`) | **Nodo** = puerta de 0/10/20 yd | Captura su evento, lo reporta, responde pings |

En código y reportes nuevos se usa **hub** y **nodo**, no A y B. Los archivos históricos del Exp. 0 conservan A/B; no se renombran.

---

## 2. Estado actual

**El estado vivo está en `docs/ESTADO.md`** (qué se está haciendo, qué sigue, criterio de cierre de cada tarea, decisiones abiertas). Leerlo al empezar una sesión y actualizarlo al cerrar una tarea. Aquí solo va lo estable:

- Experimento 0: **aprobado**, σ = 168 µs (REQ-NF-02 pide ≤ 5 ms).
- Sensor: smoke test y barridos v3/v4 hechos (11-oct-2026; resultados en la sección 9.2 del Documento Maestro; el v4 no está en el repo). **Barrido v5 en arranque en frío hecho (23-oct-2026): IMP 25 → 23.31 ms (1 ranura); el ADR-011 se sostiene.** Corridas largas a IMP 25: vidrio (24-oct-2026) y **cielo abierto, S2b (26-oct-2026)**: 0 saltos a 2 ranuras con blanco; sin blanco, 3.0–3.3 % de anómalos (±9.5–9.9 ms). **S2 cerrada.** Hallazgo: sin blanco el INT va ~9.9 ms adelantado y en cada cruce la detección cae en la fase con blanco; el Exp. 1 mostró que la rejilla de muestreo no se mueve.
- Experimento 1: **aprobado** (29-nov-2026). σ_exp1 = 10.93 ms → **σ por sensor 7.73 ms** (presupuesto ±10 ms); se cumple la predicción de 10.7 ms. El periodo de muestreo es propio de cada chip (0.76 % entre dos sensores).
- Experimento 0b: **hallazgo** (24-oct-2026). El hub puede servir la página: σ ≤ 488 µs con SoftAP + 3 teléfonos (REQ-NF-02 con 10×), 0 pérdidas. Pero la carga sube las ráfagas de resync lentas (mejor rtt > 3 ms) de 14 % a 30 %; el error lo explica la cota (rtt − F)/2. ADR candidato abierto: reintentar ráfagas lentas. Hubo brownout del hub por USB bajo carga.
- Página del coach (W1): prototipo hecho con hub simulado (24-oct-2026), contrato en `webapp/PROTOCOLO.md`. Falta embeberla (W2).
- **ADR-013 (24-oct-2026): la placa de producto lleva el módulo WROOM-32UE soldado y la ensambla el fabricante** (reemplaza "tarjeta en headers" del Maestro 12.1). El esquemático lo dibuja el usuario en KiCad con `hardware/guia_esquematico/guia_esquematico.pdf`.
- Pendientes grandes: E1 (riel 3.3 V), Experimento 2, esquemático/cotización de la PCB, firmware de producto.

---

## 3. Estructura del repositorio

Híbrida: la de la sección 13.5 del Documento Maestro para el producto, pero **cada experimento es autocontenido** en `experimentos/<id>/` (sketches + datos crudos + gráficas + scripts + reporte), para que un reporte y su evidencia nunca se separen.

```
docs/
  DASH_Documento_Maestro_v2.3.docx   fuente de verdad
  experimento0b_contexto.md          plan del Exp. 0b
  adr/                               ADRs nuevos (ADR-013, ADR-014; ADR-012 reservado para el reintento de ráfagas)
  history/                           obsoleto: no borrar, no usar como especificación
                                     (bitacora.md, prueba0.md, algoritmo.py, Maestro v2.1 y v2.2)
experimentos/
  exp0/                              Experimento 0 — APROBADO
    prueba_0_A/prueba_0_A.ino        hub (versión final)
    prueba_0_B/prueba_0_B.ino        nodo (versión final)
    pruebanodoa_crudo/, prueba_nodo_b/, prueba_espnow_a_filtrada/,
    prueba_pulsos_analizadorlogico/  iteraciones previas (historial)
    exp0_datos.csv                   200 eventos: seq,resultado_us,offset_us
    corrida_*.txt, primera_corrida_cruda.txt   salidas seriales crudas
    graficar.py, graficar_p3.py      gráficas 01–04
    experimento0_resultados.md       reporte (FORMATO DE REFERENCIA, ver §9)
  sensor_vl53l1x/
    smoke_test_vl53l1x/
    barrido_config_v3/               estado heredado entre configs
    barrido_config_v5/               arranque en frío, una config por arranque (vigente)
    corrida_cielo/, analizar_cielo.py corrida larga en régimen sin retorno, LED de cruce en GPIO18
  exp0b/                             Experimento 0b — HALLAZGO (experimento0b_resultados.md)
  exp1/                              Experimento 1 — APROBADO (experimento1_resultados.md; procedimiento.md)
firmware/      (por crear) binario único con selección de rol
webapp/        página del coach: index.html (se embebe), PROTOCOLO.md, sim.js y probar.py (no se embeben)
hardware/      guia_esquematico/ (PDF + fuente HTML); dash_nodo/ (proyecto KiCad, lo crea el usuario);
               datasheets/ (hoja de datos de cada pieza por hoja del esquemático; índice en su README)
tools/         ard.sh, logger serial, identificar puertos, resumen de corridas
cloud/         (fase posterior)
.claude/       agentes y skills del proyecto (§9)
```

Reglas:
- Un sketch vive en una carpeta con **el mismo nombre que su `.ino`** (arduino-cli lo exige). El `.ino` es solo el punto de entrada: el resto puede ser `.cpp`/`.h` en la misma carpeta o en `src/`, y arduino-cli los compila juntos.
- Experimentos: un `.ino` autocontenido (cambios mínimos y fáciles de comparar contra la versión validada).
- Firmware de producto: `.ino` de pocas líneas y la lógica en `.cpp`/`.h`. La lógica pura (offset, emparejamiento por proximidad, splits) no incluye `Arduino.h`, para poder probarla con `g++` en WSL sin placa.
- Un script que solo sirve a un experimento va en la carpeta del experimento; si lo usan dos o más, se mueve a `tools/`.
- Antes de mover o borrar archivos existentes, preguntar al usuario.

---

## 4. Reglas de firmware que NO se rompen

Cada una viene de un error real ya resuelto o de una medición. No "simplificar" ninguna.

1. **La ISR captura `esp_timer_get_time()` como PRIMERA instrucción** y sale. Dentro de la ISR: nada de I2C, Serial, ESP-NOW, `malloc` ni `delay`. Marcar con `IRAM_ATTR`.
2. **El callback de ESP-NOW toma su timestamp como primera instrucción**, copia el mensaje y sale. El trabajo pesado (WebSocket, Serial, cálculos) va en `loop()` o en una tarea propia.
3. **Handshake de arranque (mensaje tipo 4) antes de adjuntar las ISR.** Sin esto, el nodo cuenta flancos espurios mientras el hub bootea (causó un desfase de exactamente 4 pulsos).
4. **No tocar el algoritmo de resync, la ISR ni la fórmula** `resultado = tHub − (tNodo − offset)` en los experimentos. Solo se agrega carga o registro.
5. **Serial a 921 600 baud con impresión diferida** al final de la corrida. Imprimir durante la corrida corrompe la salida y mete jitter.
6. **Arduino-ESP32 core 3.x:** el callback de recepción es `onRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len)`.
7. **Pin INT del VL53L1X:** activo en BAJO y LATCHEADO hasta que `read()` lo limpia.
   - ISR por `FALLING`.
   - `attachInterrupt` **después** de `startContinuous()` y con el pin ya limpio; si no, el sistema se cuelga sin error.
   - Red de seguridad: si pasan > 2 periodos sin INT y el pin está abajo, forzar `read()`.
8. **`sensor.init()` solo una vez** al arrancar. Para reconfigurar: `stopContinuous` → configurar → `startContinuous`.
9. **XSHUT:** se libera dejándolo en alta impedancia (INPUT), **nunca** forzándolo a HIGH (no tolera 5 V, el módulo trae pull-up). Reset: OUTPUT LOW, 10 ms, INPUT, 5 ms.
10. **I2C a 100 kHz** (400 kHz falló en protoboard; provisional, re-medir sobre PCB).
11. **Configuración del sensor:** modo corto, timing budget 20 ms, **IMP = 25 ms** (ranura real 23.28 ms = IMP × 0.931; ADR-011). Con IMP = 20 ms el chip se salta ranuras.
12. **Emparejamiento de eventos entre nodos (Exp. 1 en adelante): por proximidad temporal** (ventana ±100 ms tras aplicar offset), **no por número de secuencia**.

### Hardware de banco

- MAC hub (STA): `A4:F0:0F:64:AC:68` · MAC nodo (STA): `B0:CB:D8:CA:11:F0`
- Exp. 0: GPIO4 del hub → 330 Ω → GPIO16 del hub y GPIO16 del nodo. **Tierra común obligatoria.**
- Sensor: SDA 21, SCL 22, INT 16.

---

## 5. Página web local (`webapp/`)

Requisitos (sección 13.3 y REQ-F-05, REQ-NF-08):

- **Cero dependencias externas.** El teléfono conectado al SoftAP no tiene internet: nada de CDN, frameworks remotos ni fuentes externas. Todo el HTML, CSS y JS vive en el flash del ESP32.
- HTML, CSS y JS planos en **un solo archivo**, del orden de 20 KB (servir comprimido con gzip si conviene).
- Funciones: selección de atleta, armar el sistema, resultado en vivo (visible ≤ 2 s tras cruzar la meta), tabla de la sesión ordenada, configuración de distancias de puertas (ADR-010), descarga de CSV.
- Resultados en vivo por **WebSocket**. Clientes previstos: 1–2 (el SoftAP soporta 4–8).
- Tiempos reportados a **centésimas**; el sistema no distingue 5.10 de 5.12 (sección 6.1).
- Desarrollar y probar en el navegador de la computadora con **datos simulados** antes de embeberla.

Para el Experimento 0b se necesita además una **página de prueba pesada** (cientos de KB) con WebSocket y un **modo estrés que recarga cada 1 s**. Es distinta de la página de producto y vive en `experimentos/exp0b/`, no en `webapp/`; no mezclarlas.

Servidor en el ESP32: ESP Async WebServer 3.12.1 + Async TCP 3.5.0 (organización ESP32Async), fijadas el 23-oct-2026 y verificadas compilando el hub del 0b con core 3.3.11. Un hub con página pesada necesita `PartitionScheme=huge_app` (`ARD_OPCIONES` en `tools/ard.sh`).

---

## 6. Toolchain (medido en esta máquina, 23-oct-2026)

El entorno es **WSL2 sobre Windows**. Las placas USB solo las ve Windows, así que todo lo que toca hardware se ejecuta con binarios de Windows llamados desde WSL.

| Herramienta | Ruta / valor |
|---|---|
| arduino-cli 1.5.1 (viene con el Arduino IDE) | `"/mnt/c/Users/aagus/AppData/Local/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe"` |
| Core | `esp32:esp32` **3.3.11**, FQBN `esp32:esp32:esp32` |
| Carpeta de librerías (Windows) | `C:\Users\aagus\OneDrive\Documents\Arduino\libraries` |
| Librerías instaladas relevantes | `VL53L1X` (Pololu) 1.3.1 · **ESP Async WebServer 3.12.1** y **Async TCP 3.5.0** (ESP32Async; compilan con core 3.3.11) |
| Python con pyserial (Windows) | `/mnt/c/Users/aagus/AppData/Local/Programs/Python/Python311/python.exe` (pyserial 3.5) |
| Python de WSL | `python3` sin pyserial ni matplotlib. El `.venv` del repo tiene matplotlib, pymupdf y **Playwright + Chromium** (pruebas de la webapp, capturas, PDFs desde HTML) |
| esptool 5.3.1 (viene con el core) | `/mnt/c/Users/aagus/AppData/Local/Arduino15/packages/esp32/tools/esptool_py/5.3.1/esptool.exe` |
| Puertos vistos | COM3, COM4, COM11, COM12 no son ESP32 (no responden a esptool); las placas aparecen como otro COM al conectarlas |

Scripts de banco (`tools/`):

| Script | Corre con | Qué hace |
|---|---|---|
| `identificar_puertos.py` | `python3` (WSL) | Lee la MAC de fábrica de cada COM con esptool y dice si es hub o nodo. **Reinicia las placas.** |
| `logger_serial.py` | Python de **Windows** | Guarda el serial crudo a un archivo; termina con el marcador `--fin`, `--max-s` o `--idle-s`. Rutas con `wslpath -w` |
| `resumen_corrida.py` | `python3` (WSL) | σ, media, eventos y pérdidas de un CSV tipo Exp. 0/0b, en 4–5 líneas |
| `ard.sh` | bash (WSL) | `compile <sketch>`, `upload <sketch> <COMn>`, `boards`: arduino-cli con rutas convertidas y salida filtrada |

Placa hub identificada en **COM7** (23-oct-2026); el número de COM puede cambiar al reconectar, por eso siempre se identifica por MAC.

Notas:
- arduino-cli.exe recibe rutas de Windows. Para compilar un sketch del repo, pasarle la ruta con `wslpath -w <carpeta_del_sketch>`.
- El puerto serial se lee con el Python de Windows (pyserial), no con el de WSL: WSL2 no ve los COM.
- **Logging serial:** script en `tools/` que lea el puerto a 921 600 baud y escriba a un archivo con el nombre del escenario (p. ej. `exp0b_C0.csv`). Arrancar el logger **antes** de la corrida.
- Solo un programa puede tener abierto el puerto. Si el monitor del Arduino IDE está abierto, cerrarlo antes de subir o leer.
- Abrir el puerto normalmente **reinicia** el ESP32.
- Hay dos placas conectadas: **confirmar qué puerto es el hub y cuál el nodo** antes de flashear (leer la MAC que imprime cada placa al arrancar).
- El usuario hace todo lo físico (cableado, teléfonos, blancos del sensor). Avisarle cuándo le toca y esperar su confirmación.

Pendientes conocidos:
- `experimentos/exp0/graficar.py` lee `datos_raw.csv`, pero el archivo se llama `exp0_datos.csv`.

---

## 7. Forma de trabajar

- **Principio rector:** toda decisión técnica lleva un número o un criterio de prueba. Si no, es una preferencia y se marca como tal.
- **Predicciones antes de medir.** Si un experimento tiene predicción escrita, no ajustarla después de ver los datos.
- Distinguir siempre lo **medido** de lo **provisional** o **estimado** (el Documento Maestro tiene una tabla de firmeza de la evidencia).
- Cambios mínimos y comentados en los sketches de experimentos; explicar en el comentario *por qué*, no solo qué.
- Datos crudos (`.csv`) y gráficas de cada experimento se guardan en la carpeta del experimento junto a su reporte.
- **Commits pequeños**, uno por cambio funcional, con mensaje en español que diga qué y por qué. Hacer `push` solo cuando el usuario lo indique.

---

## 8. Documentos de referencia

- `docs/DASH_Documento_Maestro_v2.3.docx` — arquitectura, requisitos, presupuesto de error, ADRs
- `experimentos/exp0/experimento0_resultados.md` — Experimento 0 completo
- `docs/experimento0b_contexto.md` — plan del Experimento 0b (escenarios C0, S1, S2, S3; CSV extendido; criterios de éxito; trampas de canal y MAC con SoftAP)
- `experimentos/exp0/prueba_0_A/`, `prueba_0_B/` — firmware base del hub y del nodo
- `experimentos/sensor_vl53l1x/sensor_vl53l1x_resultados.md` — caracterización del sensor (smoke test, v3, v5, corrida larga): cadencia, IMP, margen
- `experimentos/exp0b/experimento0b_resultados.md` — Experimento 0b (hub con SoftAP y carga web)
- `webapp/README.md` y `webapp/PROTOCOLO.md` — página del coach y contrato hub ↔ página
- `hardware/datasheets/README.md` — hojas de datos de las piezas que se compran (por código LCSC), con qué se verificó en cada una
- `hardware/export/` — esquemático exportado (PDF, netlist, resumen de redes, BOM, ERC) para revisarlo sin KiCad; `hardware/REVISION_CODEX.md` — instrucciones de la revisión externa (R1)
- `hardware/guia_esquematico/guia_esquematico.pdf` (v4.9), `hardware/auditoria_guia_v3.md`, `docs/adr/ADR-013-modulo-soldado-pcba.md` y `docs/adr/ADR-014-carga-compartida.md` — placa de producto
- Gráficas: `.venv/bin/python <script>` (venv local con matplotlib, ignorado por git; recrear con `python3 -m venv .venv && .venv/bin/pip install matplotlib`)

---

## 9. Herramientas de Claude Code en este proyecto

| Pieza | Archivo | Qué hace |
|---|---|---|
| Agente **runner** | `.claude/agents/runner.md` | Toda compilación, flasheo y corrida en placa pasa por él. Identifica cada COM por MAC y solo flashea si coincide con el rol; captura a archivo y devuelve ~15 líneas (estado, archivo, σ/tabla). Si hace falta algo físico, se detiene y lo pide. No edita sketches ni hace commits. |
| Skill **documentar** | `.claude/skills/documentar/SKILL.md` | "documenta" / "haz el reporte": reporte con el formato del Exp. 0, predicción contra resultado, y actualiza `docs/ESTADO.md` |
| Hook **proteger_datos** | `.claude/hooks/proteger_datos.py` (PreToolUse) | Bloquea editar, truncar o borrar un `.csv`/`.txt` existente en `experimentos/`. Crear nuevos y renombrar con `mv` sí se permite |
| Hook **revisar_webapp** | `.claude/hooks/revisar_webapp.py` (PostToolUse) | Tras editar `webapp/`, avisa si hay recursos externos o si pasa de 30 KB |
| Permisos | `.claude/settings.json` | Compilar, `boards`, resumen y git de solo lectura sin pedir confirmación. Subir firmware sí la pide |

Flujo normal: pedir la corrida → el runner la ejecuta y devuelve el resumen → "documenta" → commit.
