import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "__init__.py"
EXTENSION = ROOT / "extension" / "fablize"


class FablizeHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "FABLIZE_DATA": self.temp.name,
        })
        self.env.start()
        for name in list(sys.modules):
            if name == "fablize_hooks_test" or name.startswith("fablize_hooks_test."):
                del sys.modules[name]
        spec = importlib.util.spec_from_file_location("fablize_hooks_test", PLUGIN)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        self.plugin = module
        self.hooks = sys.modules["fablize_hooks_test.plugin.fablize"]
        self.ledger = sys.modules["fablize_hooks_test.extension.fablize.scripts.gate.ledger"]

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def test_prompt_classifies_and_injects_context(self):
        result = self.hooks.pre_llm_call(
            session_id="deep-task",
            user_message="Deploy a complex database migration",
        )
        self.assertIn("task mode: deep", result["context"])
        self.assertIn("Risk flags", result["context"])

    def test_post_tool_evidence_satisfies_verify_gate(self):
        self.hooks.pre_llm_call(session_id="verified", user_message="Deploy a complex feature")
        self.hooks.post_tool_call(
            tool_name="write_file", args={"path": "src/app.py"}, result="{}", session_id="verified"
        )
        self.hooks.post_tool_call(
            tool_name="terminal", args={"command": "pytest"},
            result=json.dumps({"exit_code": 0, "stdout": "1 passed"}), session_id="verified"
        )
        self.assertIsNone(self.hooks.pre_verify(session_id="verified"))

    def test_deep_change_without_verification_gets_bounded_gate(self):
        self.hooks.pre_llm_call(session_id="unverified", user_message="Deploy a complex feature")
        self.hooks.post_tool_call(
            tool_name="write_file", args={"path": "src/app.py"}, result="{}", session_id="unverified"
        )
        self.assertEqual(self.hooks.pre_verify(session_id="unverified")["action"], "continue")
        self.assertEqual(self.hooks.pre_verify(session_id="unverified")["action"], "continue")
        self.assertIsNone(self.hooks.pre_verify(session_id="unverified"))


    def test_root_registers_skill_and_native_hooks(self):
        hooks, skills = {}, {}
        class Context:
            def register_hook(self, name, callback):
                hooks[name] = callback
            def register_skill(self, name, path):
                skills[name] = path
        before = list(sys.path)
        self.plugin.register(Context())
        self.assertEqual(set(hooks), {"pre_llm_call", "post_tool_call", "pre_verify"})
        self.assertTrue(skills["fablize"].is_file())
        self.assertTrue((self.hooks.ROOT / "scripts/goals.py").is_file())
        self.assertEqual(sys.path, before)

    def test_verification_before_latest_edit_does_not_count(self):
        self.hooks.pre_llm_call(session_id="stale", user_message="Deploy complex feature")
        self.hooks.post_tool_call(tool_name="terminal", args={"command": "pytest"},
            result={"exit_code": 0}, session_id="stale")
        self.hooks.post_tool_call(tool_name="patch", args={"path": "app.py"},
            result={}, session_id="stale")
        self.assertEqual(self.hooks.pre_verify(session_id="stale")["action"], "continue")

    def test_pending_or_contradictory_terminal_result_is_not_success(self):
        for name, result in (("pending", {"exit_code": None, "output": "tests passed", "status": "running"}),
                             ("failed", {"exit_code": 1, "success": True})):
            with self.subTest(name=name):
                self.hooks.pre_llm_call(session_id=name, user_message="Deploy complex feature")
                self.hooks.post_tool_call(tool_name="patch", args={"path": "app.py"}, result={}, session_id=name)
                self.hooks.post_tool_call(tool_name="terminal", args={"command": "pytest"}, result=result, session_id=name)
                self.assertEqual(self.hooks.pre_verify(session_id=name)["action"], "continue")

    def test_quick_normal_docs_and_no_edit_turns_do_not_block(self):
        for name, prompt, path in (("quick", "brief explanation", "app.py"),
                ("normal", "implement feature", "app.py"),
                ("docs", "deep documentation review", "README.md"),
                ("no-edits", "deep security audit", None)):
            with self.subTest(name=name):
                self.hooks.pre_llm_call(session_id=name, user_message=prompt)
                if path:
                    self.hooks.post_tool_call(tool_name="write_file", args={"path": path}, result={}, session_id=name)
                self.assertIsNone(self.hooks.pre_verify(session_id=name))

    def test_profile_scoped_default_data_directory(self):
        from types import SimpleNamespace
        with patch.dict(os.environ):
            os.environ.pop("FABLIZE_DATA", None)
            os.environ["HERMES_HOME"] = self.temp.name
            with patch.dict(sys.modules, {"hermes_constants": SimpleNamespace(get_hermes_home=lambda: self.temp.name)}):
                self.assertEqual(self.ledger.data_root(), Path(self.temp.name).resolve() / "plugin-data/fablize")

    def test_concurrent_updates_do_not_lose_records(self):
        from concurrent.futures import ThreadPoolExecutor
        identity = {"session_id": "parallel", "cwd": str(ROOT)}
        def append(index):
            self.ledger.update_ledger(identity, lambda state: state["failures"].append({"summary": str(index)}))
        with ThreadPoolExecutor(max_workers=8) as workers:
            list(workers.map(append, range(20)))
        result = self.ledger.load_ledger(identity)
        self.assertEqual(len(result["failures"]), 20)

if __name__ == "__main__":
    unittest.main()
