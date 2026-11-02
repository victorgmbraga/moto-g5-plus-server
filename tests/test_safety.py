import sys
import tempfile
import unittest
import struct
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import common
from imageaudit import FORBIDDEN, installed_packages, fdt_properties

class TestSafety(unittest.TestCase):
    def test_forbidden_commands_are_not_run(self):
        with patch('subprocess.run') as run:
            for args in (['fastboot', 'flash', 'userdata', 'file'],
                         ['pmbootstrap', 'flasher', 'flash_rootfs'],
                         ['x', '--sdcard=/dev/sda'], ['adb', 'reboot']):
                with self.assertRaises(RuntimeError):
                    common.run(args)
            run.assert_not_called()

    def test_rejects_out_of_bounds_partition(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            p = Path(tmp) / 'bad.img'
            data = bytearray(2048)
            data[510:512] = b'\x55\xaa'
            for i, start, length in ((0, 1, 1), (1, 2, 20)):
                off = 446 + 16 * i
                data[off + 4] = 0x83
                struct.pack_into('<II', data, off + 8, start, length)
            p.write_bytes(data)
            with self.assertRaises(RuntimeError):
                common.partitions(p)

    def test_gui_packages_and_firmware(self):
        for name in ('phosh', 'sway', 'xorg-server', 'postmarketos-ui-phosh'):
            self.assertTrue(FORBIDDEN.search(name), name)
        for name in ('firmware-qcom-adreno-a530', 'soc-qcom-msm8953-modem'):
            self.assertFalse(FORBIDDEN.search(name), name)

    def test_parse_apk_and_reject_invalid_dtb(self):
        self.assertEqual(installed_packages('P:openssh-server\nV:1-r0\nA:aarch64\n')[0]['A'], 'aarch64')
        with self.assertRaises(ValueError):
            fdt_properties(b'invalido')

if __name__ == '__main__':
    unittest.main()
