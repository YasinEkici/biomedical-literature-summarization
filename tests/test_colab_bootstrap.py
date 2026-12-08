"""Offline regression checks for the Colab runner; no real secrets or experiments."""

import ast
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = json.loads((ROOT / "notebooks/000_colab_bootstrap.ipynb").read_text(encoding="utf-8"))
CELLS = {cell["id"]: "".join(cell["source"]) for cell in NOTEBOOK["cells"]}
SHA = "f" * 40
FAKE_TOKEN = "LOCAL_TEST_ONLY_NOT_A_REAL_TOKEN"


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        cache = ROOT / ".cache"
        cache.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="bootstrap-test-", dir=cache)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "project"
        self.ns = {}
        self.calls = []
        self.fail_fetch = False
        self.corrupt_template = False
        self.corrupt_lock = False
        self.drive_parent = self.root / "drive/MyDrive/approved"
        self.drive_parent.mkdir(parents=True)
        self.fake_colab = types.ModuleType("google.colab")
        self.fake_colab.drive = types.SimpleNamespace(mount=lambda _: None)
        self.fake_colab.userdata = types.SimpleNamespace(
            get=lambda _: FAKE_TOKEN, SecretNotFoundError=KeyError,
            NotebookAccessError=PermissionError, TimeoutException=TimeoutError,
        )
        google = types.ModuleType("google")
        google.colab = self.fake_colab
        self.addCleanup(patch.stopall)
        patch.dict(sys.modules, {"google": google, "google.colab": self.fake_colab}).start()
        patch.dict(os.environ, {"COLAB_TPU_ADDR": ""}).start()
        patch("platform.system", return_value="Linux").start()
        patch("shutil.which", return_value=None).start()
        patch("subprocess.run", side_effect=self.fake_run).start()
        self.execute("settings")
        self.ns["SETTINGS"].update(commit=SHA, repo_directory=str(self.repo),
                                   drive_parent=str(self.drive_parent), download_report=False)
        self.execute("preflight", content_root=self.root)

    def execute(self, key, content_root=None):
        tree = ast.parse(CELLS[key])
        if content_root is not None:
            for node in tree.body:
                if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                    if node.targets[0].id == "CONTENT_ROOT":
                        node.value = ast.Call(func=ast.Name(id="Path", ctx=ast.Load()),
                                              args=[ast.Constant(str(content_root))], keywords=[])
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(ast.fix_missing_locations(tree), f"<notebook-{key}>", "exec"), self.ns)

    def fake_run(self, command, **kwargs):
        self.calls.append((command, kwargs))
        env = kwargs.get("env", {})
        if command[0] == "git":
            op = command[1]
            if op == "--version":
                output = "git version test"
            elif op == "clone":
                candidate = Path(command[-1])
                candidate.mkdir()
                (candidate / ".git").mkdir()
                for name in ("notebooks/000_colab_bootstrap.ipynb", "pyproject.toml", "uv.lock"):
                    target = candidate / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT / name, target)
                if self.corrupt_template:
                    nb = copy.deepcopy(NOTEBOOK)
                    nb["cells"][0]["source"].append("changed template\n")
                    (candidate / "notebooks/000_colab_bootstrap.ipynb").write_text(json.dumps(nb))
                output = ""
            elif op == "fetch" and self.fail_fetch:
                return subprocess.CompletedProcess(command, 128, "", "remote: denied " + FAKE_TOKEN)
            elif op == "rev-parse":
                output = SHA
            elif op == "remote":
                output = self.ns["REPO_URL"]
            else:
                output = ""
            return subprocess.CompletedProcess(command, 0, output, "")
        self.assertNotIn(FAKE_TOKEN, json.dumps(env))
        if "pip" in command:
            output = ""
        elif "uv" in command:
            op = command[3]
            if op == "--version":
                output = "uv 0.11.8 (test)"
            elif op == "sync":
                if self.corrupt_lock:
                    (self.repo / "uv.lock").write_text("modified lock\n")
                output = ""
            elif op == "run":
                output = json.dumps({"status": "passed", "project_environment": True, "python": "3.13"})
            else:
                output = ""
        else:
            self.fail(f"Unexpected subprocess: {command}")
        return subprocess.CompletedProcess(command, 0, output, "")

    def test_template_fingerprint_and_output_free_notebook(self):
        self.assertEqual(self.ns["template_fingerprint"](NOTEBOOK), self.ns["BOOTSTRAP_FINGERPRINT"])
        changed_settings = copy.deepcopy(NOTEBOOK)
        next(c for c in changed_settings["cells"] if c["id"] == "settings")["source"] = ["COMMIT = 'user input'\n"]
        self.assertEqual(self.ns["template_fingerprint"](changed_settings), self.ns["BOOTSTRAP_FINGERPRINT"])
        for cell in NOTEBOOK["cells"]:
            if cell["cell_type"] == "code":
                ast.parse("".join(cell["source"]))
                self.assertIsNone(cell["execution_count"])
                self.assertEqual(cell["outputs"], [])

    def test_happy_path_and_repeat_setup_invalidate_drive(self):
        self.execute("setup")
        self.ns["SETTINGS"]["check_drive"] = True
        self.execute("drive")
        self.execute("summary")
        self.assertTrue(self.ns["report"]["s4_technical_checks_complete"])
        self.assertNotIn(FAKE_TOKEN, json.dumps(self.ns["report"]))
        self.assertEqual(self.ns["git_env"], {})
        self.assertEqual(list(self.drive_parent.iterdir()), [])
        self.execute("setup")
        self.execute("summary")
        self.assertFalse(self.ns["report"]["s4_technical_checks_complete"])

    def test_skipped_drive_never_completes_s4(self):
        self.execute("setup")
        self.execute("drive")
        self.execute("summary")
        self.assertEqual(self.ns["report"]["stages"]["drive"]["status"], "not_run")
        self.assertFalse(self.ns["report"]["s4_technical_checks_complete"])

    def test_downloadable_receipt_is_outside_checkout_and_has_no_secret(self):
        self.execute("setup")
        self.execute("drive")
        downloads = []
        self.fake_colab.files = types.SimpleNamespace(download=downloads.append)
        self.ns["SETTINGS"]["download_report"] = True
        named_file = tempfile.NamedTemporaryFile
        with patch("tempfile.NamedTemporaryFile", side_effect=lambda **kw: named_file(**{**kw, "dir": self.root})):
            self.execute("summary")
        self.assertEqual(len(downloads), 1)
        receipt = Path(downloads[0])
        self.assertFalse(receipt.is_relative_to(self.repo))
        text = receipt.read_text(encoding="utf-8")
        self.assertNotIn(FAKE_TOKEN, text)
        self.assertFalse(json.loads(text)["s4_technical_checks_complete"])

    def test_fetch_failure_redacts_token_and_cleans_own_temporary_area(self):
        self.fail_fetch = True
        with self.assertRaises(RuntimeError) as caught:
            self.execute("setup")
        self.assertIn("[REDACTED]", str(caught.exception))
        self.assertNotIn(FAKE_TOKEN, str(caught.exception))
        self.assertFalse(self.repo.exists())
        self.assertEqual(list(self.root.glob("biomedical-clone-*")), [])
        self.assertEqual(self.ns["git_env"], {})

    def test_existing_user_directory_is_preserved(self):
        self.repo.mkdir()
        sentinel = self.repo / "user.txt"
        sentinel.write_text("preserve me")
        with self.assertRaises(RuntimeError):
            self.execute("setup")
        self.assertEqual(sentinel.read_text(), "preserve me")

    def test_runner_mismatch_stops_before_package_installation(self):
        self.corrupt_template = True
        with self.assertRaises(RuntimeError):
            self.execute("setup")
        self.assertFalse(any(command[0] != "git" for command, _ in self.calls))

    def test_lock_mutation_fails_setup(self):
        self.corrupt_lock = True
        with self.assertRaises(RuntimeError):
            self.execute("setup")
        self.assertEqual(self.ns["BOOTSTRAP_STATE"]["stages"]["setup"]["status"], "failed")

    def test_network_timeout_has_a_safe_error(self):
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["git"], 10, stderr=FAKE_TOKEN)):
            with self.assertRaises(RuntimeError) as caught:
                self.ns["run"](["git", "fetch"], env={"BIOMED_GITHUB_TOKEN": FAKE_TOKEN}, timeout=10)
        self.assertNotIn(FAKE_TOKEN, str(caught.exception))

    def test_missing_secret_and_old_python_have_clear_errors(self):
        self.fake_colab.userdata.get = lambda _: (_ for _ in ()).throw(KeyError())
        with self.assertRaises(RuntimeError):
            self.ns["read_secret"]()
        with patch.object(sys, "version_info", (3, 10)):
            with self.assertRaisesRegex(RuntimeError, "Python 3.11"):
                self.execute("preflight")

    def test_out_of_scope_drive_path_is_rejected(self):
        self.execute("setup")
        self.ns["SETTINGS"].update(check_drive=True, drive_parent=str(self.root))
        with self.assertRaises(ValueError):
            self.execute("drive")
        self.assertEqual(self.ns["BOOTSTRAP_STATE"]["stages"]["drive"]["status"], "failed")


