import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

def load_script(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

build = load_script('build_image', 'build-image.py')
prepare = load_script('prepare_environment', 'prepare-environment.py')

class TestBuildFlow(unittest.TestCase):
    def test_overlay_contains_the_provided_public_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            key = folder / 'authorized_keys'
            key.write_text('ssh-ed25519 PUBLIC_KEY_TESTE teste\n')
            with patch.object(build, 'PRIVATE', folder):
                files = build.stage_overlay(key)
            staged = folder / 'root-overlay/home/victor/.ssh/authorized_keys'
            self.assertEqual(staged.read_bytes(), key.read_bytes())
            self.assertEqual(staged.stat().st_mode & 0o777, 0o600)
            self.assertIn((staged, Path('home/victor/.ssh/authorized_keys'), 0o600), files)

    def test_channel_check_accepts_timestamp_but_rejects_other_release(self):
        self.assertTrue(prepare.channel_matches('[21:04:04] Channel: v26.06 (pmaports: v26.06)\n', 'v26.06'))
        self.assertFalse(prepare.channel_matches('[21:04:04] Channel: edge\n', 'v26.06'))
        self.assertFalse(prepare.channel_matches('Channel: v26.06-extra\n', 'v26.06'))

if __name__ == '__main__':
    unittest.main()
