"""Exercise the actual metadata CLI against local DESCRIPTION fixtures."""
from pathlib import Path
import shutil
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("scripts/update_cran_package_metadata.py")
CV = Path("cv/antonio_deleon_cv.tex")
DATA = Path("_data/cran_packages.yml")
USE = r"\exdqlmversion"


class UpdaterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for relative in (SCRIPT, CV, DATA):
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)
        self.cv = self.root / CV
        self.data = self.root / DATA
        self.fixture = self.root / "DESCRIPTION"
        metadata = self.data.read_text(encoding="utf-8")
        self.version = re.search(r'^  version: "([^"]+)"$', metadata, re.M)[1]
        self.published = re.search(r'^  published: "([^"]*)"$', metadata, re.M)[1]
        self.new_version = self.version + ".1"
        self.definition = r"\newcommand{\exdqlmversion}{" + self.version + "}"

    def run_cli(self, version=None, check=False):
        version = self.version if version is None else version
        self.fixture.write_text(
            f"Package: exdqlm\nVersion: {version}\nDate/Publication: {self.published}\n",
            encoding="utf-8",
        )
        command = [
            sys.executable, str(self.root / SCRIPT), "--description-file",
            str(self.fixture),
        ]
        if check:
            command.append("--check")
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def snapshot(self):
        return self.cv.read_bytes(), self.data.read_bytes()

    def test_same_version_no_changes(self):
        before = self.snapshot()
        self.assert_success(self.run_cli())
        self.assert_success(self.run_cli(check=True))
        self.assertEqual(before, self.snapshot())

    def test_new_version_and_idempotence(self):
        before_cv = self.cv.read_text(encoding="utf-8")
        before = self.snapshot()
        result = self.run_cli(self.new_version, check=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(before, self.snapshot())
        self.assert_success(self.run_cli(self.new_version))
        expected_cv = before_cv.replace(self.definition, self.definition.replace(self.version, self.new_version))
        self.assertEqual(self.cv.read_text(encoding="utf-8"), expected_cv)
        self.assertIn(f'version: "{self.new_version}"', self.data.read_text(encoding="utf-8"))
        after = self.snapshot()
        self.assert_success(self.run_cli(self.new_version))
        self.assert_success(self.run_cli(self.new_version, check=True))
        self.assertEqual(after, self.snapshot())

    def test_bad_markers_do_not_write_either_output(self):
        source = self.cv.read_text(encoding="utf-8")
        for broken in (
            source.replace(self.definition, ""),
            source + "\n" + self.definition + "\n",
            source.replace("v" + USE, "v" + self.version),
            source + "\n" + USE + "\n",
        ):
            with self.subTest(broken=broken[-100:]):
                self.cv.write_text(broken, encoding="utf-8")
                before = self.snapshot()
                result = self.run_cli(self.new_version)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Expected one CV exdqlm version", result.stderr)
                self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main()
