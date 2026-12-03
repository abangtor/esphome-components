# ESPHome Components

Custom ESPHome external components used by Torsten's ESPHome configurations.

## Usage

```yaml
external_components:
  - source: github://abangtor/esphome-components@main
    components:
      - channel_partition
```

List every component required by the device under `components`.

## Components

- `channel_partition` - Exposes selected RGB/RGBW channels from an addressable strip as logical monochrome addressable pixels.
- `horse_run_effect` - Addressable light wipe effect with configurable fade window and finish callback.
- `tx_ultimate_touch` - Sonoff TX Ultimate touch panel support.

The repository follows ESPHome's external component layout:

```text
components/<component_name>/
```

## TX Ultimate UART validation

`tx_ultimate_touch` requires a receive pin and **115200 baud, 8 data bits, no
parity, 1 stop bit (8N1)**. TX is optional because the component only reads touch
frames. ESPHome validates the referenced bus in Python before code generation;
there is no deprecated runtime `check_uart_settings()` call. Invalid bus settings
now fail configuration validation instead of producing a boot-time diagnostic.
Both `uart_id` and the legacy `uart` alias remain supported (not together).

Validation/build checks (run in an ESPHome Python environment):

```sh
python -m unittest discover -s tests -v
esphome compile tests/tx_ultimate_touch_uart.yaml
```

The fixture is for compilation only; do not flash it onto an installed switch.
Configurations using `github://abangtor/esphome-components@main` pick up the fix
when ESPHome refreshes that external-component cache. Clean build files alone
are not a guarantee that the source cache has refreshed.
