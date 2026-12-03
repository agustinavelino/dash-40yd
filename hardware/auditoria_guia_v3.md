# Auditoría de la guía del esquemático v3

- **Qué se auditó:** `hardware/guia_esquematico/guia_esquematico.html` (fuente del PDF), versión 3 del 29-oct-2026, contra el Documento Maestro v2.3 (11.2, 12, 15), el ADR-013 y las hojas de datos.
- **Cuándo:** 9 al 12 de noviembre de 2026. El proyecto de KiCad (`hardware/dash_nodo/`) todavía estaba vacío: se auditó el plan, no un esquemático dibujado.
- **Resultado:** la arquitectura se sostiene. Se encontraron 5 errores o huecos reales en la guía, 2 contradicciones con el Maestro y 4 decisiones de diseño. Todo lo aplicable ya está en la **guía v4** (12-nov-2026) y en el **ADR-014**.
- **Método:** cada hallazgo se verificó contra una fuente antes de documentarlo. Los que no se sostuvieron se dejan abajo, marcados como retirados, para que no se vuelvan a levantar.

## 1. Hallazgos confirmados

| # | Hallazgo | Evidencia | Qué se hizo en la v4 |
|---|---|---|---|
| H1 | **Al TPS63021 le faltaban pines y los capacitores no cumplían la hoja de datos.** La guía no decía qué hacer con PS/SYNC, VINA ni PG, y sugería 10 µF a la salida | TI SLVS916I (rev. I, oct-2019). Tabla de pines: PS/SYNC *"must not be left open"*; PG *"can be left open"*. 8.2.2.5: VINA con 0.1 µF, *"must not be higher than 0.22 µF"*. 8.2.2.3: *"recommended nominal output capacitors are three times 22 µF"*; la tabla 1 solo admite 2×22, 3×22, 4×22 o ≥ 100 µF con 1.5 µH. 8.2.2.4: 10 µF a la entrada y *"if the input supply is located more than a few inches"*, ~47 µF adicionales (aquí la celda llega por cables y pasa por el interruptor). 8.2.2.3: *"no upper limit for the output capacitance"*: los 470 µF del bulk son válidos | PS/SYNC a VIN (modo PWM fijo), VINA a VIN con 100 nF, PG al aire, salida 3 × 22 µF, entrada 2 × 10 µF + 47 µF |
| H2 | **R4 y R14 "sin soldar en la primera energización" no es compatible con el ensamblado de fábrica.** La guía les daba código LCSC y no los incluía en la lista de piezas sin poblar (A8) | JLC solda todo lo que viene en la BOM y ensambla las 5 placas iguales (ADR-013) | R4 y R14 pasan a DNP y se sueldan a mano (1206) después de probar cada bloque. Junto a R4 van pads para medir corriente con un amperímetro en serie |
| H3 | **Designadores repetidos.** R23 y R24 eran el NTC (hoja 2) y también el LED y el buzzer (hoja 5) | Texto de la guía v3, secciones 5 y 7 | Interfaz renumerada (R25, R26) |
| H4 | **La carga no termina en el uso normal de banco.** El TP4056 no separa la carga de la celda del consumo del sistema y no tiene temporizador. Para programar, el interruptor tiene que estar encendido, y el sistema consume ~80–120 mA, más que el corte de fin de carga (C/10 = 58 mA con 580 mA). Además, sin celda no se puede programar | Hoja del TP4056 (terminación a C/10, sin temporizador). El ADR-013 ya lo anotaba como limitación; lo nuevo es que pasa en cada sesión de banco | **ADR-014:** carga compartida con 3 piezas Basic. Aprobado por el usuario el 12-nov |
| H5 | **El Maestro se contradice con la guía sobre la carga.** El Maestro 11.2 y la tabla de riesgos (17) prohíben cargar "con el gabinete cerrado"; la guía v3 dice que el USB-C "queda expuesto en el gabinete" | Maestro v2.3, 11.2 y 17; guía v3, sección 5 | El usuario decidió USB accesible con tapón de TPU y NTC poblado. Cambio propuesto para el Maestro v2.4 (ver sección 4). Confirmar la nueva regla |
| H6 | **Fuga del TVS en estado apagado.** El SMAJ5.0A está siempre conectado a la celda, antes del corte del DW01A, así que también descarga una celda que ya llegó al corte por sobredescarga | LCSC C10758 (RUILON SMAJ5.0A): Ir máxima de **800 µA a 5 V**. A 4.2 V seguramente es mucho menor; no hay dato | Se mide en la primera placa, junto con la fuga del diodo del ADR-014. Criterio propuesto en la guía v4, sección 10 |
| H7 | **Falta una forma de programar si el USB o el CH340C fallan.** Sin ella, una falla en ese bloque deja la placa inservible, y el ADR-013 ya califica de alto el riesgo de no poder rehacer la placa | ADR-013, Consecuencias | Header 1×6 sin poblar (3V3, GND, TXD0, RXD0, EN, IO0) y una resistencia de 1 kΩ entre el TXD del CH340C y RXD0, para que un adaptador externo pueda imponerse sobre el CH340C |
| H8 | **El sensor de temperatura del Maestro no sirve en campo.** El NTC del TP4056 solo funciona con USB conectado, porque su divisor se alimenta de VBUS | Hoja del TP4056; guía v3, sección 5 | NTC de placa a GPIO35 (ADC1). Ver la sección 3 |

### Nota sobre VINA

La figura de la aplicación típica de la revisión I (figura 7) **no dibuja la unión entre VINA y VIN**; el historial de cambios dice *"removed the connection from VINA to VIN"*. Aun así, todas las condiciones de prueba de la hoja usan `VIN = VINA` y el bloqueo por bajo voltaje (UVLO) se mide en VINA. La guía v4 une VINA a VIN y lo marca **PENDIENTE de comparar con el esquemático de la tarjeta de evaluación de TI**.

**Cerrado el 16-nov-2026 (guía v4.2): VINA no se une a VIN.** La tarjeta de evaluación (TI SLVU365, figura 9) deja VINA solo con C8 de 0.1 µF a GND, y el diagrama de bloques del TPS63021 (SLVS916I, figura 4) muestra que VINA ya se alimenta de VIN por una resistencia interna: con el capacitor forma un filtro RC, y un cable externo VINA–VIN se lo salta. `VIN = VINA` en las condiciones de prueba describe el voltaje con que se mide, no un cable. EN y PS/SYNC siguen a VIN, como en la tarjeta de evaluación.

## 2. Hallazgos retirados o rebajados

| Lo que se dijo | Por qué se retira | Estado |
|---|---|---|
| "Faltan PWR_FLAG" | La guía v3 ya decía "en +3V3 si el ERC lo pide" y advertía en A3 que las piezas importadas traen mal el tipo de pin (se comprobó: todos los pines importados con easyeda2kicad son `unspecified`). Solo faltaba 3V3_MOD, y el ERC lo señala de todos modos | Precisión. Se agregaron 3V3_MOD y las redes nuevas a la lista de PWR_FLAG |
| "El bulk está en la red equivocada" | Con R14 soldado, +3V3 y 3V3_MOD son el mismo nodo eléctrico | Claridad de texto. La v4 lo pone en 3V3_MOD, junto al pin VDD |
| "El cable del sensor sale del gabinete: falta protección contra estática y contra cortos" | Salió del Maestro 12.1 ("hacia el gabinete del sensor") y del BOM (8 prensaestopas, cable de 6 hilos). El usuario decidió **un solo gabinete con el sensor adentro**: el cable es interno y corto | Retirado. El Maestro 12.1 y el BOM se corrigen en la v2.4 |
| "580 mA de carga superan los 500 mA de USB 2.0" | Es cierto según la norma, pero casi ninguna laptop lo hace cumplir | Con el ADR-014 el USB alimenta además al sistema; la carga se bajó a 400 mA (R9 = 3 kΩ, decidido el 15-nov; ver el ADR) |
| "Header de expansión" | No es un error, es una sugerencia | Decisión pendiente del usuario |

## 3. Decisiones del usuario (11 y 12 de noviembre de 2026)

| Tema | Decisión | Razón o evidencia |
|---|---|---|
| Pull-ups de I2C | **No se agregan.** Las de la placa siguen dibujadas pero sin poblar | Medido por el usuario: 10 kΩ entre SDA y VIN en el módulo TOF400C. A 100 kHz, con ~50 pF de bus interno, la subida es ≈ 0.85 · 10 kΩ · 50 pF ≈ 0.42 µs, contra 1 µs permitido. A 400 kHz (0.3 µs) haría falta menos de ~35 pF: **hipótesis** de por qué 400 kHz falló en el protoboard (Maestro 12.2), no medida. Nota: en las pruebas también estuvieron activos los pull-ups internos del ESP32 (`Wire.begin()` del core 3.3.11, `esp32-hal-i2c-ng.c:131`, e `INPUT_PULLUP` en el INT), de ~45 kΩ |
| NTC de la celda | **Se pobla** (antes: dibujado y sin poblar, 31-oct) | Criterio del usuario: no es opcional |
| Gabinete | **Uno solo, con el sensor adentro**, impreso en **ASA beige**; el gabinete se diseña alrededor de la PCB | Menos trabajo que una segunda caja; ASA aguanta el sol y el color claro absorbe menos |
| Sensor | **Pieza impresa en cuña** dentro del gabinete, con la ventana paralela al sensor, visera y empaque; cuñas intercambiables de 15°, 20° y 25° | Maestro 8.2 da un rango de inclinación, no un valor; el Exp. 3 elige con datos |
| Entradas (USB, etc.) | **Tapones de TPU** | Lluvia ligera (REQ-NF-06) |
| Ventilación | **Se decide después de medir** la temperatura de la celda al sol (Exp. 2). Orden si hace falta: techito con espacio de aire → persianas hacia abajo → compuertas | La electrónica disipa < 1 W; el sol aporta varios watts sobre las paredes. Un ventilador en caja sellada no saca calor |
| Rol | **DIP de 2 posiciones** adentro, fijado una vez; rótulo y color por fuera | 4 roles = 2 bits. Un selector de 16 posiciones sobra. Un rol en el código rompe el binario único (ADR-009). La asignación desde el hub queda como posible ADR futuro |
| Carga compartida | **Aprobada** | ADR-014 |
| Temperatura de placa | **NTC de 100 kΩ** a GPIO35, sujeto a que haya pieza. Alternativa: NTC de 10 kΩ con el divisor alimentado desde un GPIO | Con 10 kΩ / 10 kΩ el divisor gasta ~165 µA siempre, ~3 veces el consumo dormido estimado; con 100 kΩ, ~16 µA |
| Buzzer | **En las 4 unidades**, más grande que el MLT-5030, con orificio acústico en el gabinete | Montaje de los trípodes (REQ-NF-04). Criterio propuesto: se escucha a 15 m con ruido de entrenamiento. El LED, con su ventanita o guía de luz |
| Agujeros de montaje | Sí | — |
| OTA | **Se evalúa cuando esté definido el firmware del hub.** Lo único que toca el hardware es la flash (N4 contra N8) | La OTA necesita dos copias del programa en la flash |

## 4. Cambios pendientes para el Documento Maestro v2.4

- **12.1:** "Conector polarizado de 6 vías hacia el gabinete del sensor" → conector interno; un solo gabinete.
- **15.1:** quitar o reducir los prensaestopas y el cable de 6 hilos; "Cable Micro USB" → USB-C.
- **11.2, 12.4 y 17:** regla de carga. Propuesta: "no cargar en campo, al sol ni mojado" en lugar de "no cargar con el gabinete cerrado", ahora que el NTC va poblado y la carga termina bien (ADR-014). **Falta la confirmación del usuario.**
- **12.1 y 12.2:** carga compartida (ADR-014); "los 5 V solo van al cargador" cambia.
- **12.1:** buzzer en las 4 unidades; NTC de placa; header de programación.
- **18:** agregar el ADR-014.
- **15.1:** "Portapilas 18650" → celda 18650 con lengüetas soldadas de fábrica y cable con JST PH polarizado a J1 (opción A, 2-dic-2026; auditoría §15). Q1 se queda.

## 5. Lo que estaba bien

- Una sola fuente en el riel de 3.3 V. Con el ADR-014 sigue así: el USB alimenta la *entrada* del buck-boost, nunca el riel.
- BAT- separado de GND, con la explicación de por qué.
- Pines de arranque libres, GPIO12 sin pull-up, batería por ADC1, pines del sensor iguales a los validados en banco.
- XSHUT sin pull-up propio; pull-ups opcionales a SENS_VIN (evita alimentar el sensor por sus pines); sensor apagado mientras arranca el ESP32.
- Orientación del MOSFET de polaridad inversa: correcta.
- Ventana del NTC de la celda: ~4 a ~39 °C, recalculada con 6.8 kΩ y B = 3950 (la v3 decía ~3 a ~41 °C).
- Etiquetas de firmeza y ruteo condicionado a E1.

## 6. Fuentes

- Texas Instruments, *TPS63020, TPS63021 High Efficiency Single Inductor Buck-Boost Converter With 4-A Switches*, SLVS916I, revisión de octubre de 2019. <https://www.ti.com/lit/ds/symlink/tps63020.pdf>
- LCSC C10758, SMAJ5.0A (RUILON). <https://www.lcsc.com/product-detail/C10758.html>
- Arduino-ESP32 core 3.3.11, `cores/esp32/esp32-hal-i2c-ng.c`, línea 131.
- `hardware/dash_nodo/lib/dash.kicad_sym` (tipo de pin de las piezas importadas).

