# Revisión externa del esquemático del nodo DASH (para Codex)

**Qué es esto:** el esquemático de la placa de nodo está completo: 5 hojas, ERC con 0 errores. Antes de pasar a la PCB, queremos una segunda revisión independiente. Este archivo no repite la información: dice **dónde está cada cosa y qué comprobar**.

**Contexto mínimo:** un ESP32-WROOM-32UE con un sensor ToF VL53L1X, una celda 18650 y USB-C (carga y programación). Es una sola PCB para las 4 puertas de un cronómetro de 40 yardas; la ensambla JLCPCB. El proyecto se trabaja en español; los textos dentro de KiCad, en inglés.

## Reglas

1. **Fuente de verdad:** `docs/DASH_Documento_Maestro_v2.3.docx` (arquitectura) y `hardware/guia_esquematico/guia_esquematico.pdf` **v4.9** (circuito). Si el esquemático contradice la guía, repórtalo; no decidas cuál está bien sin una hoja de datos.
2. **No edites** los `.kicad_sch` ni la guía. Escribe todo en `hardware/revision_codex_resultados.md` (formato al final). El usuario decide qué se aplica.
3. **Cita la evidencia de cada hallazgo:** archivo y página de la hoja de datos, o la red de la netlist. Si algo no se puede verificar con lo que hay, márcalo "sin verificar"; no lo supongas.
4. **Distingue** lo medido, lo calculado de una hoja de datos y lo estimado.

## Dónde está todo

| Qué | Dónde |
|---|---|
| Guía del esquemático (qué va conectado a qué, valores, huellas, LCSC por hoja) | `hardware/guia_esquematico/guia_esquematico.pdf` (fuente HTML: `guia_esquematico.html`). Secciones 4–7, una por hoja; la 9 trae la lista "Cómo lo revisamos"; la 10, lo pendiente antes de fabricar |
| Esquemático exportado (sin necesidad de KiCad) | `hardware/export/`: `dash_nodo_esquematico.pdf`, `dash_nodo_netlist.xml`, `dash_nodo_redes.txt` (resumen legible de la netlist), `dash_nodo_bom.csv`, `dash_nodo_erc.txt` |
| Proyecto de KiCad 10 | `hardware/dash_nodo/` (**fuera de git**; si trabajas desde un clon, usa `hardware/export/`). Hojas: `energy.kicad_sch` (1_power), `usb_charging.kicad_sch` (2), `esp32.kicad_sch` (3), `sensor.kicad_sch` (4), `ui_test.kicad_sch` (5) |
| Huellas importadas | `hardware/dash_nodo/lib/dash.pretty/*.kicad_mod` (y símbolos en `lib/dash.kicad_sym`) |
| Huellas y símbolos estándar de KiCad | `/mnt/c/Users/aagus/AppData/Local/Programs/KiCad/10.0/share/kicad/{footprints,symbols}/` |
| Hojas de datos, por hoja del esquemático | `hardware/datasheets/<1_energia, 2_usb_carga, 3_esp32, 4_sensor_interfaz>/`. **`hardware/datasheets/README.md`** dice qué se verificó en cada una y qué falta |
| Revisiones anteriores (para no redescubrir lo ya resuelto) | `hardware/auditoria_guia_v3.md`, secciones 7–12 (hoja por hoja) |
| Decisiones de arquitectura | `docs/adr/ADR-013-modulo-soldado-pcba.md`, `docs/adr/ADR-014-carga-compartida.md` |
| Estado del proyecto | `docs/ESTADO.md` |

## Qué verificar

### 1. Conexiones contra la guía
Compara la netlist (`hardware/export/dash_nodo_redes.txt`) con las secciones 4–7 de la guía, pin por pin, y recorre la lista "Cómo lo revisamos" de la sección 9.
- **Puntos de mayor riesgo:**
  - Que `BAT-` y `GND` sean redes distintas.
  - Q7 (carga compartida): drain en `BATP`, source en `VPATH`.
  - VINA del TPS63021, solo con su capacitor.
  - TXD0/RXD0 cruzados.
  - El auto-reset.
  - La polaridad de los LED y de D5.
- **ERC esperado:** 0 errores y 19 advertencias `pin_to_pin` (piezas importadas U2 y Q2). Si encuentras otra cosa, repórtala.

### 2. Cada pieza contra su hoja de datos
Para cada pieza con hoja en `hardware/datasheets/`:
- Los pines del símbolo contra el pinout.
- La numeración y las dimensiones de los pads de la huella contra el patrón recomendado.
- Los valores contra la aplicación típica.
- Que ningún voltaje de la placa pase el máximo absoluto, por ejemplo con VBUS de 5.5 V en el peor caso.

Pendientes ya conocidos (confírmalos o corrígelos, no hace falta redescubrirlos):
- **J3 USB-C:** las ranuras miden 1.2 mm en KiCad y 1.4 mm en la hoja; los postes, Ø 0.65 contra 0.60.
- **L1:** separación entre pads de 1.6 mm; la hoja pide 1.4.
- **J4:** patrón JST no comparado a detalle.
- **USBLC6:** la hoja que hay es la rev. 5 de 2011.
- **FS8205A y TPS63021:** huellas importadas (VSON-14 con almohadilla).

Las resistencias y los capacitores genéricos no tienen hoja: revisa valor, voltaje y encapsulado.

