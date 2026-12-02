"""Exercise local GEFS timeout recovery without contacting providers or GitHub."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("timeout") and shutil.which("flock"), "requires GNU timeout and flock")
class SiteUpdateTimeoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="site-update-timeout-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "scripts").mkdir()
        (self.root / "bin").mkdir()
        shutil.copy2(ROOT / "scripts/run_site_updates_and_push.sh", self.root / "scripts")
        self.write_executable(
            "bin/git",
            'printf "%s\\n" "$*" >> "$TEST_GIT_LOG"\nexit 0\n',
        )
        self.write_executable("scripts/update_big_trees_forecast.sh", 'touch "$TEST_NWS_MARKER"\n')
        self.env = {
            **os.environ,
            "PATH": f"{self.root / 'bin'}:{os.environ['PATH']}",
            "PYTHON_BIN": sys.executable,
            "RUN_CLIMATE": "0",
            "RUN_GEFS": "1",
            "RUN_NWS": "1",
            "RUN_QDESN": "0",
            "GEFS_TIMEOUT_SEC": "1",
            "ALLOW_DIRTY": "1",
            "ALLOW_STALE_ON_ERROR": "0",
            "TEST_GIT_LOG": str(self.root / "git-commands.log"),
            "TEST_NWS_MARKER": str(self.root / "nws-ran"),
        }

    def write_executable(self, relative, body):
        path = self.root / relative
        path.write_text("#!/usr/bin/env bash\nset -euo pipefail\n" + body)
        path.chmod(0o755)

    def run_updates(self):
        return subprocess.run(
            ["bash", str(self.root / "scripts/run_site_updates_and_push.sh")],
            env=self.env,
            text=True,
            capture_output=True,
            timeout=20,
        )

    def test_hung_gefs_is_bounded_releases_lock_and_does_not_commit(self):
        self.write_executable("scripts/update_big_trees_gefs_forecast.sh", "sleep 60\n")
        started = time.monotonic()
        result = self.run_updates()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertLess(time.monotonic() - started, 15)
        self.assertIn("exceeded 1s", result.stdout)
        self.assertTrue((self.root / "nws-ran").exists())
        commands = (self.root / "git-commands.log").read_text().splitlines()
        self.assertFalse(any(line.startswith(("add ", "commit ", "push")) for line in commands))
        lock = subprocess.run(["flock", "-n", str(self.root / "logs/site_updates/run.lock"), "true"])
        self.assertEqual(lock.returncode, 0, "timed-out workers must not retain the run lock")

    def test_successful_gefs_keeps_environment_and_normal_completion(self):
        self.write_executable(
            "scripts/update_big_trees_gefs_forecast.sh",
            'test "$GEFS_FORECAST_ALLOW_STALE_ON_ERROR" = 0\n',
        )
        result = self.run_updates()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.root / "nws-ran").exists())
        self.assertIn("No tracked updates to commit", result.stdout)

    def test_invalid_limits_fail_before_git_or_update_steps(self):
        for value in ("0", "-1", "bad"):
            with self.subTest(value=value):
                self.env["GEFS_TIMEOUT_SEC"] = value
                result = self.run_updates()
                self.assertEqual(result.returncode, 1)
                self.assertIn("must be a positive integer", result.stdout)
                self.assertFalse((self.root / "git-commands.log").exists())
                self.assertFalse((self.root / "nws-ran").exists())

    def test_disabled_gefs_does_not_require_a_limit(self):
        self.env.update(RUN_GEFS="0", GEFS_TIMEOUT_SEC="0")
        result = self.run_updates()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.root / "nws-ran").exists())


if __name__ == "__main__":
    unittest.main()
