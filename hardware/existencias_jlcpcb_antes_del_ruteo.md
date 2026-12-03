# Existencias de ensamblado JLCPCB para el nodo DASH

**BOM v4.14 · 5 placas · 2 de diciembre de 2026, 18:04 UTC (12:04 en Ciudad de México)**

**Por disponibilidad de componentes se puede avanzar al ruteo con la huella actual de U2.** De los 38 códigos que se montan en fábrica, 37 tienen existencias suficientes con el código original. Para U2, cotizar **TPS63021DSJT, C2070616**, en lugar del TPS63021DSJR, C202140, que reportó cero. JLCPCB tenía **248** del alternativo para las **5** placas. TI identifica ambas presentaciones como el mismo TPS63021 de salida fija de 3.3 V, mismo marcado y mismo VSON DSJ de 14 pines con pad expuesto. El sufijo distingue el carrete de 250 del de 3000 piezas. El cambio afecta la línea de compra y permite conservar el cobre, la pasta y el pinout. [Ficha TI, tabla de pedido](https://www.ti.com/lit/ds/symlink/tps63021.pdf) · [Embalajes de TI](https://www.ti.com/ods/sysadd/pm/symlink/tps63021_pm.pdf) · [Stock DSJR](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C202140) · [Stock DSJT](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2070616).

## Las tres discrepancias

| Pieza | Posiciones que monta JLCPCB | Para 5 placas | Inventario JLCPCB | Decisión para la cotización |
|---|---|---:|---:|---|
| TPS63021, U2 | U2 | 5 | 0 DSJR / 248 DSJT | Seleccionar [C2070616](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2070616) en la BOM de pedido. |
| 22 µF, 25 V, X5R, 0805, ±20% | C11, C20, C21, C22 | 20 | 4 563 472 | Conservar Samsung CL21A226MAQNNNE, [C45783](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C45783). |
| 10 kΩ, 0603, ±1%, 100 mW | R12, R13, R15, R16, R19, R28 | 30 | 37 646 917 | Conservar UNI-ROYAL 0603WAF1002T5E, [C25804](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C25804). R22 usa el mismo código y queda DNP. |

## Cobertura y lectura

Usé las **91 referencias** de la BOM exportada, incluidos R31 y los dos nuevos capacitores de reserva C24/C25. Hay **76 posiciones de fábrica por placa** (380 colocaciones en cinco placas) y **15 posiciones DNP**. Crucé las 89 referencias que ya tenían propuesta de código y añadí un candidato común para ambos capacitores opcionales. En cada fila, el enlace del código abre la consulta de inventario de ese componente. [BOM de KiCad](export/dash_nodo_bom.csv) · [Propuesta de códigos de partida](lcsc_propuesta.csv) · [Decisiones de montaje y E1](auditoria_guia_v3.md).

Consulté directamente el catálogo de piezas de JLCPCB. Comprobé el código devuelto y el almacén `sz` (Shenzhen). Los campos `stockCount` y `overseasStockCount` coincidieron para cada código de las tablas. La columna «Para 5» cuenta colocaciones. También comprobé que las 38 líneas propuestas tienen margen para el mínimo de montaje y la merma fija publicados por código. La cotización de JLCPCB determina el consumo facturable. Estas cantidades son las observadas en la consulta y quedan sujetas a pedidos de otros clientes. [JLCPCB, inventarios y merma de montaje](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2).

## Inventario completo

Las filas con posiciones DNP junto a referencias pobladas las excluyen del total de fábrica. U2 aparece dos veces para identificar por separado el código original y el que se llevará a cotización.

| Montar | DNP | Código y consulta | Modelo devuelto por JLCPCB | Clase | Para 5 | Stock JLCPCB |
|---|---|---|---|---|---:|---:|
| C1, C4, C6, C9, C10, C12, C18, C23 | C16, C17 | [C14663](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C14663) | CC0603KRX7R9BB104 | Basic | 40 | **34 624 304** |
| C2, C3, C7, C8 | — | [C15850](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C15850) | CL21A106KAYNNNE | Basic | 20 | **5 576 297** |
| C5 | — | [C76438](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C76438) | 6TPB470M | Extended | 5 | **1 545** |
| C11, C20, C21, C22 | — | [C45783](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C45783) | CL21A226MAQNNNE | Basic | 20 | **4 563 472** |
| C13, C14, C15 | — | [C15849](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C15849) | CL10A105KB8NNNC | Basic | 15 | **15 225 354** |
| C19 | — | [C147768](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C147768) | 10TPE47MAZB | Extended | 5 | **8 249** |
| D1 | — | [C10758](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C10758) | SMAJ5.0A | Extended | 5 | **10 775** |
| D2, D4 | — | [C2286](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2286) | KT-0603R | Basic | 10 | **8 017 090** |
| D3 | — | [C12624](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C12624) | KT-0603G | Extended | 5 | **100 625** |
| D5 | — | [C81598](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C81598) | 1N4148W | Basic | 5 | **3 852 471** |
| D6 | — | [C8598](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C8598) | B5819W SL | Basic | 5 | **2 015 948** |
| F1 | — | [C20802](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C20802) | SMD1206P150TF | Extended | 5 | **10 407** |
| J1, J2, J5 | — | [C295747](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C295747) | S2B-PH-SM4-TB(LF)(SN) | Extended | 15 | **5 484** |
| J3 | — | [C165948](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C165948) | TYPE-C-31-M-12 | Extended | 5 | **368 687** |
| J4 | — | [C265405](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C265405) | S6B-PH-SM4-TB(LF)(SN) | Extended | 5 | **13 504** |
| L1 | — | [C5120877](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C5120877) | CKCS5040-1.5uH/M | Extended | 5 | **894** |
| Q1, Q5, Q7 | — | [C15127](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C15127) | AO3401A | Basic | 15 | **732 609** |
| Q2 | — | [C2830320](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2830320) | FS8205A | Extended | 5 | **149 144** |
| Q3, Q4, Q6 | — | [C20526](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C20526) | MMBT3904(RANGE:100-300) | Basic | 15 | **3 835 212** |
| R1, R5, R6, R29, R31 | — | [C25803](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C25803) | 0603WAF1003T5E | Basic | 25 | **15 988 357** |
| R2, R25 | — | [C22775](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C22775) | 0603WAF1000T5E | Basic | 10 | **12 897 580** |
| R3, R10, R11, R27 | — | [C21190](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C21190) | 0603WAF1001T5E | Basic | 20 | **33 215 078** |
| R7, R8 | — | [C23186](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C23186) | 0603WAF5101T5E | Basic | 10 | **15 841 603** |
| R9 | — | [C4211](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C4211) | 0603WAF3001T5E | Basic | 5 | **5 383 539** |
| R12, R13, R15, R16, R19, R28 | R22 | [C25804](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C25804) | 0603WAF1002T5E | Basic | 30 | **37 646 917** |
| R17, R18 | — | [C23140](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C23140) | 0603WAF330JT5E | Basic | 10 | **4 376 921** |
| R23 | — | [C23212](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C23212) | 0603WAF6801T5E | Basic | 5 | **978 300** |
| R26 | — | [C23138](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C23138) | 0603WAF3300T5E | Basic | 5 | **2 237 592** |
| R30 | — | [C22769](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C22769) | 0603WAF150KT5E | Extended | 5 | **158 907** |
| SW1, SW2 | SW4, SW5 | [C318884](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C318884) | TS-1187A-B-A-B | Basic | 10 | **543 506** |
| SW3 | — | [C6331180](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C6331180) | 2.54-2P TPGT | Extended | 5 | **38 989** |
| TH1 | — | [C53308901](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C53308901) | KNTC0603/100KD3950 | Extended | 5 | **2 386** |
| U1 | — | [C351410](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C351410) | DW01A | Extended | 5 | **77 730** |
| U2 | — | [C202140](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C202140) | TPS63021DSJR | Extended | 5 | **0** |
| U2 (alternativa al anterior) | — | [C2070616](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2070616) | TPS63021DSJT | Extended | 5 | **248** |
| U3 | — | [C7519](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C7519) | USBLC6-2SC6 | Extended | 5 | **21 621** |
| U4 | — | [C16581](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C16581) | TP4056-42-ESOP8 | Extended | 5 | **48 391** |
| U5 | — | [C84681](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C84681) | CH340C | Extended | 5 | **54 374** |
| U6 | — | [C701344](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C701344) | ESP32-WROOM-32UE-N4 | Extended | 5 | **8 828** |

### Códigos de uso exclusivamente manual u opcional

| Montar | DNP | Código y consulta | Modelo devuelto por JLCPCB | Clase | Para 5 en fábrica | Stock JLCPCB |
|---|---|---|---|---|---:|---:|
| — | BZ1 | [C409843](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C409843) | YS-MBZ12085C03R16 | Extended | 0 | **48** |
| — | C24, C25 | [C428866](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C428866) | FP-016RE471M-NECG | Extended | 0 | **1 858** |
| — | J6 | [C37208](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C37208) | 2.54-1x6PStraight pin | Extended | 0 | **65 906** |
| — | J7 | [C2905434](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C2905434) | KH-2.54PH180-1X2P-L11.5 | Extended | 0 | **46 057** |
| — | R4, R14 | [C17888](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C17888) | 1206W4F0000T5E | Basic | 0 | **1 963 882** |
| — | R20, R21 | [C23162](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C23162) | 0603WAF4701T5E | Basic | 0 | **17 216 240** |
| — | R24 | [C21189](https://jlcpcb.com/api/overseas-pcb-order/v1/smtComponentShopCart/getComponentDetail?componentCode=C21189) | 0603WAF0000T5E | Basic | 0 | **13 115 818** |

- **BZ1 y puentes.** BZ1 se suelda a mano por indicación del fabricante. R4 y R14 también se montan a mano después de la prueba por bloques. Para completar cinco unidades hacen falta 5 buzzers y 10 puentes. La cifra de JLCPCB corresponde al servicio de ensamblado. Para compra suelta, la ficha pública de LCSC de BZ1 mostraba 100 unidades en una captura previa, con mínimo de 5. Confirmar la cantidad en el canal de compra al pedirlos. [BZ1 en LCSC](https://www.lcsc.com/product-detail/C409843.html) · [Puente de 0 Ω en LCSC](https://www.lcsc.com/product-detail/C17888.html).
- **C24 y C25.** Se dejan vacíos hasta E1. Si el ensayo pide 470 µF, el candidato Nichicon C428866 admite 16 V en ambas posiciones, Ø8 mm, paso 3.5 mm, altura 11.5 mm, ESR 10 mΩ a 100 kHz y temperatura de hasta 105 °C. La elección del candidato es para evaluar disponibilidad. Confirmar la holgura del gabinete y el comportamiento del riel al incorporarlo. [Ficha JLCPCB](https://jlcpcb.com/partdetail/Nichicon-FP_016RE471MNECG/C428866) · [Auditoría de C24/C25](auditoria_guia_v3.md).
- **Cierre de compra.** Llevar U2 C2070616 a la cotización H2 y comprobar que JLCPCB lo asigna al lote. El monto contra el presupuesto y el plazo efectivo siguen pendientes de esa cotización. La revisión se hizo sin reservar ni comprar material. [Estado del proyecto](../docs/ESTADO.md).
