"""Real ESPHome config validation; run with the ESPHome Python environment."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = (ROOT / 'tests/tx_ultimate_touch_uart.yaml').read_text().replace(
    'path: ../components', 'path: ' + str(ROOT / 'components'))


class TouchUARTTest(unittest.TestCase):
    def validate(self, config, error=None):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'test.yaml'
            file.write_text(config)
            result = subprocess.run([sys.executable, '-m', 'esphome', 'config', str(file)],
                                    capture_output=True, text=True)
        output = result.stdout + result.stderr
        if error is None:
            self.assertEqual(result.returncode, 0, output)
        else:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(error, output)

    def test_valid(self):
        self.validate(BASE)

    def test_defaults(self):
        self.validate(BASE.replace('  data_bits: 8\n  parity: NONE\n  stop_bits: 1\n', ''))

    def test_rx_only(self):
        self.validate(BASE.replace('  tx_pin: GPIO19\n', ''))

    def test_legacy_uart_alias(self):
        self.validate(BASE.replace('  uart_id: touch_bus', '  uart: touch_bus'))

    def test_uart_auto_binding(self):
        self.validate(BASE.replace('  uart_id: touch_bus\n', ''))

    def test_wrong_format(self):
        for old, new, error in [
            ('baud_rate: 115200', 'baud_rate: 57600', 'requires baud rate 115200'),
            ('data_bits: 8', 'data_bits: 7', 'requires 8 data bits'),
            ('parity: NONE', 'parity: EVEN', 'requires parity NONE'),
            ('stop_bits: 1', 'stop_bits: 2', 'requires 1 stop bits'),
        ]:
            with self.subTest(setting=new):
                self.validate(BASE.replace(old, new), error)

    def test_rx_required(self):
        self.validate(BASE.replace('  rx_pin: GPIO22\n', ''), 'declare a rx_pin')

    def test_mixed_alias_rejected(self):
        self.validate(BASE + '  uart: touch_bus\n', "Use either 'uart_id' or legacy 'uart', not both")

    def test_runtime_check_removed(self):
        source = (ROOT / 'components/tx_ultimate_touch/tx_ultimate_touch.cpp').read_text()
        self.assertNotIn('check_uart_settings', source)


if __name__ == '__main__':
    unittest.main()