## 7. Revisión de la hoja de energía contra las hojas de datos (16-nov-2026, guía v4.3)

Cada pieza se comparó contra la hoja de datos **del fabricante del código LCSC que se compra**, no contra la de otro fabricante con el mismo número de parte. Las conexiones se compararon contra la netlist del archivo de KiCad del usuario (exportada con `kicad-cli`; versión guardada a las 13:41 del 16-nov, que todavía no tenía cableado el buck-boost).

| Pieza (LCSC) | Hoja consultada | Qué se comprobó | Resultado |
|---|---|---|---|
| DW01A (C351410, PUOLOP) | PUOLOP DW01A rev. B, p. 2–4 | Pinout (1 OD, 2 VM = CS en KiCad, 3 OC, 4 TD, 5 VCC, 6 GND); aplicación típica R1 100 Ω, C1 0.1 µF, **R2 1 kΩ**; TD | **Corregido: R3 de 2 kΩ a 1 kΩ.** La hoja de H&M que enlaza KiCad también dice 1 kΩ; los 2 kΩ no salen de ninguna. TD se queda sin conectar (ver abajo) |
| FS8205A (C2830320, TECH PUBLIC) | TECH PUBLIC FS8205A, p. 1–2 | Pinout 1 S1, 2 D, 3 S2, 4 G2, 5 D, 6 G1; VGS ±10 V; RDS(on) ≤ 25 mΩ a 4.5 V y ≤ 31.5 mΩ a 2.5 V | Bien. Con el umbral de sobrecorriente del DW01A (130–170 mV) y dos MOSFET en serie, el corte queda en ~2.3–4.4 A, arriba de los picos de la placa (~0.6 A desde la celda) |
| AO3401A (C15127, AOS) | AOS rev. 3.1 | Pinout SOT-23 (1 G, 2 S, 3 D); VGS ±12 V; RDS(on) < 85 mΩ a −2.5 V | Bien. Q1 y Q7 ven VGS ≈ −VCELDA (≤ 4.3 V) |
| SMAJ5.0A (C10758, RUILON) | RUILON SMAJ, rev. DEC-16 | VRWM 5.0 V, VBR 6.40–7.25 V, VC 9.2 V a 43.5 A, IR ≤ 800 µA a 5 V | Bien. El símbolo de KiCad (hereda de SM6T6V8A) nombra sus pines A1/A2 aunque es unidireccional; el pin 1 es el cátodo (la barra) y en el archivo va a `BATP`, que es lo correcto. VC < 10 V, el máximo de VDD del DW01A |
| SMD1206P150TF (C20802, RUILON) | RUILON SMD1206, A6/2026-03 | Ihold 1.5 A, Itrip 3.0 A, Vmax 6 V, R 0.025–0.13 Ω | Bien. Ihold baja a ~1.17 A a 50 °C y ~1.06 A a 60 °C (tabla de reducción por temperatura) |
| B5819W (C8598, JSCJ) | JSCJ B5817W–B5819W, rev. D | 40 V, 1 A, VF ≤ 0.6 V a 1 A, IR ≤ 1 mA a 40 V | **Corregido el texto:** la guía decía que caía 0.15–0.4 V; cae hasta 0.6 V. Con USB, `VPATH` queda en ~4.4–4.7 V. El umbral de "USB conectado" en `VBAT_ADC` queda pendiente de medir |
| TP4056 (C16581, Top Power) | Top Power rev. 2.4 | CE a VCC; 10 µF en VCC y BAT; LED con 1 kΩ; TEMP 45–80 % de VCC; I = 1100 V / RPROG | Bien en conexiones. **Corregido el texto:** 3 kΩ dan ~370 mA por la fórmula (la tabla dice 400), ±15 %. La hoja trae una errata en los máximos absolutos (BAT −0.3 a 0.7 V; debe ser ~7 V) |
| TPS63021 (C202140, TI) | SLVS916I y SLVU365 | Pinout y almohadilla térmica (pad 15 en la huella importada); VINA; capacitores | Bien con la corrección de VINA de la v4.2 |
| CKCS5040-1.5uH (C5120877, CENKER) | CENKER CKCS | 1.5 µH, Isat 6.3 A, Irms 4.0 A, DCR 18 mΩ | Bien. La hoja lista el 1.5 µH como /N (±30 %); LCSC lo vende como /M. Con la ecuación 2 de TI (2.4 V de entrada, 0.6 A de salida) el pico es ~1.1 A |

### C19: de cerámico a polímero (23-nov-2026, guía v4.4)

La v4.3 ponía el bulk de 47 µF de entrada del TPS63021 como cerámico de 1206, sin justificarlo. La hoja de TI (8.2.2.4) lo pide *"electrolytic or tantalum"*. Con resistencia interna (ESR), el bulk amortigua el rebote LC entre los cables y los cerámicos al cerrar el interruptor o enchufar el USB; además, un cerámico de 47 µF en 1206 pierde más de la mitad de su capacidad a 4–5 V y el polímero no.

- **Tántalo común (MnO2), descartado:** la hoja del CA45 (C136751, sección 9.2.2) pide trabajar a 1/3 del nominal en circuitos de baja impedancia (carga instantánea > 300 mA o subida < 1 ms, como una batería con interruptor) y dice que ~90 % de sus fallas son cortos o fuga. Para 5.5 V harían falta ≥ 16.5 V de nominal, y un corto quedaría directo sobre la celda.
- **Polímero de tántalo, elegido:** Panasonic 10TPE47MAZB (C147768): 47 µF, 10 V, ESR 35 mΩ, caja B (3528), 7 532 piezas en stock el 23-nov, la mayor existencia entre los polímeros de 47 µF / 10 V. Alternativa: KEMET T520B476M010ATE035 (C141441, 4 440 en stock), misma huella y ESR. La hoja del T520 recomienda usarlo hasta el 90 % del nominal (≤ 10 V): 9 V contra 5.5 V como máximo aquí.
- **Lo que no resuelve:** el sobretiro al enchufar el USB con el interruptor apagado depende de C7 (10 µF cerámico en VCC del TP4056) y del cable. Se revisa con la hoja 2 y se mide en la primera placa.

### Hallazgo retirado: "TD del DW01A va conectado a OD"

Otra revisión leyó en la página 3 de la hoja de PUOLOP que TD va unido a OD. No es así: la línea horizontal que pasa por TD, OD, OC y VM es el **contorno del integrado** (sigue por arriba hasta VCC y cierra el rectángulo con la leyenda "DW01A"). Los cables salen hacia afuera: VCC y GND a la izquierda, VM a la derecha, OD y OC hacia abajo. De TD no sale ninguno. Si esa línea fuera un cable, OD, OC y VM estarían en corto y no podrían controlar los dos MOSFET por separado. La tabla de pines describe TD como *"Test pin for reduce delay time"*. El símbolo de KiCad lo marca como `no_connect`. **TD se queda sin conectar.**

### Lo que estas hojas no resuelven

- Fuga real de D1 y D6 a 4.2 V con el sistema apagado (las hojas solo dan el máximo a 5 V y a 40 V): ya está en la sección 10 de la guía.
- `VSYS` con USB conectado, para fijar el umbral de "USB conectado".
- Sobretiro al cerrar el interruptor o al enchufar el USB con capacitores cerámicos a la entrada (máximo absoluto del TPS63021: 7 V). Estimado: la resistencia en serie (PTC, Q1, Q7 y FS8205A, ~0.2–0.3 Ω) amortigua el cierre del interruptor. El enchufe del USB depende del cable. Se mide en la primera placa.
- Temperatura del FS8205A, del PTC y del inductor dentro del gabinete.

Fuentes adicionales: hojas de datos enlazadas desde las páginas de LCSC de cada código de la tabla (consultadas el 16-nov-2026); PUOLOP DW01A en <https://cdn.promelec.ru/upload/items/2024/07/19/PUOLOP-DW01A_.pdf>; H&M DW01A en <https://hmsemi.com/downfile/DW01A.PDF>; TI SLVU365 (TPS63020EVM-487).

## 8. Revisión de la hoja 2 (`2_usb_charging`) contra las hojas de datos (23-nov-2026, guía v4.5)

El archivo `usb_charging.kicad_sch` del usuario estaba **vacío** el 23-nov (solo el encabezado), así que no hubo netlist que comparar: se revisó lo que la guía (sección 5) pide dibujar, contra la hoja del fabricante de cada código LCSC (`hardware/datasheets/2_usb_carga/`) y contra los símbolos y huellas de KiCad 10 instalados. La comparación contra la netlist queda para cuando el usuario dibuje la hoja.

| Pieza (LCSC) | Hoja consultada | Qué se comprobó | Resultado |
|---|---|---|---|
| USBLC6-2SC6 (C7519, ST) | ST Doc ID 11265 **rev. 5 (oct-2011)** | Pinout SOT23-6 (1/6 I/O1, 2 GND, 3/4 I/O2, 5 VBUS) contra el símbolo de KiCad; topología interna (2.1); VBR ≥ 6 V a 1 mA (sin máximo); figuras 14 y 15 | Pinout bien. **Cambio: pin 5 a `+3V3` con 100 nF (C23), no a `VBUS`** (ver abajo). La hoja es vieja; ST tiene revisiones posteriores y st.com bloquea la descarga automática: bajarla a mano |
| TP4056 (C16581, Top Power) | Top Power rev. 2.4, p. 3, 5, 7, 10, 13 | Pinout contra el símbolo `TP4056-42-ESOP8` (1 TEMP … 8 CE, 9 EPAD); aplicación típica 1 (LED rojo en CHRG, verde en STDBY, 1 kΩ desde VCC); TEMP 43–45 % / 80–82 %; p. 13, capacitor de VCC | Bien en conexiones. **Cambio: R30 de 1.5 Ω en serie con C7**, como pide la p. 13 contra el sobretiro al enchufar. Ventana del NTC con tolerancias: ~1.5–4 °C y ~39–41 °C |
| CH340C (C84681, WCH) | WCH CH340DS1 **V3C** (2024) | Pinout SOP-16 contra el símbolo de KiCad; R232 (pull-down interno); pin 7 "must be suspended"; pin 8 OUT# en lotes nuevos; UD+/UD− sin resistencias; 7.6 (misma fuente que el microcontrolador); 6.3 (3.3 V); 6.1 (temperatura); baudios | Bien. **Resuelto lo que la guía dejaba abierto:** R232 puede quedar al aire. El conexionado de la guía es el de la figura 7.6. Límites nuevos en la guía: VCC 3.1–3.6 V; operación −20 a 70 °C (−40 a 85 °C en lotes que empiezan con 4). 921 600 baud está en la lista; error de transmisión < 1.2 %, tolerancia de recepción ~2 % |
| TYPE-C-31-M-12 (C165948, HRO) | Dibujo HRO, 2020-12-08 | Tabla de pines (A6/B6 DP, A7/B7 DN, A5/B5 CC, A8/B8 SBU); huella recomendada contra `USB_C_Receptacle_HRO_TYPE-C-31-M-12` de KiCad 10; 5 A, 20 V, −30 a 80 °C | Pines bien. **Huella:** posiciones iguales, pero las ranuras de la carcasa del lado de la orilla miden 0.6 × 1.4 mm en la hoja y 0.6 × 1.2 mm en KiCad, y los postes Ø 0.60 contra Ø 0.65. Se corrige antes de rutear (guía, sección 10) |
| MMBT3904 (C20526, JSCJ) | JSCJ rev. 2.1 | Pinout 1 B, 2 E, 3 C contra `Q_NPN_BEC`; VEBO 6 V | Bien. En el auto-reset la unión B-E ve hasta 3.3 V en inversa (DTR bajo, RTS alto), debajo de 6 V |
| KT-0603R (C2286, KENTO) | KENTO A.0, 2018 | VF 1.8–2.4 V a 20 mA; IF máx. 25 mA; VR 5 V | Bien. D2 con 1 kΩ desde 5 V y VOL ≤ 0.6 V: ~2.5–3 mA. D4 (hoja 5) con 100 Ω desde 3.3 V: ≤ ~15 mA, debajo de 25 mA |

### Hallazgo principal: el CH340C alimentaba `VBUS` por dentro del USBLC6 (confirmado con las hojas; el voltaje es estimado)

La cadena, pieza por pieza:

