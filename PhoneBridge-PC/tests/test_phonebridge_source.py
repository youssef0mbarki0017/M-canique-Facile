import ast
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "phonebridge.py"


class PhoneBridgeSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SOURCE.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.text)
        cls.methods = {
            node.name: node for node in ast.walk(cls.tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }

    def test_source_parses(self):
        compile(self.tree, str(SOURCE), "exec")

    def test_core_actions_exist(self):
        for name in (
            "mirror", "mirror_settings", "record", "_launch_external",
            "diagnostics", "ask_ai", "connection_guide",
        ):
            self.assertIn(name, self.methods)

    def test_low_latency_profiles_are_configured(self):
        for option in ("--max-size", "--video-bit-rate", "--max-fps", "--video-codec"):
            self.assertIn(option, self.text)
        self.assertIn("'low_latency'", self.text)
        self.assertIn("'h264'", self.text)

    def test_long_running_scrcpy_uses_non_blocking_process(self):
        launch = self.methods["_launch_external"]
        calls = [
            node for node in ast.walk(launch)
            if isinstance(node, ast.Call)
        ]
        self.assertTrue(any(
            isinstance(call.func, ast.Attribute) and call.func.attr == "Popen"
            for call in calls
        ))
        for name in ("mirror", "record"):
            source = ast.get_source_segment(self.text, self.methods[name])
            self.assertIn("_launch_external", source)
            self.assertNotIn("self._tool(", source)


if __name__ == "__main__":
    unittest.main()