class GitProtectionTests(unittest.TestCase):
    def test_ignored_user_file_is_not_overwritten_by_checkout(self):
        executable = os.environ.get("BIOMED_TEST_GIT") or shutil.which("git")
        if not executable:
            self.skipTest("Git is unavailable; set BIOMED_TEST_GIT to its executable")
        cache = ROOT / ".cache"
        cache.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="git-protection-test-", dir=cache) as fixture:
            def git(*args, text=None, check=True):
                result = subprocess.run([executable, "-c", "core.excludesFile=", *args], cwd=fixture,
                                        input=text.encode() if text is not None else None,
                                        capture_output=True, timeout=20)
                result.stdout = result.stdout.decode()
                result.stderr = result.stderr.decode()
                if check and result.returncode:
                    self.fail(result.stderr)
                return result
            git("init", "-q")
            if git("config", "--get", "user.name", check=False).returncode or git("config", "--get", "user.email", check=False).returncode:
                self.skipTest("Fixture commits require an existing configured researcher identity")
            ignored = git("hash-object", "-w", "--stdin", text="protected.txt\n").stdout.strip()
            entry = f"100644 blob {ignored}\t.gitignore\n"
            before_tree = git("mktree", text=entry).stdout.strip()
            before = git("commit-tree", before_tree, "-m", "Create protection test fixture").stdout.strip()
            incoming = git("hash-object", "-w", "--stdin", text="incoming tracked file\n").stdout.strip()
            after_tree = git("mktree", text=entry + f"100644 blob {incoming}\tprotected.txt\n").stdout.strip()
            after = git("commit-tree", after_tree, "-p", before, "-m", "Add collision test fixture").stdout.strip()
            git("checkout", "--detach", before)
            sentinel = Path(fixture) / "protected.txt"
            sentinel.write_text("user-owned content")
            self.assertEqual(git("status", "--porcelain").stdout, "")
            result = git("checkout", "--no-overwrite-ignore", "--detach", after, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(sentinel.read_text(), "user-owned content")
            self.assertEqual(git("rev-parse", "HEAD").stdout.strip(), before)


if __name__ == "__main__":
    unittest.main()