1. El CH340C trae el pull-up de D+ por dentro (WCH, 5.1: *"built-in USB pull-up resistor"*) y no tiene pin para detectar VBUS. Se alimenta de `+3V3` (figura 7.6), así que el pull-up está activo siempre que el sistema esté encendido, haya USB o no.
2. El USBLC6 tiene un diodo de cada I/O a su pin 5 (ST, 2.1: *"rail to rail topology"*, V<sub>CL+</sub> = V<sub>TRANSIL</sub> + V<sub>F</sub>). Con el pin 5 en `VBUS`, D+ a 3.3 V empuja corriente hacia `VBUS`.
3. Sin USB, la única carga de `VBUS` es R28 (10 kΩ) en paralelo con R23 + NTC (~16.8 kΩ a 25 °C); el TP4056 está por debajo de su UVLO. **Estimado:** (3.3 − ~0.6) V × 6.3 kΩ / (6.3 + 1.5) kΩ ≈ **2.2 V** en `VBUS`, con ~0.3 mA del riel de 3.3 V.
4. Esos 2.2 V están en el gate de Q7 (ADR-014). Con la celda a 3.3–3.6 V, V<sub>GS</sub> ≈ −1.1 a −1.4 V. El umbral del AO3401A es de −0.5 a −1.3 V (hoja de AOS) y su R<sub>DS(on)</sub> solo está especificada hasta −2.5 V. Q7 queda medio apagado durante buena parte de la descarga, y la corriente del sistema pasa por su diodo interno: ~0.7 V perdidos y, a 0.6 A, ~0.4 W en un SOT-23 (R<sub>θJA</sub> 100–125 °C/W). Es justo el modo de campo: sistema encendido, sin USB.

**Corrección (PROPUESTA, guía v4.5):** el pin 5 del USBLC6 a `+3V3` con 100 nF (C23). Los diodos sujetan D+/D− a 3.3 V + V<sub>F</sub>, el pull-up nunca los hace conducir y nada alimenta `VBUS`. La misma hoja de ST conecta así ese pin en la figura 15 (al voltaje del transceptor, con 100 nF). Con el interruptor apagado no hay pull-up, así que el host no maneja las líneas y nada entra a `+3V3` por ahí. Se pierde el zener del USBLC6 sobre `VBUS`: lo cubre R30 (siguiente punto), y la descarga electrostática en `VBUS` la absorbe C7 (estimado: 8 kV × 150 pF = 1.2 µC en 10 µF son ~0.12 V).
Alternativa no elegida: un protector de dos líneas sin diodo hacia VBUS; habría que elegir pieza y revisar su hoja.
Prueba en la primera placa: `VBUS` con el interruptor encendido y sin cable. Predicción ~0 V; criterio propuesto < 0.3 V.

### Sobretiro al enchufar el USB (pendiente de la sección 7)

Con el interruptor apagado, que es como se carga normalmente, D6 no ve nada detrás del interruptor abierto y en `VBUS` solo queda C7, cerámico. La hoja del TP4056 (p. 13) lo advierte: *"high voltage transients can be generated … connecting the charger input to a live power source. Adding a 1.5 Ω resistor in series with a ceramic capacitor will minimize start-up voltage transients."* **Estimado** con un cable de ~1 µH y ~0.2 Ω: ζ ≈ 0.3 y un pico de ~6.8 V, debajo de los 8 V del TP4056 pero con poco margen. Con R30 de 1.5 Ω, ζ ≈ 2.7 (sobreamortiguado). Con el interruptor encendido, el pico pasa por D6 a `VBB` (máximo del TPS63021: 7 V), donde C19 (polímero) lo amortigua. **Corrección (PROPUESTA):** R30 de 1.5 Ω en serie con C7. Se mide en la primera placa (guía, sección 10; criterio propuesto: pico < 7 V).

### ERC: dos `PWR_FLAG` que chocan

En KiCad 10, el pin `BAT` del TP4056 y el `V3` del CH340C son de tipo `power_out`. La guía pedía `PWR_FLAG` en `BATP` y en `+3V3`; dos `power_out` en la misma red son error de ERC. **Corrección:** sin `PWR_FLAG` en esas dos redes (A11, sección 9 y hoja de referencia). En modo 3.3 V, `V3` en realidad es una entrada (WCH 5.1), pero para el ERC basta con que esa red ya tenga un `power_out`.

### Hallazgos retirados

