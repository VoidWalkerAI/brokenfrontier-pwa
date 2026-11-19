import tempfile
import unittest
from pathlib import Path
import shutil
import re

from tools.bump_build import bump


class BuildBumpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.html = 'window.BF_BUILD = "9";\n<p>Keep this content</p>\n'
        self.worker = '// SERVICE WORKER v56\nconst CACHE_NAME = "brokenfrontier-cache-v56";\nconst CORE = ["./index.html"];\n'
        (self.root / 'index.html').write_text(self.html)
        (self.root / 'service-worker.js').write_text(self.worker)

    def test_independent_counters_and_unrelated_content(self):
        (self.root / 'save.js').write_text('unchanged')
        versions = bump(self.root)
        self.assertEqual(versions, {'index.html': 10, 'service-worker.js': 57})
        self.assertEqual((self.root / 'index.html').read_text(), self.html.replace('"9"', '"10"'))
        self.assertEqual((self.root / 'service-worker.js').read_text(), self.worker.replace('v56', 'v57'))
        self.assertEqual((self.root / 'save.js').read_text(), 'unchanged')

    def test_check_does_not_write(self):
        bump(self.root, check=True)
        self.assertEqual((self.root / 'index.html').read_text(), self.html)
        self.assertEqual((self.root / 'service-worker.js').read_text(), self.worker)

    def test_obsolete_worker_marker_fails_before_any_write(self):
        old = 'const BUILD = "9";\n'
        (self.root / 'service-worker.js').write_text(old)
        with self.assertRaises(ValueError):
            bump(self.root)
        self.assertEqual((self.root / 'index.html').read_text(), self.html)
        self.assertEqual((self.root / 'service-worker.js').read_text(), old)

    def test_duplicate_marker_fails_before_any_write(self):
        (self.root / 'index.html').write_text(self.html + self.html)
        with self.assertRaises(ValueError):
            bump(self.root)
        self.assertEqual((self.root / 'service-worker.js').read_text(), self.worker)

    def test_missing_file_fails_before_any_write(self):
        (self.root / 'service-worker.js').unlink()
        with self.assertRaises(FileNotFoundError):
            bump(self.root)
        self.assertEqual((self.root / 'index.html').read_text(), self.html)

    def test_real_site_bumps_only_in_an_isolated_copy(self):
        project = Path(__file__).resolve().parents[1]
        originals = {name: (project / name).read_bytes() for name in ['index.html', 'service-worker.js']}
        page = int(re.search(rb'window\.BF_BUILD\s*=\s*"([0-9]+)"', originals['index.html']).group(1))
        cache = int(re.search(rb'brokenfrontier-cache-v([0-9]+)', originals['service-worker.js']).group(1))
        for name in originals:
            shutil.copyfile(project / name, self.root / name)
        self.assertEqual(bump(self.root), {'index.html': page + 1, 'service-worker.js': cache + 1})
        for name, original in originals.items():
            self.assertEqual((project / name).read_bytes(), original)
            self.assertNotEqual((self.root / name).read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
