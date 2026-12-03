# Autorruteo con Freerouting (P1, 2-dic-2026)

Detalles y resultados: `hardware/auditoria_guia_v3.md`, sección 22. Todos los `.py` corren con el Python de KiCad
(`/mnt/c/Users/aagus/AppData/Local/Programs/KiCad/10.0/bin/python.exe`), con KiCad cerrado y rutas de Windows (`wslpath -w`).

1. `preruteo_energia.py <pcb>` (en `scripts_kicad/`): planos y rutas críticas fijadas.
2. `exportar_dsn.py <pcb> dash.dsn`
3. Freerouting 2.6.0 (Java 25):
   `FREEROUTING__USAGE_AND_DIAGNOSTIC_DATA__DISABLE_ANALYTICS=true java -jar freerouting.jar -de dash.dsn -do dash.ses --router.autorouter.max_passes=100 --gui.enabled=false --api_server.enabled=false --usage_and_diagnostic_data.disable_analytics=true`
4. `importar_ses.py <pcb> dash.ses`
5. `llenar.py <pcb>`: llena los planos (si no, el archivo los guarda vacíos).
6. Revisión: `revisar.py <pcb>` (anchos, vías y pads por red de potencia) e `islas.py <pcb>` (islas de cada plano).
   DRC: `kicad-cli pcb drc --refill-zones --schematic-parity`.

`dash.dsn` y `dash.ses` son los de la corrida que quedó en la placa.
