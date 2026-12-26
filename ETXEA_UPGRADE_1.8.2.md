# Upgrade YamBMS 1.7.0 → 1.8.2 (Etxea)

Preparado el 2026-12-22. **Instalado desde el 2026-12-23.** Se conserva como registro; la versión en uso está en la
cabecera de `YamBMS_Etxea_v1.8.2.yaml` y las funciones propias en
[Full_charge_of_every_BMS.md](documents/README/Full_charge_of_every_BMS.md).

- YAML: `YamBMS_Etxea_v1.8.2.yaml` (rama `yambms-1.8.2-etxea-jk-propio`, tag `etxea-1.8.2-rc4`)
- Rollback: `YamBMS_Etxea_CANDIDATE_v1.7.1.yaml` (tags `update-candidate-2026-08-17-soc-na-fix-v7` / `v8`)
- Foto de ajustes antes del upgrade: `../yambms_ajustes_pre_1.8.2_20261222.json` (142 entidades number/select/switch)
- ESPHome requerido: ≥ 2026.10 (compilado y validado con 2026.12.2)

## Cuándo

De día, con sol, con alguien delante del cuadro y la batería por encima del 50 %.
Si el CAN no levanta, el Multi se queda sin BMS: el ESS deja de cargar y descargar
según DVCC y la casa sigue alimentada por la red a través del Multi.

## Antes

1. Confirmar que HA ve YamBMS online y el `CANBUS 1` en `on`.
2. Comprobar que el estado de carga NO es Bulk/Cut-Off (mejor Float o Wait).
3. Dejar `switch.yambms_1_request_force_charge` como se quiera tras el upgrade
   (estaba **on** desde el 20-dic 18:19).
4. Tener a mano el cable USB-C del Freenove por si la OTA falla (flasheo por USB).

## Flasheo

Copiar `secrets.yaml` real (wifi_ssid, wifi_password, domain) junto al YAML y:

```
esphome run YamBMS_Etxea_v1.8.2.yaml --device 172.26.1.77
```

OTA: tarda ~1 min; el ESP reinicia. Los BMS no se tocan (sus ajustes viven en los JK).

## Después (en este orden, dentro de los primeros 5 min)

1. YamBMS vuelve a estar online en HA (puede tardar ~30 s).
2. `Inverter brand` = **Victron** (viene así de serie en este YAML) y
   `Inverter link protocol` = `Victron - CAN ...`. Si saliese `Not defined`,
   elegir Victron a mano: hasta entonces el CAN al Multi está inactivo.
3. `CANBUS 1` status = on y en el Cerbo GX el BMS aparece de nuevo (Lista de dispositivos).
4. Comparar con la foto `yambms_ajustes_pre_1.8.2_20261222.json`. Valores fijos decididos:
   - Bulk 55.2 V · Float 53.6 V · Rebulk 52.8 V
   - Inverter offset 0.3 V
   - EOC timer **off**
   - JK: inicio de balanceo 3.44 V, capacidades 283/271 Ah (en los JK, no cambian)
   - Force charge start/stop SoC 10/30
5. Entidades renombradas o eliminadas en 1.8.x: `select.yambms_1_canbus_1_yambms_name`
   (eliminada) y `..._yambms_protocol` (sustituida por Inverter brand + Protocol).
   Revisar automatizaciones/dashboards de HA que las usen.
6. `short circuit protection delay` pasa a mostrarse en µs reales: 1000 veces el valor de
   antes (1.5 -> 1500). Es correcto, no hay que tocarlo.
7. Comprobar que SoC, celdas y temperaturas tienen valores reales (no 0, no 100/-100).

## Rollback

El YAML está en esta misma rama. Es del 18-ago y necesita ESPHome **2026.7.4** (no el
2026.12): instalarlo en un venv aparte (`python3 -m venv v && v/bin/pip install esphome==2026.7.4`)
y dejar el firmware compilado ANTES de flashear la 1.8.2.

```
esphome run YamBMS_Etxea_CANDIDATE_v1.7.1.yaml --device 172.26.1.77
```

Si la OTA no arranca (no vuelve a la red en 2-3 min): cable USB y el mismo comando con
`--device /dev/ttyACM0`.
