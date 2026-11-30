import ast
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "phonebridge.py"


class PhoneBridgeSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SOURCE.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.text)

    def test_source_parses(self):
        compile(self.tree, str(SOURCE), "exec")

    def test_usb_mirroring_actions_exist(self):
        methods = {
            node.name for node in ast.walk(self.tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertIn("mirror", methods)
        self.assertIn("mirror_settings", methods)

    def test_low_latency_profiles_are_configured(self):
        for option in ("--max-size", "--video-bit-rate", "--max-fps", "--video-codec"):
            self.assertIn(option, self.text)
        self.assertIn("'low_latency'", self.text)
        self.assertIn("'h264'", self.text)


if __name__ == "__main__":
    unittest.main()