### 3. Las PROPUESTAS: ¿funcionan?
En la guía, `PROPUESTA` marca lo que propuso Claude y el usuario no ha decidido (busca la palabra; hay ~29). Para cada una, da un veredicto: **funciona / no funciona / cambiar a…**, con un número que lo respalde. Prioridad:
1. **C23:** pin 5 del USBLC6 a `+3V3` en lugar de VBUS. Justificación en la auditoría, sección 8.
2. **R30 de 1.5 Ω en serie con C7** (sobretiro al enchufar). Auditoría, sección 8.
3. **Pull-ups de EN e IO0 a `3V3_MOD`** en lugar de `+3V3`. Auditoría, sección 11. Revisa también el camino que queda: el TXD del CH340C → R27 → módulo apagado mientras R14 está abierta (~2.8 mA estimados).
4. **R27 de 1 kΩ** en el TXD del CH340C, y J6 como header de respaldo.
5. **R19 en el gate de Q5** (sensor apagado mientras el ESP32 arranca).
6. **R4 y R14 de 0 Ω sin poblar** para la prueba por bloques.
7. Las demás que encuentres.

### 4. Buzzer: lo más fuerte posible sin dañar al ESP32 ni a la batería
Hoy BZ1 está **sin pieza ni huella** (hoja 5, guía sección 7). El circuito: `+3V3` → BZ1 → colector de Q6 (MMBT3904); R26 de 1 kΩ desde GPIO26; D5 (1N4148W) de rueda libre.

**Objetivo:** que se oiga lo más posible (criterio propuesto: a 15 m con el ruido de un entrenamiento).

**Límites que no se pueden pasar.** Cítalos de las hojas:
- **Corriente del GPIO26** dentro de lo recomendado por Espressif: `3_esp32/`, sección de características DC.
- **El riel de 3.3 V** no debe bajar de **3.1 V**: es el criterio del experimento E1 (`docs/ESTADO.md`). En el Exp. 0b hubo brownouts del hub con USB bajo carga de WiFi, con picos del ESP32 de ~0.5 A.
- **La corriente de salida del TPS63021** con la celda baja: `1_energia/`, rev. I.
- **El lado de la batería:**
  - el umbral de sobrecorriente del DW01A con el FS8205A;
  - el PTC F1, con 1.5 A de retención;
  - la celda.
- **El MMBT3904:** corriente máxima de colector, y hFE y saturación a esa corriente.

**Entrega:**
1. **Pieza:** código LCSC con existencias, ≥ 12 mm, magnético o piezo, de excitación externa. Incluye frecuencia de resonancia, nivel sonoro a su voltaje y corriente.
2. **Alimentación:** de `+3V3` o de `VSYS`, y si lleva resistencia en serie.
3. **R26:** valor recalculado para que Q6 sature.
4. **Peor caso:** la corriente total y la caída del riel con WiFi transmitiendo a la vez.
5. **D5:** si sigue haciendo falta.
6. **Huella:** cuál importar.

### 5. Códigos LCSC de todas las piezas
Hoy el campo `LCSC` está vacío en todo el esquemático. Para cada línea de `hardware/export/dash_nodo_bom.csv` propón un código:
- **Preferencia:** pieza Basic de JLCPCB sobre Extended, y con existencias.
- **Que coincida:**
  - el encapsulado con la huella;
  - el voltaje nominal con la red donde va, con margen (los 10 µF en VBUS y BATP, por ejemplo);
  - la tolerancia;
  - el rango de temperatura.
- **Las DNP también llevan código**, para soldarlas a mano.

Los códigos que ya trae la guía están en las tablas de las secciones 4–7. Sin código todavía:
- 22 µF 0805
- R9 de 3 kΩ
- R30 de 1.5 Ω
- NTC de 100 kΩ 0603
- LED verde
- JST-PH de 2 pines (J1, J2, J5)
- el buzzer

**Regla del proyecto:** la hoja que vale es la del fabricante de ese código LCSC (`hardware/datasheets/README.md`, regla 1). Si un código cambia el fabricante de una pieza ya verificada, dilo.

Entrega `hardware/lcsc_propuesta.csv` con las columnas: `Ref,Valor,Huella,LCSC,Fabricante,NumeroDeParte,Basic/Extended,Existencias(fecha),Nota`. Si no tienes acceso al catálogo, deja la columna `LCSC` con candidatos marcados "sin verificar".

## Formato de `hardware/revision_codex_resultados.md`

Una tabla por sección de arriba (1–5) con: **Severidad** (crítico / importante / menor / OK), **Dónde** (hoja y referencia), **Hallazgo**, **Evidencia** (archivo, página o red) y **Propuesta**. Al final, una lista corta de lo que no pudiste verificar.

## Herramientas (opcional, solo en la máquina local)
- `kicad-cli`: `/mnt/c/Users/aagus/AppData/Local/Programs/KiCad/10.0/bin/kicad-cli.exe` (recibe rutas de Windows: `wslpath -w`). Ejemplo: `sch erc --severity-all -o <salida> <dash_nodo.kicad_sch>`. Deja un `~dash_nodo.kicad_pro.lck` huérfano: bórralo si KiCad no está abierto.
- **Leer los PDF** de hojas de datos: `.venv/bin/python` tiene `pymupdf`. Varias hojas son imágenes: conviértelas a PNG para leer los dibujos.
