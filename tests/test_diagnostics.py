import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        binary = os.environ.get("DIAGNOSTICS_BINARY")
        if binary:
            cls.binary = Path(binary).resolve()
            if not cls.binary.is_file():
                raise FileNotFoundError(f"Diagnostics binary not found: {cls.binary}")
            return
        cls.build = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.build.cleanup)
        cls.binary = Path(cls.build.name) / "diagnostics"
        subprocess.run(
            ["gcc", "-Wall", "-Wextra", "-Werror", "-std=c11",
             "-o", str(cls.binary), str(ROOT / "diagnostics.c")],
            check=True,
        )

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.led = Path(self.temp.name) / "brightness"
        self.led.write_text("0\n", encoding="ascii")

    def run_app(self, *args, path=None):
        env = os.environ.copy()
        env["DIAGNOSTICS_LED_PATH"] = str(path if path is not None else self.led)
        return subprocess.run(
            [str(self.binary), *args], env=env, capture_output=True,
            text=True, timeout=10,
        )

    def test_on_and_off(self):
        for command, expected in (("on", "1\n"), ("off", "0\n")):
            with self.subTest(command=command):
                result = self.run_app(command)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.led.read_text(encoding="ascii"), expected)

    def test_invalid_commands(self):
        for args in ((), ("banana",), ("blink",), ("on", "extra")):
            with self.subTest(args=args):
                result = self.run_app(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Usage:", result.stderr)
                self.assertEqual(self.led.read_text(encoding="ascii"), "0\n")

    def test_invalid_blink_counts(self):
        for count in ("0", "-1", "101", "abc", "3x", "999999999999999999999999"):
            with self.subTest(count=count):
                result = self.run_app("blink", count)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Blink count", result.stderr)
                self.assertEqual(self.led.read_text(encoding="ascii"), "0\n")

    def test_blink_finishes_off(self):
        result = self.run_app("blink", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.led.read_text(encoding="ascii"), "0\n")

    def test_missing_led_interface(self):
        missing = Path(self.temp.name) / "missing" / "brightness"
        for args in (("on",), ("blink", "100")):
            with self.subTest(args=args):
                result = self.run_app(*args, path=missing)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Cannot open LED interface", result.stderr)

    def test_self_test_finishes_off(self):
        result = self.run_app("self-test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("LED output sequence completed", result.stdout)
        self.assertEqual(self.led.read_text(encoding="ascii"), "0\n")

    def test_self_test_missing_interface(self):
        result = self.run_app("self-test", path=Path(self.temp.name) / "missing" / "brightness")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot open LED interface", result.stderr)