- **"El auto-reset pelea con el DTR# como pin de configuración"** (WCH 5.1: DTR# se lee al enumerar; con 4.7 kΩ a GND pide más corriente al host). Con el circuito de la DevKitC, DTR# queda arriba (por Q4 desde RTS# o por sí solo), que es la configuración por omisión. No cambia nada.
- **"El CH340C necesita los dos 100 nF o solo uno"**: la figura 7.6 dibuja exactamente dos (C41 y C42) con `V3` unido a `VCC`. Se quedan los dos.

### Lo que estas hojas no resuelven

- El voltaje real de `VBUS` sin USB (depende de la V<sub>F</sub> del USBLC6 a ~0.3 mA, que la hoja no da) y el sobretiro real al enchufar (depende del cable). Ambos se miden en la primera placa.
- Si el fabricante ensambla la carcasa de inserción del USB-C en el mismo paso que lo SMD, y a qué costo (H2).
- Qué lote de CH340C se recibe (determina si su límite es 70 u 85 °C).
- Revisión vigente de la hoja del USBLC6 (la de LCSC es la rev. 5 de 2011).

Fuentes: hojas de `hardware/datasheets/2_usb_carga/` (descargadas de LCSC el 22-nov-2026); AOS AO3401A rev. 3.1 (`1_energia/`); símbolos `Battery_Management`, `Interface_USB`, `Power_Protection`, `Connector` y `Transistor_BJT` y huella `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` de KiCad 10 (instalación local, 23-nov-2026).

## 9. Hoja de energía (`1_power`) contra la netlist del archivo del usuario (28 y 29-nov-2026, guía v4.6)

La hoja ya estaba completa (R4/J7, divisor de batería, NTC de placa, C5 y C19 como `C_Polarized`). Se exportó la netlist con `kicad-cli` (archivo guardado el 29-nov a las 09:00) y se comparó, red por red, contra la sección 4 de la guía. También se compararon los símbolos y las huellas importados contra su hoja de datos.

| Bloque | Qué se comprobó | Resultado |
|---|---|---|
| J1, Q1, F1, D1 | J1.1 `VBAT`, J1.2 `BAT-`; Q1 D a `VBAT`, S a F1, G a `BAT-` por R1; F1 a `BATP`; D1 pin 1 (cátodo; el símbolo hereda de SM6T6V8A) a `BATP` | Bien |
| U1 DW01A, Q2 FS8205A | VCC por R2 a `BATP` y C1 a `BAT-`; GND a `BAT-`; OD → G1, OC → G2; CS → R3 → GND; TD al aire. S1 a `BAT-`, S2 a GND, drenajes (2 y 5) solo entre sí. Símbolo `dash:FS8205A` y huella SOT-23-6 de EasyEDA con la numeración estándar (1 frente a 6, 3 frente a 4) | Bien |
| Q7, D6, R28 | Q7 D a `BATP`, S a `VPATH`, G a `VBUS`; D6 ánodo a `VBUS`, cátodo a `VPATH`; R28 de `VBUS` a GND | Bien (el diodo interno de Q7 no pasa el USB a la celda) |
| J2, R4, J7 | J2 de `VPATH` a `VSYS`; R4 (DNP) y J7 en paralelo de `VSYS` a `VBB` | Bien |
| U2 TPS63021, L1 | Pines del símbolo y de la huella `VSON-14…TI_DSJ` (pad 15 = almohadilla) contra SLVS916I rev. I, p. 4; VIN, EN y PS/SYNC a `VBB`; VINA solo a C4; FB y VOUT a `+3V3`; PG al aire | Bien |
| C2, C3, C19, C20–C22, C5 | Entrada y salida del TPS63021; C19 con el + en `VBB`; C5 con el + en `3V3_MOD` | **Corregido por el usuario:** el − de C5 estaba en una etiqueta `VDD` (al aire); ahora va a GND |
| R5, R6, C6; R29, TH1, C18 | Divisor de `VSYS` a `VBAT_ADC`; NTC de placa con R29 desde `+3V3` en `TEMP_ADC` | Bien |
| L1 (huella) | `dash:IND-SMD_L5.0-W5.0_1` contra el patrón recomendado de CENKER (p. 2, CKCS5040: G 1.8, H 4.2, F 1.4 mm) | Aceptable: pads de 1.8 × 4.2 mm con separación de 1.6 mm (la hoja recomienda 1.4) |

Cambios hechos por el usuario durante la revisión: `VBUS` y `+3V3` pasaron de etiqueta global a símbolo de energía (sección 2 de la guía); la hoja se renombró de `1_energy` a `1_power`; `PWR_FLAG` en `VBUS`, `VPATH`, `VSYS`, `VBB`, `3V3_MOD` y en el VCC del DW01A; cables sueltos y extremos fuera de la rejilla de 1.27 mm corregidos. Se probó papel A5 y se regresó a A4 (quedaba amontonado).

**ERC final:** 1 error y 19 advertencias. El error es "Input Power pin not driven" en `+3V3`: esperado, se va cuando el CH340C (pin `V3`, `power_out`) entre en la hoja 2. Las 19 advertencias son `pin_to_pin` de los pines `unspecified` que trae easyeda2kicad (U2 y Q2); son inofensivas.

**Hueco de la guía (corregido en la v4.6):** la lista de `PWR_FLAG` de A11 no incluía el VCC del DW01A, que llega por R2 y daba el único error de ERC de la hoja.

### Lo que la netlist no resuelve
- La polaridad del cable real de la celda contra J1 (pin 1 = +): se revisa con multímetro en el portapilas.
- Que la serigrafía de C19, C5, D1 y D6 marque el pad 1 (+ o cátodo): se revisa en el editor de PCB.
- Los campos `LCSC` de todas las piezas siguen vacíos (H2).

## 10. Hoja 2 (`2_usb_charging`) contra la netlist del archivo del usuario (1-dic-2026, guía v4.7)

El usuario dibujó la hoja con las dos PROPUESTAS de la v4.5 (C23 en el pin 5 del USBLC6 a `+3V3`; R30 en serie con C7). Se exportó la netlist con `kicad-cli` (archivo guardado el 1-dic a las 23:05) y se comparó red por red contra la sección 5 de la guía. Las huellas se compararon contra la hoja de cada pieza.

| Bloque | Qué se encontró | Resultado |
|---|---|---|
| J3 USB-C | Solo CC1/CC2 (R7, R8 a GND) y SHIELD estaban conectados. `VBUS` (A4/A9/B4/B9), `GND` (A1/A12/B1/B12), el par D+ y el par D- quedaban en redes propias del conector, sin salir a ningún lado. El ERC lo reportaba solo como "Hidden pin B1/B9 not connected" | **Corregido:** `VBUS` al símbolo de energía, `GND` al símbolo, D+ a `USB_DP` y D- a `USB_DN`. Sin esto la placa no carga ni enumera |
| D2, D3 (LED de carga) | Los dos con el ánodo en el pin del TP4056 y el cátodo hacia `VBUS`: en inversa, nunca encienden. Además, el rojo estaba en `~STDBY` y el verde en `~CHRG` | **Corregido:** cada LED girado 180° (ánodo hacia `VBUS`); rojo D2 con R10 en `~CHRG` (pin 7), verde D3 con R11 en `~STDBY` (pin 6), como la aplicación típica de Top Power |
| R27, UART | R27 unía el `TXD` (pin 2) del CH340C con su propio `RXD` (pin 3); no había etiquetas `TXD0`/`RXD0` | **Corregido:** `TXD` → R27 → `RXD0`; `RXD` ← `TXD0` |
| J4 | Un `Conn_01x02` suelto, sin huella ni conexiones (J4 es el conector del sensor de la hoja 4) | **Borrado** |
| U3 USBLC6 | 1 y 6 en `USB_DP`, 3 y 4 en `USB_DN`, 2 a GND, 5 a `+3V3` con C23 | Bien |
| U4 TP4056 | `V_CC` y `CE` a `VBUS`; `BAT` a `BATP`; `GND` y EPAD a GND; R9 de 3 kΩ en PROG; C8 en `BATP`; R30 + C7 de `VBUS` a GND; TEMP con R23 desde `VBUS`, J5 y R24 (DNP) a GND | Bien |
| U5 CH340C | `VCC` y `V3` a `+3V3` con C9 y C10; UD+/UD- a `USB_DP`/`USB_DN`; pines 7, 8, 9–12 y 15 con "no connect" | Bien |
| Q3, Q4 auto-reset | Q3: base por R12 a `DTR`, emisor a `RTS`, colector a `EN`. Q4: base por R13 a `RTS`, emisor a `DTR`, colector a `IO0` | Bien (circuito de la DevKitC) |
| Huellas | J3 `USB_C_Receptacle_HRO_TYPE-C-31-M-12` (diferencia de ranuras ya anotada en la sección 8); U4 `SOIC-8-1EP…EP2.41x3.3mm` contra el dibujo ESOP8 de Top Power (p. 14: cuerpo 4.8–5.0 × 3.8–4.0 mm, paso 1.27, almohadilla ~3.3 × 2.41 mm; la cota larga de la almohadilla se lee mal en el escaneo, el tamaño a escala coincide); U5 `SOIC-16_3.9x9.9mm` contra WCH (SOP-16 de 150 mil, paso 1.27); U3 y Q3/Q4 SOT-23(-6); J5 igual que J1 (`JST_PH_S2B-PH-SM4-TB`); C7/C8 0805, resto 0603 | Bien |

Cambios de estética hechos en la misma pasada: textos de R7, R8, R30, C8, R27 y D3 fuera de los cables; la etiqueta `DTR` colgaba de un cable diagonal y ahora va en vertical sobre la rejilla. `USB_DP`/`USB_DN` pasan a forma `bidirectional` en las dos puntas.

Cómo se corrigió: el usuario cerró KiCad y se editó `usb_charging.kicad_sch` como texto (respaldo en `hardware/dash_nodo/usb_charging-antes-revision-2026-12-01.kicad_sch.bak`). La netlist del archivo corregido se volvió a exportar y se comparó: solo cambiaron las redes de arriba.

**ERC después de corregir:** 1 error y 23 advertencias. El error es "Input pin not driven" en el `RXD` del CH340C: lo maneja `TXD0` del ESP32, que llega con la hoja 3. Las advertencias: las mismas 19 `pin_to_pin` de la hoja 1 y 4 "Label connected to only one pin" (`EN`, `IO0`, `TXD0`, `RXD0`), también hasta la hoja 3.

**Hueco de la guía (corregido en la v4.7):** la sección 5 no decía a qué red va cada pin del USB-C ni la polaridad y el pin de cada LED. Ahora lo dice, y "Cómo lo revisamos" lo comprueba.

### Lo que la netlist no resuelve
- Las dos PROPUESTAS (C23, R30) siguen como PROPUESTA en la guía: están dibujadas, pero el usuario no las ha decidido.
- Que la serigrafía de D2 y D3 marque el cátodo, y la orientación de los LED en la huella: se revisa en el editor de PCB.
- Los campos `LCSC` siguen vacíos (H2).

## 11. Hoja 3 (`3_esp32`) dibujada por Claude y revisada contra las hojas de datos (1-dic-2026, guía v4.8)

A pedido del usuario, la hoja la dibujó Claude: se generó `esp32.kicad_sch` como texto, se agregó su rectángulo a la raíz (página 4) y se comprobó con `kicad-cli` (netlist, ERC y PDF) antes de copiarla al proyecto con KiCad cerrado (respaldo de la raíz: `hardware/dash_nodo/dash_nodo-antes-hoja3-2026-12-01.kicad_sch.bak`).

| Pieza | Hoja consultada | Qué se comprobó | Resultado |
|---|---|---|---|
| U6 ESP32-WROOM-32UE (C701344) | Espressif v2.1, tabla 3 y figuras 3 y 9 | Los 39 pines del símbolo `RF_Module:ESP32-WROOM-32UE` (hereda de `-32E`) contra la tabla 3; huella con pads 1–38 y 22 pads "39" de la almohadilla; circuito de referencia | Pines bien (GND apilados en 1, 15, 38, 39). **Cambio:** C11 de 10 a 22 µF, como la figura 9. RC de EN 10 kΩ / 1 µF, como recomienda la sección 9 |
| SW1, SW2 TS-1187A (C318884) | XKB, dibujo TS-1187A | Esquema interno: A–B unidos, C–D unidos, el botón conecta los dos pares; patrón de pads 7.0/5.0 × 4.5/3.0 mm contra la huella importada (pads ±3.0, ±1.85; 1.0 × 0.75 mm) | Huella bien. **Hallazgo: con `Switch:SW_Push` (pines 1 y 2) los pads 1 y 2 son A y B, ya unidos por dentro: EN quedaba a GND para siempre y el ESP32 nunca arrancaba; el ERC no lo ve.** Se usa `Switch:SW_MEC_5G` (1 y 2 de un lado, 3 y 4 del otro). Vale igual para SW4/SW5 de la hoja 5 |
| SW3 DIP (C6331180) | SHOU HAN, DSIC 2.54-2P | Patrón de pads (paso 2.54; 1.1 × 2.2 mm a 6.6/11 mm) y esquema (cada interruptor une su columna) contra la huella y contra `SW_DIP_x02` (1–4 y 2–3) | Bien |
| R15, R16 | — | Pull-ups de EN e IO0 | **Cambio (PROPUESTA):** a `3V3_MOD` en lugar de `+3V3`. Con R14 sin soldar, desde `+3V3` alimentarían el módulo apagado por sus diodos (~0.3 mA cada uno, estimado). Sigue un camino igual por R27 desde el TXD del CH340C (~2.8 mA, estimado) mientras R14 no esté soldada |

Netlist: `EN` une C14, R15, SW1 y el colector de Q3; `IO0` une R16, SW2 y el colector de Q4; `TXD0` (pin 35) llega al `RXD` del CH340C y `RXD0` (pin 34) a R27; `3V3_MOD` une R14 (DNP), C11–C13, R15, R16, C5 y el pin 2; los GPIO de la sección 3 llevan su etiqueta y el resto "no connect".

**ERC con las hojas 1–3:** 0 errores y 28 advertencias. Las 19 `pin_to_pin` de la hoja 1 y 9 "Label connected to only one pin" de las señales que llegan con las hojas 4 y 5. El error de la hoja 2 (RXD del CH340C sin quién lo maneje) y las etiquetas solas `EN`, `IO0`, `TXD0` y `RXD0` desaparecieron.

### Lo que esto no resuelve
- El camino de ~2.8 mA del CH340C al módulo con R14 abierta (estimado): se mide en la primera prueba por bloques, o se decide un ADR si importa.
- Código LCSC del 22 µF 0805 (H2), y si el módulo es N4 o N8 (pendiente del firmware).
- Que el editor de PCB deje libre el espacio del conector U.FL y la orilla de la antena.

## 12. Hojas 4 (`4_sensor`) y 5 (`5_ui_test`) dibujadas por Claude (1-dic-2026, guía v4.9)

Igual que la hoja 3: se generaron `sensor.kicad_sch` y `ui_test.kicad_sch`, se agregaron a la raíz (páginas 5 y 6) y se comprobaron con `kicad-cli` antes de copiarlas con KiCad cerrado (respaldo de la raíz: `dash_nodo-antes-hojas4y5-2026-12-01.kicad_sch.bak`).

| Bloque | Netlist | Contra la hoja de datos |
|---|---|---|
| Load switch Q5 | S (pin 2) en `+3V3`, D (pin 3) en `SENS_VIN` con C15 de 1 µF, G (pin 1) en `SENS_EN` con R19 de 10 kΩ a `+3V3` | AO3401A (AOS rev 3.1, ya verificada): 1 G, 2 S, 3 D. El diodo interno va de `SENS_VIN` a `+3V3`, así que el sensor apagado no alimenta nada |
| I2C | `SDA`/`SCL` → R17/R18 de 33 Ω → `SDA_J`/`SCL_J` → J4.3/J4.4 | — |
| J4 | 1 `SENS_VIN`, 2 GND, 3 `SDA_J`, 4 `SCL_J`, 5 `SENS_INT`, 6 `SENS_XSHUT` (Maestro) | Huella de KiCad: paso 2.0 mm, 6 pads + 2 de anclaje. El catálogo de JST no trae el patrón de pads legible: no se comparó a detalle |
| Pull-ups R20–R22 (DNP) | De `SENS_VIN` a `SDA_J`, `SCL_J` y `SENS_INT` | — |
| LED D4 | `LED` → R25 de 100 Ω → ánodo; cátodo a GND | KT-0603R (ya verificada): ≤ ~15 mA con 3.3 V |
| Buzzer | `+3V3` → BZ1 → colector de Q6; D5 con el cátodo en `+3V3`; `BUZZ` → R26 de 1 kΩ → base; emisor a GND | 1N4148W (Semtech rev 05): SOD-123, pin 1 = cátodo. MMBT3904 (ya verificada). BZ1 **sin huella**: la pieza sigue PENDIENTE (≥ 12 mm) |
| Botones SW4/SW5 + C16/C17 (DNP) | `BTN_A`/`BTN_B` a GND por pines 3–4 / 1–2 de `SW_MEC_5G`, con 100 nF en paralelo | Como SW1 (sección 11) |
| J6 (DNP) | 1 `+3V3`, 2 GND, 3 `TXD0`, 4 `RXD0`, 5 `EN`, 6 `IO0` | — |
| TP1–TP15, H1–H4 | 15 test points (energía, señales y 3 GND), fuera de la BOM; 4 agujeros M3 fuera de la BOM | — |

**Hallazgo en la hoja 1:** J7 (pads I_MEAS, `PinHeader_1x02`) no estaba marcado DNP, aunque A8 lo pide; JLC habría soldado el header. **Corregido** (respaldo `energy-antes-J7-dnp-2026-12-01.kicad_sch.bak`).

**ERC del esquemático completo:** 0 errores y 19 advertencias, todas `pin_to_pin` de los pines `unspecified` que trae easyeda2kicad en U2 y Q2 (hoja 1, sección 9). Todas las etiquetas globales tienen pareja. La BOM exportada lleva DNP en C16, C17, J6, J7, R4, R14, R20–R22, R24, SW4 y SW5, y no incluye TP ni H.

### Lo que falta para cerrar H1
- Excluir las 19 advertencias en el ERC con una nota (A10), o aceptarlas como están.
- Las PROPUESTAS sin decidir: C23 y R30 (hoja 2) y los pull-ups de EN e IO0 a `3V3_MOD` (hoja 3).
- Elegir el buzzer e importar su huella (BZ1).
- Los códigos LCSC de todas las piezas (H2).
- Revisión del usuario en KiCad de las hojas 3–5.

## 13. Huellas contra las hojas de datos (2-dic-2026, guía v4.10; P1 pasos 1–2)

Lo hizo Claude con KiCad cerrado. Para revisar y guardar las huellas se usó el Python que trae KiCad 10 (`pcbnew` 10.0.3; `FootprintSave` falla en los bindings, se guardó con `PCB_IO_KICAD_SEXPR`). Respaldos: `lib/dash.pretty-antes-P1-2026-12-02.bak/`, `lib/dash-antes-P1-2026-12-02.kicad_sym.bak`, `energy-antes-P1-huellas-2026-12-02.kicad_sch.bak` y `usb_charging-antes-P1-huellas-2026-12-02.kicad_sch.bak`. ERC después del cambio: 0 errores, las mismas 19 advertencias. Exportación (netlist, BOM, ERC) regenerada.

### Huellas que cambiaron

| Ref | Hoja de datos (cota) | Huella antes | Ahora |
|---|---|---|---|
| J3 | HRO 2020-12-08, patrón recomendado. Postes Ø 0.60 a ±2.89. Ranuras traseras de 0.6 × 1.7 a 0.50 mm de los postes; delanteras de 0.6 × 1.4, 4.18 mm más adelante. **Pads de señal de 1.64 − 0.50 = 1.14 mm**, de −4.24 a −3.10 mm (y = 0 en el centro de la huella). Orilla de la PCB a 5.79 mm de los postes (y = +3.19) | KiCad `USB_C_Receptacle_HRO_TYPE-C-31-M-12`. Ranuras delanteras de 1.2, postes de 0.65, ranuras 0.03 mm corridas. **Pads de 1.45 mm de −4.77 a −3.32**: salen 0.53 mm más hacia atrás y se quedan cortos 0.22 mm por delante | Copia `dash:USB_C_Receptacle_HRO_TYPE-C-31-M-12_C165948` con las cotas de la hoja. El cobre de las ranuras deja 0.2 mm de anillo, como KiCad (la hoja dibuja 0.15). Se agregó una línea `PCB EDGE` en Cmts.User y la serigrafía se recortó a la orilla |
| Q2 | TECH PUBLIC p. 3: SOT-23-6, E de 2.65 a 2.95, L de 0.3 a 0.6. El talón puede quedar a 0.725 mm del centro | `dash:SOT-23-6_L2.9…` (easyeda2kicad): pads de 0.8 a 1.9 mm del centro. Cubre el pie nominal, no el talón en el peor caso | `Package_TO_SOT_SMD:SOT-23-6` (IPC, de 0.475 a 1.8), la misma de U1 y U3. Misma numeración 1–6 en sentido antihorario: no cambia ninguna conexión. También se cambió en `dash.kicad_sym`, para que no salga `lib_symbol_mismatch` |
| C5 | Panasonic TPB: 470 µF a 6.3 V es el código **D4**, de 7.3 × 4.3 × **3.8 mm** | `CP_EIA-7343-31_Kemet-D` (3.1 mm de alto) | `CP_EIA-7343-40_Kemet-Y`: pads idénticos (2.07 × 2.59 a ±3.12), altura y modelo 3D correctos para el gabinete |
| L1 | CENKER p. 2, CKCS5040: F = 1.4 (separación), G = 1.8, H = 4.2 | Pads de 1.8 × 4.2 con 1.6 de separación (centros a ±1.7); sin courtyard | Centros a ±1.6 (separación de 1.4); courtyard y contorno en Fab de 5 × 5 |
| U2 | TI SLVS916I, land pattern 4210895-2/E. Pines de 0.24 × 0.6 en filas a ±1.40. Almohadilla de 2.85 × 1.58 con dedos hasta 4.4 mm. Stencil: 4 ventanas de 1.25 × 0.66 y 8 dedos de 0.85 × 0.2 (81 %). 15 vías de Ø 0.2 | Pines de 0.25 × 0.7 a ±1.45 (cubre el patrón: mismo borde interior, 0.1 mm más afuera). Almohadilla igual. **Pasta al 100 %, sin vías y courtyard más chico que los pads** | Pasta de la almohadilla según el stencil de TI. **8 vías de 0.3/0.5** a GND en tresbolillo (TI dibuja 15 de 0.2, que en JLCPCB ya no es proceso estándar; la nota C de TI dice que la cantidad depende de las restricciones). Courtyard rehecho |

### Huellas que se comprobaron y no cambian

| Ref | Contra qué | Resultado |
|---|---|---|
| U6 | Espressif v2.1, figura 14 | Pads de 1.5 × 0.9, columnas a 17.5 mm, 16.51 del pin 1 al 14, fila inferior a ±5.715 (3.285 desde la orilla), almohadilla de 3.7 con 9 subpads de 0.9 a 7.5 / 10.67 mm de las orillas: todo coincide con `RF_Module:ESP32-WROOM-32UE` (trae vías en la almohadilla) |
| U4 | Top Power REV 2.4, p. 14 | Almohadilla de 2.413 × 3.302 mm (la cota está rasterizada y se lee "3.302" o "5.502"; 5.5 no cabe en un cuerpo de 4.8–5.0) = `SOIC-8-1EP…EP2.41x3.3mm`. B1 de 5.8 a 6.2 mm, como un SOIC-8 |
| C19 | Panasonic 10TPE47MAZB: 3.5 × 2.8 × 1.9 | `CP_EIA-3528-21_Kemet-B` |
| SW1–SW5, SW3 | Patrón de pads verificado el 1-dic (sección 11) | Solo se rehízo el courtyard (abajo) |
| Pasivos, SOT-23, SOIC-16, SOD-123, SMA, 1206, 0603 | Encapsulados estándar | Huellas IPC de KiCad 10; courtyard correcto en todas |
| J1, J2, J4, J5 | JST (generadas por KiCad del catálogo de JST) | Sin cambio; el patrón no se comparó a detalle (sección 12). J1, J2 y J5 siguen sin código LCSC |

### Hallazgo general: courtyards de easyeda2kicad

Las 7 huellas importadas traían como courtyard el contorno del cuerpo, más chico que los pads (y el inductor no traía ninguno). Con eso el DRC no avisa si dos piezas quedan encimadas. **Corregido:** courtyard = rectángulo que envuelve pads, cuerpo y courtyard viejo, más 0.25 mm (0.5 mm en el USB-C, como hace KiCad con los conectores), redondeado a 0.05 mm. La ruta de su modelo 3D apuntaba a `${KIPRJMOD}/hardware/dash_nodo/lib/…` y no cargaba; ahora apunta a `${KIPRJMOD}/lib/…`. Comprobado: las 8 huellas de `dash.pretty` (7 importadas y la USB-C) cargan en `pcbnew` y su courtyard envuelve todos los pads.

### Lo que esto no resuelve
- Las patas del USB-C son de inserción: confirmar con JLCPCB que las suelda en el ensamblado (H2).
- BZ1 sigue sin huella hasta que se elija la pieza.
- Las vías térmicas en la almohadilla del TPS63021 van sin tapar: JLCPCB puede ofrecer vías rellenas (via-in-pad); se decide al cotizar (H2). Con 0.3 mm la pérdida de soldadura es menor, y TI dibuja las suyas igual, dentro del stencil.

## 14. PCB creada desde el esquemático: 4 capas, contorno y reglas (2-dic-2026, guía v4.11; P1 sección B)

**Decidido por el usuario (2-dic-2026):** 4 capas y un contorno inicial de ~50 × 70 mm, ajustable después de colocar. Razón de las 4 capas: TI pide un plano de tierra sólido bajo el lazo del TPS63021, y con un plano completo el ruteo es más directo. La fabricación tarda algo más, pero la placa no se manda antes de E1 y del Exp. 2.

Lo hizo Claude con KiCad cerrado. `hardware/scripts_kicad/crear_pcb.py` (Python de KiCad 10.0.3) lee `export/dash_nodo_netlist.xml` y hace lo mismo que "Update PCB from Schematic": carga cada huella; le pone referencia, valor, enlace al símbolo (`/hoja/símbolo`), hoja, DNP, exclusión de la BOM y campos; y asigna los nets a los pads. Respaldos: `dash_nodo-antes-P1B-2026-12-02.kicad_pcb.bak` (la PCB vacía) y `….kicad_pro.bak`. Los scripts de la sección 13 están en la misma carpeta.

| Qué | Valor | Razón |
|---|---|---|
| Capas | F.Cu señales · In1.Cu `GND` (plano) · In2.Cu `PWR` (mixta) · B.Cu señales; 1.6 mm | Plano de GND pegado a la capa de arriba. El stackup exacto de JLCPCB (JLC04161H-7628) solo importa con impedancia controlada, y aquí no hay: el U.FL viene en el módulo y el USB es full-speed |
| Contorno | 50 × 70 mm, esquinas de R 2 mm, en (100, 50)–(150, 120); origen de fabricación en la esquina inferior izquierda | Decisión del usuario |
| H1–H4 | M3 a 4 mm de cada orilla, fijos; referencia oculta (chocaba con la orilla) | Guía, sección 5 |
| Plano GND | Zona en In1.Cu sobre toda la placa, separación 0.3 mm, conexión sólida | El de In2.Cu se decide al rutear |
| Reglas mínimas | Pista y separación ≥ 0.127 mm; vía ≥ 0.5 mm con taladro ≥ 0.3 y anillo ≥ 0.1; agujero a agujero ≥ 0.25; cobre a la orilla ≥ 0.3; texto ≥ 1.0 × 0.15 mm | Proceso estándar de JLCPCB para 4 capas, con margen. **Reconfirmar en su página de capacidades al cotizar (H2)** |
| Clase Default | Pista 0.2, separación 0.15, vía 0.6/0.3 | — |
| Clase Power | Pista 0.5, separación 0.2, vía 0.6/0.3. Redes: `+3V3`, `3V3_MOD`, `GND`, `VBAT`, `BAT-`, `BATP`, `VBUS`, `VPATH`, `VSYS`, `VBB`, los dos nodos de L1, `Net-(Q1-S)` y el drenaje común de Q2 | Corriente pico del buck-boost (~1–2 A en L1); 0.5 mm en cobre exterior de 1 oz la lleva con poco calentamiento. **Estimado:** se revisa con la calculadora de KiCad al rutear |

**Hallazgo al correr el DRC:** U6 (`RF_Module:ESP32-WROOM-32UE`, 12 vías) y U4 (`SOIC-8-1EP…ThermalVias`, 6 vías) traen vías térmicas de **0.2 mm**, abajo del taladro estándar. **Corregido:** copias en `dash.pretty` (`ESP32-WROOM-32UE_Via0.3` y `…ThermalVias0.3`) con taladro de 0.3. Anillo de 0.15 y 0.1 mm; pared entre agujeros de 0.69 y 0.9 mm (`scripts_kicad/vias03.py`). Cambiado en el esquemático (respaldos `esp32-antes-P1B-…` y `usb_charging-antes-P1B-…`); ERC sin cambios (0 errores, 19 advertencias).

**Otros dos detalles del script, corregidos antes de guardar:**
- KiCad guarda la `/` de `Net-(Q2-D1/D2-Pad2)` como `{slash}`, y sin escaparla salía un `net_conflict`.
- Los campos Datasheet, Description, Manufacturer y Sim.* se copian a las huellas, como hace KiCad.

**DRC final** (`kicad-cli pcb drc --schematic-parity --refill-zones`):

| Resultado | Cantidad | Esperado |
|---|---|---|
| Errores de reglas | 0 | Sí |
| Advertencia: cobre aislado en el plano GND | 1 | Sí: todavía no hay pads de GND dentro de la placa |
| Conexiones sin rutear | 223 | Sí |
| Paridad con el esquemático | 1 (BZ1 sin huella) | Sí |

Las 106 huellas están fuera de la placa, a la derecha, agrupadas por hoja. La colocación es la sección C.

### Lo que esto no resuelve
- El stackup no quedó guardado en el archivo: KiCad crea el de 1.6 mm por defecto al abrir Board Setup → Physical Stackup. Si JLCPCB lo pide, se pone el JLC04161H-7628 ahí.
- **Comprobado por el usuario (2-dic-2026):** "Update PCB from Schematic" (F8) no trae cambios. Solo da 1 error, BZ1 sin huella (esperado), y 8 advertencias "No net found for … pad MP" en J1, J2, J4 y J5. Los MP son las 2 pestañas de anclaje de cada JST SMD; el símbolo `Conn_01x0N` no tiene ese pin y quedan sin red, que es lo correcto (solo sujetan el conector). Se dejan así: cambiar a `Conn_01x0N_MountingPin` solo quitaría la advertencia.

## 15. Colocación (2-dic-2026; P1 sección C, paso 5)

Lo hizo Claude con KiCad cerrado. El método:
1. `scripts_kicad/planificador.py` calcula el courtyard de cada pieza con su rotación, detecta choques y piezas fuera de la orilla, y dibuja la placa con el ratsnest (árbol mínimo por red, sin GND).
2. Se iteró la colocación hasta 0 choques (`scripts_kicad/colocacion_v3.py`).
3. `scripts_kicad/aplicar_colocacion.py` la escribe en la PCB. Respaldo: `dash_nodo-antes-P1C-2026-12-02.kicad_pcb.bak`.
4. Comprobación: el pad 1 de J1, J4, U3 y L1 quedó en KiCad exactamente donde lo calcula el planificador, así que la convención de rotación coincide.

**El contorno pasa de 50 × 70 a 50 × 80 mm.** En 50 × 70 la primera colocación dio más de 50 choques. Lo que más ocupa: 4 JST con pestañas (~96 mm² cada uno; J4, 178), 4 botones de 7.6 × 5.8, el DIP, el buzzer de ≥ 12 mm, 15 test points, J6 y los 4 M3 (~48 mm² cada uno). En 50 × 80 la v2 dio 9 choques y la v3, 0. 80 mm se parece al largo de un portapilas de 18650 (~77 mm), así que placa y celda pueden ir lado a lado en el gabinete (**preferencia**, el gabinete todavía no existe). El usuario había elegido "~50 × 70, ajustable". **Confirmado por el usuario el 2-dic-2026: 50 × 80 mm.** Criterio: la PCB manda y el gabinete se diseña alrededor de ella.

| Zona | Qué va | Por qué |
|---|---|---|
| Arriba, centro | U6 (ESP32), con el U.FL hacia la orilla de arriba | Solo los M3 de las esquinas cerca del extremo del U.FL, para que el cable salga libre |
| Franja izquierda junto a U6 | R14 (puente a mano), C11, C12, C13 en el pin 2; R15/C14 (EN); divisores de VBAT y TEMP; TH1; R26; TP14; C5 (470 µF) a ~9 mm del pin 2 | Los pines 2–12 del módulo están de ese lado. R14 queda en una zona despejada para el cautín |
| Orilla izquierda | D4 (LED de estado); J1 (BAT), J2 (SW_ON), J5 (NTC) con la entrada del cable hacia afuera; reserva de 13 × 13 mm para BZ1 | LED visible por una ventanita; los cables salen por un solo lado; el orificio acústico va en la pared izquierda |
| Centro | Protección (Q1, F1, Q2, U1, D1) junto a J1; R4 y J7 (puente a mano y amperímetro); TPS63021 con C19/C2/C3 arriba (VBB), L1 a la derecha y C20–C22 abajo (+3V3); fila de energía TP1–TP9 | Orden del camino de energía de la guía: celda → protección → VPATH → interruptor → R4 → buck-boost |
| Abajo a la izquierda | Carga (U4, Q7, D6, R9, R23, R24, R28, C7, R30, C8), driver del buzzer (Q6, D5); D2/D3 (carga) en la orilla de abajo | Junto a J5 (TEMP) y J2 (VPATH); los LED de carga se ven junto al USB |
| Abajo, centro | J3 (USB-C; la línea `PCB EDGE` de la huella cae en la orilla), U3 (ESD) pegado a sus pads de datos, R7/R8 (CC), C23 | Guía: USB-C en una orilla (DECIDIDO) |
| Derecha | J4 (sensor) con la entrada hacia la orilla derecha; R17/R18 (33 Ω), R20–R22; TP10–TP13 y TP15; Q5/C15/R19 junto al pin 1 de J4 | Pines de I2C, INT y XSHUT del lado derecho del módulo |
| Derecha, abajo | U5 (CH340C), Q3/Q4/R12/R13 (auto-reset), R27, C9, C10; J6 en la orilla; SW1, SW2, SW3 y SW4/SW5 (DNP) juntos | TXD0/RXD0 del lado derecho del módulo; los controles agrupados en una sola zona |

**Desviación de la lista de P1:** el CH340C no quedó "junto al USB-C", sino a ~25 mm, junto al módulo. Así el UART queda corto y el USB full-speed (12 Mb/s) no lo resiente con ese largo de pista. El USBLC6 sí quedó pegado al conector, que es lo que importa para el ESD.

**DRC** (`--schematic-parity --refill-zones`): 0 errores de reglas; 216 conexiones sin rutear; paridad, solo BZ1. Quedan 135 advertencias de serigrafía: 70 textos encimados, 62 sobre cobre y 3 en la orilla (U6, D4, C5). Son textos de referencia y se arreglan en la pasada de serigrafía.

Para revisar sin KiCad: `export/dash_nodo_pcb_colocacion_plano.png` (cajas de courtyard y ratsnest) y `export/dash_nodo_pcb_colocacion_3d.png` (render; faltan los modelos 3D del módulo, los JST y el USB-C porque no están instalados).

### Lo que falta para cerrar P1
- **Revisión del usuario:** contorno de 50 × 80 confirmado (2-dic). Falta: qué orilla da hacia afuera (LED D4, J4 hacia la cuña, controles); si los LED de carga se quieren junto al USB.
- **Pasada de serigrafía:** referencias legibles y sin encimarse (o solo en F.Fab las de pasivos chicos, **decisión del usuario**), y los textos de la guía (sección 5): versión, "DO NOT CHARGE IN THE FIELD", tabla de roles, nombre de cada conector y su pin 1.
- BZ1: elegir la pieza, importar su huella y colocarla en la reserva. **La R1 (`revision_codex_resultados.md` §4, terminada mientras se colocaba) propone un piezo Murata PKM22 de Ø 22 mm, de pines pasantes y 12.5 mm de alto, que no cabe en la reserva de 13 × 13. La alternativa que cita, magnética de 12 mm (C409843, 50 mA a 3 V), sí cabe.** Si se elige el de 22 mm, hay que reacomodar la zona de abajo a la izquierda, o crecer la placa. Decisión del usuario, junto con el resto de la R1. **Decidido por el usuario (2-dic-2026): buzzer magnético de 12 mm (C409843, el que cabe en la reserva).** Funciona con el circuito actual (Q6 en colector abierto y D5 de rueda libre); el cambio de circuito que propone la R1 era solo para el piezo. Falta: bajar su hoja, hacer la huella y colocarla. PROPUESTA (Claude): revisar R26. Con 1 kΩ, IB ≈ 1.5 mA (estimado de la R1); para ~50 mA de bobina, la beta forzada queda en ~33, y JSCJ especifica la saturación a IC/IB = 10. Con 470 Ω, IB ≈ 3.3 mA y beta forzada ~15. Se decide con la hoja del buzzer. El SPL a 15 m no está garantizado con ninguna de las dos piezas (R1 §4): se mide con el gabinete cerrado. **Hecho el 2-dic (sección 16):** huella colocada y R26 = 330 Ω (no 470: con la hoja, 330 queda en la beta forzada de 10 que garantiza JSCJ).
- La R1 marca como **crítica** la protección de polaridad de Q1 con el cargador activo (§2). Si cambia el circuito de entrada, puede cambiar la zona de J1 y la protección.
  **Resuelto por decisión mecánica (usuario, 2-dic-2026): opción A, la celda no se puede invertir.** El riesgo de la R1 solo existe si la celda entra al revés mientras el USB está conectado; la R1 misma lo acota a "una 18650 extraíble". Con la opción A no hay portapilas: la celda lleva **lengüetas soldadas de fábrica** (se compra así, no se suelda directo a la celda) y llega a J1 por un cable con **JST PH polarizado**. Consecuencias:
  - El circuito no cambia: Q1 se queda como protección de respaldo (cable mal armado en el banco sin USB) y la zona de J1 no se mueve.
  - Al armar cada cable: verificar la polaridad con multímetro en el conector, antes de enchufarlo a la placa (rojo = J1.1 `VBAT`). Es el único punto donde se puede invertir.
  - Para cambiar la celda se cambia el pack completo con su cable; no se abre el gabinete en campo.
  - Va a la lista del Maestro v2.4 (§4 de esta auditoría): la BOM 15.1 dice "Portapilas 18650".
  - ¿Necesita ADR? **Preferencia (Claude): no.** No cambia la arquitectura (sigue una 18650 por nodo, con el mismo circuito de entrada); es un cambio de BOM y de montaje, como el resto de la lista de la §4. Si el usuario prefiere dejarlo como ADR, sería el ADR-015.
- El ruteo espera a E1, H2 y el Exp. 2.

## 16. Buzzer BZ1: pieza, huella y R26 (2-dic-2026, guía v4.12; P1)

**Pieza (decisión del usuario, 2-dic):** Fengming **YS-MBZ12085C03R16**, LCSC C409843. Hoja: `datasheets/4_sensor_interfaz/YS-MBZ12085C03R16_Fengming_C409843.pdf` (Fengming, 2019-07-20, bajada de LCSC el 2-dic). Lo que dice la hoja:

| Dato | Valor | Para qué sirve |
|---|---|---|
| Cuerpo | Ø 12 ± 0.2 mm, alto 8.5 ± 0.2 | Courtyard circular de Ø 13.0 (6.2 máx. + 0.25 + redondeo) |
| Patas | 2 × Ø 0.6, a 6.5 ± 0.2 mm, largo 5.0 | Taladro de 1.0 (0.6 + 0.4 para la tolerancia del paso), pad de 1.8 |
| Tensión | 3 V nominal, 2.0–5.0 V | Va a `+3V3` como estaba |
| Corriente | 50 mA máx. | Dimensiona R26 |
| Bobina | 16 ± 4 Ω | Corriente en directa si el GPIO se queda en alto (ver abajo) |
| Sonido | ≥ 85 dB a 10 cm, 2048 Hz | Frecuencia del PWM en el firmware |
| Montaje | 备注：本产品只适用于手工焊接，不能过波峰焊 = "solo soldadura manual, no pasa por soldadura de ola" | Ver "Ensamblado" |

El dibujo no marca cuál pata es el +. Estas piezas suelen traer un "+" impreso en el cuerpo. **Se verifica con la primera pieza en mano**; la huella pone el + en el pad 1 (cuadrado) y un "+" en la serigrafía.

**Huella:** `dash:Buzzer_Magnetic_D12mm_P6.5mm_Fengming_YS-MBZ12085C03R16_C409843`, dibujada por Claude: ninguna de KiCad tiene paso de 6.5 (las de 12 mm traen 7.6). Origen al centro del cuerpo. Sin modelo 3D.

**Colocación:** en el centro de la antigua reserva (107, 112), con el pad 1 (`+3V3`) a la izquierda y el pad 2 hacia Q6 (116.5, 112). La reserva se quitó. DRC (`--schematic-parity --refill-zones`): 0 errores de reglas, **0 problemas de paridad** (antes quedaba BZ1), 218 sin rutear y los mismos 135 avisos de serigrafía de la sección 15 (ninguno es de BZ1). El planificador marca un choque BZ1–U4 que es falso: trata el courtyard circular como su caja cuadrada. Manda el DRC de KiCad, que usa el círculo.

**R26 pasa de 1 kΩ a 330 Ω (C23138, UNI-ROYAL 0603 ±1 %, verificado en LCSC el 2-dic).** Criterio: JSCJ garantiza VCE(sat) ≤ 0.3 V con IC/IB = 10 (C20526; R1 §4). En el peor caso (VOH = 0.8 × 3.1 = 2.48 V y VBE(sat) = 0.95 V, como en la R1; R + 1 %):

| R26 | IB mínima | Beta forzada a 50 mA | Corriente máx. del GPIO (3.6 V, VBE = 0) |
|---|---|---|---|
| 1 kΩ (antes) | 1.5 mA | 33 | 3.6 mA |
| 470 Ω (propuesta anterior) | 3.2 mA | 15.6 | 7.7 mA |
| **330 Ω** | **4.6 mA** | **10.9** | **11 mA** |

330 Ω queda prácticamente en la condición de la hoja; la corriente del GPIO está lejos de lo que entrega el ESP32 (IOH típico de 40 mA, R1 §4). El "conservar 1 kΩ" de la R1 era para el piezo (≤ 7.3 mA de colector), no para la bobina. D5 (1N4148W) se queda como rueda libre: la R1 solo pedía quitarlo si se usaba el piezo.

**Ensamblado:** como la hoja prohíbe la soldadura de ola, **lo más sencillo es soldar BZ1 a mano** (4 placas, 2 patas cada una) y no pedirlo ensamblado a JLCPCB. Es la misma idea que R4 y R14. Al cotizar se decide si se excluye de la BOM y el CPL de JLCPCB (decisión del usuario).

**Hallazgo: el buzzer en directa.** La bobina mide 12–20 Ω. Si GPIO26 se queda en alto (falla del firmware o un cuelgue a media nota), circulan 3.3 / 12–20 = **165–275 mA** en directa. El máximo absoluto de Q6 es de 200 mA (C20526) y la bobina disiparía hasta 0.9 W. Esto pasa con 330 Ω o con 1 kΩ (con 1 kΩ, Q6 limita la corriente pero se calienta más). En el arranque no pasa nada: GPIO26 queda en alta impedancia tras el reset y Q6 queda apagado. Propuestas, **decisión del usuario**:
1. **Firmware (PROPUESTA, sin costo):** el buzzer solo se maneja con LEDC (PWM de 2048 Hz, 50 %); en reposo el pin queda en BAJO, con un límite de duración por nota. Va a las reglas del firmware de producto.
2. **Hardware (opcional):** una resistencia de 100 kΩ de la base de Q6 a GND, para que no flote durante el reset ni mientras el pin está en alta impedancia. Cuesta una pieza 0603 y cabe junto a Q6. Una resistencia en serie con la bobina también limitaría la corriente en directa, pero baja el volumen; no se recomienda sin probar el sonido primero.

**Presupuesto del riel de 3.3 V:** la R1 sumó ≈ 7.3 mA para el driver del piezo. Con la bobina son hasta 50 mA, así que el peor caso pasa de ≈ 0.60 a **≈ 0.65 A** (estimado). El buzzer suena justo cuando hay cruce, y el radio transmite en ese mismo momento. En el prototipo, la medición del riel (TP7, TP6) se repite con el buzzer sonando (R1 §4 ya pide "TX, ToF, LED y tono coincidentes").

### Lo que esto no resuelve
- El volumen en campo: 85 dB a 10 cm no garantizan que se escuche a 15 m. Se mide con el gabinete cerrado y el orificio acústico (pared izquierda, junto a BZ1).
- La polaridad física de la pieza, que se verifica con la primera pieza en mano.

## 17. Buzzer: R31 en la base de Q6 y BZ1 soldado a mano (2-dic-2026, guía v4.13; P1)

Decisiones del usuario (2-dic-2026) sobre lo que la sección 16 dejó abierto:

| Punto de la sección 16 | Decisión | Qué cambió |
|---|---|---|
| 2. Resistencia de la base de Q6 a GND | **Sí** | R31 de 100 kΩ, 0603, C25803 (Basic; la misma pieza de R1, R5, R6 y R29) |
| Ensamblado de BZ1 | **A mano**; JLCPCB no lo monta | BZ1 con DNP en el esquemático y en la huella (`attr through_hole dnp`) |
| 1. Regla de firmware (LEDC, pin en BAJO en reposo, duración máxima por nota) | Sin decidir; queda como PROPUESTA para el firmware de producto | Solo la nota de la hoja 5 y la guía |

**R31, por qué 100 kΩ (estimado, con los números de la sección 16):** con el pin en alto, R31 se lleva VBE / 100 kΩ ≈ 0.95 V / 100 kΩ ≈ 10 µA de los ≥ 4.6 mA que da R26, un 0.2 %: la beta forzada sigue en ~11. Con el pin en alta impedancia, cualquier fuga hacia la base (del orden de µA o menos) deja menos de 0.1 V en la base, lejos de los ~0.6 V con los que el MMBT3904 empieza a conducir. Además, la pista de la base es larga: R26 está junto al módulo (114, 65.8) y Q6 junto al buzzer (116.5, 112), ~46 mm, y R31 la deja amarrada a GND en el extremo de Q6.

**Esquemático (hoja 5, `ui_test`):** R31 vertical desde la unión de R26 con la base (57.15, 96.52) a GND. Nota nueva en inglés: *"R31 = 100k: holds Q6 off while GPIO26 floats."*; la de BZ1 agrega *"DNP at JLCPCB"*. De paso se separaron la referencia y el valor de R26, que se encimaban ("R26330"). ERC: 0 errores y las mismas 19 advertencias (A10). Netlist: `Net-(Q6-B)` = Q6.1, R26.2, R31.1; R31.2 en GND. Respaldo: `ui_test-antes-R31-2026-12-02.kicad_sch.bak`.

**PCB:** `scripts_kicad/agregar_r31.py` (como `agregar_bz1.py`: toma la huella y las redes de la netlist). R31 en (120.0, 112.0) a 270°, en el hueco a la derecha de Q6 (libre hasta C23 en x 123.47 y U3 en y 114.7). La base de Q6 es su pad de arriba a la izquierda (115.56, 111.05), así que el pad 1 de R31 (base) queda arriba (120.0, 111.17) y la pista pasa por encima de Q6, entre su courtyard y el de C7; el pad 2 (GND) queda abajo, para una vía al plano In1. Referencia de serigrafía a la derecha del cuerpo (por defecto caía sobre el pad 3 de Q6 y sumaba un aviso). DRC (`--schematic-parity --refill-zones`): **0 errores de reglas, paridad 0**, 220 sin rutear (218 + los 2 de R31) y los mismos 135 avisos de serigrafía de la sección 15. Respaldo: `dash_nodo-antes-R31-2026-12-02.kicad_pcb.bak`. Plano regenerado (`export/dash_nodo_pcb_colocacion_plano.png`; R31 agregada a `colocacion_v3.py`); el render 3D no se regeneró (R31 es una 0603).

**BZ1 DNP:** sale en la BOM exportada con "DNP", como R4 y R14. Al preparar los archivos de JLCPCB (paso 8 del camino a la orden) hay que quitar los DNP de la BOM y del CPL (`kicad-cli pcb export pos` tiene `--exclude-dnp`). Los buzzers se compran aparte en LCSC (C409843) junto con la orden. Al soldarlo: el + de la pieza al pad cuadrado (pad 1, `+3V3`), donde está el "+" de la serigrafía (sección 16).

### Lo que esto no resuelve
- La regla de firmware sigue sin decidir: R31 cubre el pin flotando, no el pin pegado en alto.
- La polaridad física del buzzer y el volumen en campo (sección 16).

## 18. Bulk del riel de 3.3 V sin E1: investigación (2-dic-2026; sin cambios todavía)

El usuario necesita pedir la placa sin haber hecho E1. Aquí se junta lo que ya sabemos para fijar el bulk sin adivinar. **Todavía no cambia nada en el esquemático ni en la PCB**: la propuesta del final espera la decisión del usuario.

### Lo que dicen las hojas (verificado)
| Fuente | Dato |
|---|---|
| ESP32-WROOM-32E/UE v2.1, tabla 16 | TX 802.11b a 19.5 dBm: 239 mA promedio, **379 mA pico**; 802.11n MCS7: 258 mA pico. RX: 112 mA |
| Misma hoja, tabla 14 | VDD33 de **3.0 a 3.6 V**; la fuente debe entregar **≥ 0.5 A** |
| Misma hoja, figura 9 | En la aplicación típica, 22 µF + 0.1 µF en 3V3 y RC de 10 kΩ / 1 µF en EN (la placa ya los tiene: C11, C12, R15, C14) |
| Espressif, *Schematic Checklist* (ESP32) | ≥ 10 µF a la entrada de alimentación, 0.1 µF junto a los pines; fuente de ≥ 500 mA. No pide un bulk grande |
| TI SLVS916I, figura 22 | TPS63021 con la aplicación típica (3 × 22 µF, 1.5 µH, PWM forzado), VIN 4.2 V, escalón de **500 mA a 1.5 A**: la salida baja **~45 mV** (leído de la gráfica: 50 mV/div, 2 ms/div; la punta es angosta y podría ser algo más honda de lo que muestra la pantalla) |
| TI SLVS916I, 8.2.2.3 | *"no upper limit for the output capacitance"*; más capacidad, menos caída en los transitorios |
| TI SLVS916I, 7.4.1 y 7.3.2 | Arranque suave: el límite de corriente sube desde 400 mA mientras sube la salida. Con VIN < 2.3 V el límite de corriente baja; UVLO a 1.5 V |
| DW01A (PUOLOP) | Sobredescarga a 2.50 ± 0.1 V; sobrecorriente a 150 ± 20 mV sobre el FS8205A |
| SMD1206P150TF (RUILON) | Resistencia de 0.025 Ω mínima y 0.13 Ω máxima después de un disparo |
| AO3401A (AOS) | R<sub>DS(on)</sub> < 85 mΩ a V<sub>GS</sub> = −2.5 V |

### Lo que se concluye
1. **El brownout del Exp. 0b no se traslada a esta placa.** El hub era una tarjeta de desarrollo alimentada por el USB de la laptop, con su propio regulador lineal. En la placa, el ESP32 se alimenta del TPS63021, que regula de 1.8 a 5.5 V a la entrada y entrega 2 A. La corrida 4 de E1 (celda + módulo TPS63020) era la única que se parecía a la placa. *Hipótesis, sin medir:* el bucle de 422 reinicios fue del USB y del regulador de la tarjeta (ya se sospechaba en el reporte del 0b).
2. **El escalón real es chico.** El ESP32 pide ~0.4 A de pico (379 mA, más el sensor, el LED y el buzzer de 50 mA), contra el escalón de 1 A de la figura 22. Escalado linealmente (estimado), la caída con solo los cerámicos queda en ~20 mV. El margen hasta los 3.0 V es de 300 mV, y el detector de brownout del ESP32 (nivel por omisión, ~2.43 V; fuentes secundarias, no la hoja de Espressif) está todavía más abajo.
3. **Qué hace el bulk y qué no.** Un paquete a 1 Mb/s dura milisegundos, y ningún capacitor razonable lo sostiene solo: lo entrega el regulador. El bulk solo cubre los primeros microsegundos, mientras el lazo del TPS63021 reacciona. Con 470 µF más los cerámicos (~35 µF efectivos, estimado con la pérdida por voltaje DC), para que caiga ≤ 100 mV con 0.45 A hay **~110 µs** de margen (t = C·ΔV/I). El lazo de un convertidor de 2.4 MHz reacciona en decenas de µs (estimado). **470 µF ya es varias veces lo necesario**, y la figura 22 muestra que el chip cumple incluso sin bulk. Subir a 1000 µF o más casi no cambia nada en régimen; solo hace más lento el arranque (~4 ms para cargar 0.54 mF con 0.4 A; con 1000 µF, ~9 ms, todavía dentro del RC de EN de ~10 ms).
4. **El bulk de salida no carga a la celda al encender.** Se carga por el arranque suave del TPS63021 (empieza en 400 mA), no directo desde la batería. El que sí ve la celda al cerrar el interruptor es C19 (entrada).
5. **El caso de riesgo real es la celda casi vacía.** Cadena de la celda al TPS63021 (estimado, máximos de hoja): celda ~0.1 Ω + FS8205A ~0.05 (sin dato en su hoja) + F1 0.13 + Q1 0.085 + Q7 0.085 + interruptor, cables y JST ~0.05 ≈ **0.5 Ω**. Con 0.45 A a 3.3 V y 85 % de eficiencia:
   - celda a 3.0 V: ~0.58 A de entrada, VIN ≈ 2.7 V; bien.
   - celda a 2.6 V: ~0.72 A, VIN ≈ 2.2 V, por debajo de 2.3 V, donde el TPS63021 baja su límite de corriente; sigue regulando hasta 1.8 V. El DW01A corta a 2.5 V de todos modos.

   Ningún capacitor de salida arregla esto. Lo que ayuda es un bulk en la entrada (VBB), que con los ~0.5 Ω de la cadena forma un filtro: τ = 0.5 Ω × 47 µF ≈ 24 µs hoy, y con 470 µF ≈ 0.24 ms. Además, el firmware puede avisar por `VBAT_ADC` antes de llegar ahí.
6. **Lo que más importa para no tener brownout ya no es el valor, es el ruteo:** el lazo de entrada y salida del TPS63021 corto (SLVS916I, layout), pistas anchas (clase Power) y vías al plano GND junto a C5, C11 y el pin 2 del módulo.

### Propuesta (PROPUESTA, decisión del usuario)
- **C5 se queda: 470 µF de polímero SMD (C76438), montado por JLCPCB.** Es el valor del Maestro y, según lo anterior, ya sobra margen.
- **Pads THT de reserva, DNP, en paralelo:** C24 en `3V3_MOD` junto a C5 y C25 en `VBB` junto a C19. Huella radial de Ø 8 mm y paso de 3.5 mm (cabe 470–1000 µF / 6.3–16 V). **El cuerpo va por la cara de abajo**, que está vacía (se suelda desde arriba); arriba solo ocupan 2 pads. JLCPCB no los toca, así que la placa sigue con piezas en una sola cara. Si el primer prototipo muestra caídas, se sueldan sin quitar nada; si algo sale mal, un THT se desuelda fácil con cautín y malla.
- **E1 pasa a la primera placa:** misma tabla de la guía (sección 8), midiendo en TP7 (`3V3_MOD`) y TP6, con la carga S3 y la celda a 3.0 V. Criterio propuesto: Vmin ≥ 3.1 V. Predicción (Claude, del punto 2): caída < 100 mV con celda llena. Si no cumple: primero C24, después C25; en firmware, bajar la potencia de TX.
- **Firmware (sin costo):** `VBAT_ADC` para avisar con la celda baja; si hiciera falta, `esp_wifi_set_max_tx_power` y la tasa de ESP-NOW (el pico de 379 mA es de 802.11b a 19.5 dBm).

### Fuentes
- ESP32-WROOM-32E/UE v2.1 (`datasheets/3_esp32/`), tablas 14 y 16, figura 9.
- TI SLVS916I rev. I (`datasheets/1_energia/`), figura 22, 7.3.2, 7.4.1, 8.2.2.3.
- Espressif, *ESP32 Schematic Checklist*: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html
- Umbral del brownout (~2.43 V, nivel mínimo y por omisión en ESP32): foro de Espressif, https://www.esp32.com/viewtopic.php?t=4266 (secundaria).
- JLCPCB, ensamblado THT a mano: +1 día y $3.5 + ~$0.017 por soldadura; piezas sin stock por compra global en 9–15 días: https://jlcpcb.com/help/article/pcb-assembly-faqs y https://jlcpcb.com/capabilities/pcb-assembly-capabilities

## 19. C24 y C25: bulk THT de reserva (2-dic-2026, guía v4.14; P1)

**Decisión del usuario (2-dic-2026):** se aplica la propuesta de la sección 18. C5 se queda en 470 µF SMD (montado por JLCPCB) y se agregan dos lugares THT de reserva, DNP. No se pasa nada más a THT: JLCPCB ensambla todo como estaba.

| Ref | Red | En paralelo con | Valor de referencia | Huella |
|---|---|---|---|---|
| C24 | `3V3_MOD` (pad 1, +) / GND | C5 y el pin 2 de U6 | 470 µF 10 V | `Capacitor_THT:CP_Radial_D8.0mm_P3.50mm` |
| C25 | `VBB` (pad 1, +) / GND | C19 y los VIN de U2 | 470 µF 16 V (VBB llega a 5.5 V con USB; máx. absoluto del TPS63021: 7 V) | la misma |

El valor es de referencia: como son DNP, se compra lo que pida la medición. Pieza: electrolítico low-ESR de 105 °C, Ø 8 mm, paso 3.5 mm, ≥ 10 V (C24) y ≥ 16 V (C25).

**Esquemático (hoja `1_power`):** `scripts_kicad/agregar_c24_c25_sch.py` clona C5 con su GND y su etiqueta. C24 queda a la derecha de C5 con la etiqueta `3V3_MOD`; C25 queda debajo de C19 con la etiqueta global `VBB` (a la derecha de C19 no hay lugar en la hoja). Lleva una nota en inglés con la condición para soldarlos. ERC: 0 errores y las mismas 19 advertencias. Netlist: `3V3_MOD` = C24.1, C5.1, U6.2; `VBB` = C25.1, C19.1, U2.10–13. Respaldo: `energy-antes-C24C25-2026-12-02.kicad_sch.bak`.

**PCB:** `scripts_kicad/agregar_c24_c25_pcb.py`. Las dos huellas van **volteadas a B.Cu**: el cuerpo queda abajo (la cara de abajo estaba vacía) y arriba solo los dos pads, que se sueldan desde arriba. Los lugares se buscaron con un barrido (pads fuera de los courtyards de arriba, círculo de courtyard de R 4.25 mm libre de pasantes y de los tornillos). Con el margen normal salían junto a C5 (107.2, 62) y bajo los pads de U6 (123.45, 72.45), pero a ~0.7–0.9 mm de cobre a cobre, demasiado poco para soldar a mano. Se repitió con **1 mm de holgura extra**:
- C24: pads en (113.2, 68.45) `3V3_MOD` y (113.2, 71.95) GND, entre R26/TP14 y U6; a ~10 mm de C5.
- C25: pads en (124.45, 91.45) `VBB` y (127.95, 91.45) GND, debajo de C20–C22, cerca de los VIN de U2; a ~13 mm de C19.

Para un bulk esa distancia no importa: actúa en decenas de µs, no en los MHz del convertidor (los cerámicos C2, C3 y C20–C22 se quedan pegados a U2). DRC (`--schematic-parity --refill-zones`): **0 errores, paridad 0**, 222 sin rutear (+4) y los mismos 135 avisos de serigrafía. El planificador solo modela la cara de arriba: C24 y C25 le salen como "sin colocar"; el plano no cambia. Respaldo: `dash_nodo-antes-C24C25-2026-12-02.kicad_pcb.bak`.

**Para el gabinete:** un electrolítico de Ø 8 × 11.5 mm por abajo pide **≥ 13 mm libres bajo la placa** (separadores M3 de esa altura), o bien una pieza más baja (Ø 8 × 7–9 mm), o doblar las patas para que quede acostado.

**Al soldarlos:** el + al pad cuadrado (pad 1); en la serigrafía de abajo va el "+" y la mitad sombreada marca el −. En la pasada de serigrafía (paso 6) agregar arriba "C24 +" y "C25 +" junto al pad 1.

**E1 pasa a la primera placa** (sección 18): carga S3, punta en TP7 (`3V3_MOD`) con la tierra corta, celda llena y celda a ~3.0 V. Criterio propuesto: Vmin ≥ 3.1 V. Si no cumple: soldar C24; si sigue, C25; después, potencia de TX en el firmware. La predicción se escribe en `docs/ESTADO.md` antes de medir.

## 20. Existencias para 5 placas (2-dic-2026; H2, primera parte)

Codex revisó las existencias (91 referencias de la BOM v4.14; 76 pobladas con 38 códigos). Claude lo verificó el mismo día con la consulta de datos de las páginas de JLCPCB (`cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=…`; la página pública no muestra el stock sin JavaScript), código por código y con la cantidad × 5:
- **37 de 38 códigos con stock suficiente**; el más justo es L1 (C5120877): 894 contra 5.
- **U2 TPS63021DSJR (C202140): 0.** Se cambia a **TPS63021DSJT (C2070616): 248**. Según JLCPCB, los dos son VSON-14-EP (3 × 4); la diferencia es el carrete (DSJR, 3000; DSJT, 250). Misma huella y pinout: no cambia nada en KiCad.
- Las "discrepancias" que había marcado la R1 en 22 µF (C45783: 4 546 720) y en 10 kΩ (C25804: 37 290 812) no eran reales.
- Se comprobó R30 (C22769): JLCPCB la describe como 1.5 Ω (en el código de UNI-ROYAL, "150K" = 150 × 0.01).

El stock no se reserva hasta pagar: se vuelve a revisar al cotizar.

## 21. Decisiones antes de rutear (2-dic-2026, guía v4.15; P1)

El usuario decidió cuatro puntos abiertos:

| Punto | Antes | Decisión | Qué cambió en KiCad |
|---|---|---|---|
| Tres PROPUESTAS de la v4.5/v4.8 | PROPUESTA | **DECIDIDO**: pin 5 del USBLC6 a +3V3 con C23; R30 de 1.5 Ω en serie con C7; pull-ups de EN e IO0 a 3V3_MOD | Nada: ya estaban así en el esquemático |
| R19, fuente de Q5, R29 | +3V3 | **3V3_MOD** (hallazgo de la R1) | Con R14 abierta para medir corriente, el módulo seguía alimentado desde +3V3 a través de los diodos de protección de GPIO27/GPIO35. `dominio_modulo.py` cambia el símbolo +3V3 por la etiqueta global 3V3_MOD en `sensor.kicad_sch` (104.14, 63.5) y `energy.kicad_sch` (167.64, 52.07) |
| Huella de F1 | `Fuse_1206_3216Metric` (patrón IPC) | **Patrón de RUILON** | Huella nueva `dash:Fuse_1206_RUILON_SMD1206P_C20802`: pads de 1.0 × 1.9 mm con 2.0 mm de hueco (centros a ±1.5 mm), comprobados contra el dibujo "Recommended Pad Layout" de la p. 6 de `SMD1206P150TF_RUILON_C20802.pdf` (A6, 2026-03-09); courtyard ±2.25 × ±1.2 mm |
| Ruteo | — | **Las rutas críticas a mano + autorruteo** | Sección 22 |

Las huellas y las redes nuevas se pasan del esquemático a la PCB con `scripts_kicad/sincronizar_pcb.py <pcb> <net.xml> "dash=<ruta de dash.pretty>"`. El script cambia las huellas que difieren (conserva posición, cara y rotación), reasigna las redes de cada pad y copia la hoja de datos y la descripción. Con eso, la paridad esquemático–PCB queda en 0.

## 22. Ruteo (2-dic-2026, guía v4.15; P1 sección D)

**Método.** Las rutas de potencia y de conmutación se trazaron a mano con un script (`scripts_kicad/preruteo_energia.py`, 65 segmentos fijados). El resto lo ruteó Freerouting, que respeta lo fijado. La primera corrida sin prerruteo dejó caminos largos y serpenteantes en la batería: VSYS medía 81 mm y BATP 60 mm, los dos a 0.5 mm, con varias vías. Por eso se prerruteó la ruta de la batería completa.

**Lo que se trazó a mano** (F.Cu salvo que se indique):
- Planos: In1 = GND y In2 = +3V3, ambos en toda la placa y con tipo de capa `power`. La zona de +3V3 se llama `PWR_3V3`.
- TPS63021 (U2):
  - VBB de C3/C2 a los pines 10–13 con pistas de 1.0 y 0.8 mm. El tramo diagonal rodea el pad de L1, porque la primera versión pasaba a 0.066 mm de él.
  - Los dos nodos de L1 van de los pines 8/9 y 6/7 a los pads de L1 con 0.8 mm y tramos muy cortos.
  - VOUT: los pines 3–5 llegan a un bus de 0.8 mm en y = 86.9 y bajan a C20/C21. C22 va por vía al plano de +3V3.
  - El pin 2 (GND) va al pad expuesto. Cada pad de GND de C2, C3, C19, C20, C21 y C22 tiene un par de vías a GND. Las de C4 se movieron a la izquierda para no tocar el bus de +3V3.
- Batería:
  - VBAT → Q1 → F1 → BATP, que baja por B.Cu con 1.0 mm hasta Q7.
  - VPATH y VSYS con 1.0 mm; VSYS pasa por B.Cu hasta R4. R4 → VBB con 1.0 mm.
  - BAT- con 0.8 mm. Q2.3 tiene dos vías a GND.

**Autorruteo.** Freerouting 2.6.0 con Java 25 (Temurin; la 2.6 exige class file 69), sin interfaz y con la telemetría apagada:
```
FREEROUTING__USAGE_AND_DIAGNOSTIC_DATA__DISABLE_ANALYTICS=true \
java -jar freerouting.jar -de dash.dsn -do dash.ses --router.autorouter.max_passes=100 \
     --gui.enabled=false --api_server.enabled=false --usage_and_diagnostic_data.disable_analytics=true
```
- El DSN se exporta y el SES se importa con `pcbnew` (`scripts_kicad/freerouting/`); ahí quedan también `dash.dsn` y `dash.ses` de esta corrida.
- Freerouting terminó en 4 pasadas con 0 conexiones sin rutear y 0 violaciones, y luego optimizó. El log no mostró ningún envío de analítica.
- Clases de red: Default 0.2/0.15 mm; Power 0.5/0.2 mm; vías de 0.6/0.3 mm.

**Resultado** (archivo del proyecto, con los planos llenos):

| Comprobación | Valor |
|---|---|
| DRC (`--refill-zones --schematic-parity`) | **0 errores eléctricos, 0 sin conectar, 0 diferencias con el esquemático**; quedan las 135 advertencias de serigrafía que ya había (62 sobre cobre, 70 traslapes, 3 en el borde) para la pasada de serigrafía |
| Planos | In1 GND: 1 sola isla de 3727 mm²; In2 +3V3: 1 sola isla de 3639 mm² (de 4000). Las vías no los parten |
| Cobre | F.Cu: 401 segmentos, 865 mm. B.Cu: 162 segmentos, 742 mm. 141 vías |
| Anchos | 0.2 mm (349 segmentos), 0.25 (10), 0.38 (2), 0.5 (147), 0.6 (16), 0.8 (23), 1.0 (16) |
| Par USB (CH340C, full speed) | USB_DP 42.0 mm, USB_DN 47.4 mm a 0.2 mm. A 12 Mb/s la diferencia de 5.4 mm (~30 ps) no importa, porque el flanco dura nanosegundos |
| Potencia | 3V3_MOD 95.9 mm a 0.5 mm, contando las ramas a Q5, R19, R29, C5 y C24. VBUS 83.7 mm a 0.5 mm. VSYS 80.6 mm y BATP 61.1 mm: el tramo de corriente va a 1.0 mm; el resto son ramas de 0.5 mm a puntos de prueba y conectores |

El módulo es el WROOM-32**UE** (antena externa por U.FL), así que no necesita zona libre de cobre bajo la antena.

**Limitaciones.** El DRC comprueba distancias y conectividad, no calidad eléctrica. Lo siguiente sigue **sin medir**: la caída en VSYS/BATP con la corriente de pico, la temperatura de F1 y el ripple de U2 con esta disposición. Eso se mide en E1 sobre la primera placa (ver la sección 18).

**Copias de respaldo:** `dash_nodo-antes-ruteo-2026-12-02.kicad_pcb.bak` (colocada, sin rutear) y los `.bak` anteriores de cada paso.

## 23. Serigrafía (2-dic-2026, guía v4.16; P1)

**Reglas** (JLCPCB, página de capacidades, consultada el 2-dic-2026): texto ≥ 1.0 mm de alto y trazo ≥ 0.15 mm (se usó 1.0/0.15 mm; el título va a 1.5 y la advertencia a 1.2); serigrafía a ≥ 0.15 mm de los pads. Además, criterios propios (preferencias, no reglas del fabricante):
- 0.5 mm entre textos, para que se lean como palabras separadas; con 0.15 se pegaban ("C11C12").
- 0.4 mm a la orilla.
- Nada dentro del courtyard de una pieza, porque al ensamblar queda tapado.
- Las vías están cubiertas por máscara en las dos caras, así que pasar sobre ellas solo penaliza.

**Método.** Script en tres pasos (`scripts_kicad/serigrafia/`; la configuración está en `etiquetas.json`):
1. `volcar_geometria.py` (Python de KiCad) vuelca pads, trazos, courtyards rellenos y vías, y mide la tinta real de cada texto. La caja de renglón de KiCad mide 1.7 mm de alto para un texto de 1.0.
2. `colocar.py` (numpy) rasteriza a 0.05 mm y pone cada texto en la posición libre de menor costo. El costo suma la distancia a sus pads, quedar más cerca de otra pieza que de la suya, el giro y las vías. Se empieza por el texto más restringido.
3. `aplicar.py` (Python de KiCad) escribe el resultado. Se puede volver a correr porque primero borra lo que agregó.

**Qué quedó:**
- **Referencias** de 1.0 mm junto a cada pieza. Cinco pasivos no caben sin quedar bajo otra pieza (R5, R6, R15, R22, C6): su referencia sale solo en el plano de ensamble.
- **Etiquetas de función** en lugar de la referencia (la referencia queda en el plano de ensamble):
  - Conectores: BAT, SW_ON, NTC, SENSOR, PROG, I_MEAS y USB, cada una dentro de la altura de su conector. El pin 1 lo marcan las huellas de KiCad.
  - Botones: RST, BOOT, A y B, girados a la altura de cada botón; ROLE bajo el DIP.
  - Puntos de prueba: el nombre corto de su red (3V3, VBUS, BATP, VPATH, VSYS, VBB, 3V3M, GND, SDA, SCL, INT, XSHUT, TEMP), girado bajo cada pad en la fila y a la altura del pad en la columna.
- **TP7–TP12 sin etiqueta junto al pad.** Están encerrados entre U5, Q3/Q4, el módulo y J4, y moverlos obligaría a rerutear. Por eso la cara B lleva una leyenda con el orden completo:
  - fila, de izquierda a derecha vista desde arriba: 3V3 VBUS BATP VPATH VSYS VBB **3V3M** GND GND;
  - columna, de arriba abajo: SDA SCL INT XSHUT GND.
  
  **TP7 (3V3M) es el séptimo de la fila, después de VBB: es el punto de E1.**
- **"+" en la cara F** junto al pad 1 de C24 y C25. Se sueldan desde arriba con el cuerpo abajo. El "+" queda al menos 1.2 mm más cerca del pad 1 que del 2, porque en la primera corrida el de C25 quedaba a medio camino. BZ1 ya traía su "+".
- **SW3:** se quitaron los textos "ON", "1" y "2" de la huella (en la placa y en `dash.pretty`). Chocaban con sus propios pads, y el cuerpo del DIP ya los trae impresos. Se comprobó contra la hoja de SHOU HAN (C6331180, p. 1): ON hacia arriba, interruptor 1 a la izquierda (pads 1–4) y 2 a la derecha (pads 2–3).
- **Cara B, textos de tablero:**
  - "DASH Node v0.1 · 2026-12", "DO NOT CHARGE IN THE FIELD" y la URL del repositorio;
  - la leyenda de puntos de prueba;
  - la tabla de roles, por posición de cada interruptor: START 0 yd = ON ON; SPLIT 10 yd = ON OFF; SPLIT 20 yd = OFF ON; FINISH+HUB 40 yd = OFF OFF (SW3-1, SW3-2).

  Es la convención de la guía (cerrado = 0; 00 inicio … 11 meta + hub), leyendo los dos dígitos en el orden de los interruptores 1 y 2.
- **Regla para el firmware de producto** (la fija la serigrafía): `rol = 2·ROLE0 + ROLE1` (ROLE0 = interruptor 1, GPIO32; ROLE1 = interruptor 2, GPIO33; abierto = 1 por el pull-up). 0 = START, 1 = SPLIT 10, 2 = SPLIT 20, 3 = FINISH + HUB.

**Resultado:** DRC con los planos llenos en **0 avisos** (antes había 135 de serigrafía), 0 sin conectar y paridad 0. Nuevo en `hardware/export/`:
- `dash_nodo_ensamble.pdf`: capas Fab con todas las referencias, pads en contorno y DNP tachados; la cara B, espejada;
- `dash_nodo_pcb_ruteo.png`, que ahora incluye la serigrafía.

Respaldo: `dash_nodo-antes-serigrafia-2026-12-02.kicad_pcb.bak`.

**Recordatorio (no es de serigrafía):** R4 y R14 (0 Ω, 1206) son DNP a propósito (guía §7). Se sueldan a mano después de probar cada bloque, así que hay que tener puentes de 0 Ω 1206 a la mano: 2 por placa.
