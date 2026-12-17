"""Run each CLI operation in a fresh process with an isolated user profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "skills/knowledge/scripts/knowledge.py"


class VaultBinding(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.a, self.b = self.root / "项目 A", self.root / "项目 B"
        home, config = self.root / "home", self.root / "settings"
        for path in (self.a, self.b, home):
            path.mkdir()
        self.env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(config))
        self.binding = config / "knowledge-skill/config.json"
        self.shared = self.root / "共享 知识库"
        self.vid = self.cli(self.a, "--vault", self.shared, "init")["vault_id"]
        self.assertFalse(self.binding.exists())

    def cli(self, cwd, *args, plan=None, fail=False):
        proc = subprocess.run(
            [sys.executable, "-B", CLI, *args], cwd=cwd, env=self.env,
            input=json.dumps(plan) if plan else "", encoding="utf-8",
            capture_output=True, timeout=10,
        )
        self.assertEqual(proc.returncode != 0, fail, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def snapshot(self):
        return {p: (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob("*") if p.is_file()}

    def test_capture_in_a_revise_in_b_read_back_in_a(self):
        self.cli(self.a, "--vault", self.shared, "bind")
        settings = json.loads(self.binding.read_text(encoding="utf-8"))
        self.assertEqual(settings["default_vault"], str(self.shared))
        self.assertEqual(settings["vault_id"], self.vid)
        guess = "我猜只要多训练几轮，验证集表现就会更好。"
        record = dict(vault_id=self.vid, author="self", title="训练轮数", raw=guess,
                      summary="我猜增加轮数能改善验证结果。",
                      topics=[dict(new="训练轮数", title="轮数越多越好吗？", body=guess + " [[entry]]")])
        self.assertEqual(self.cli(self.a, "add", plan=record)["entry_id"], "E0001")
        topic = self.shared / "Knowledge/K0001-训练轮数.md"
        with topic.open("a", encoding="utf-8") as f:
            f.write("我的手记：对照学习率。\n")
        self.assertEqual(self.cli(self.b, "query", "E0001")["note"]["raw"], guess)
        base = self.cli(self.b, "query", "K0001")["note"]["base"]
        correction = dict(vault_id=self.vid, author="self", title="修正猜测",
                          raw="我撤回这个猜测，还没有测过。", summary="效果尚未验证。",
                          revises="E0001", target_quote=guess,
                          topics=[dict(id="K0001", base=base, body="原猜测 [[E0001]] 已撤回，效果未知 [[entry]]")])
        self.assertEqual(self.cli(self.b, "update", plan=correction)["entry_id"], "E0002")
        before = self.snapshot()
        self.assertIn("效果未知", self.cli(self.a, "query", "K0001")["note"]["body"])
        self.assertEqual(self.cli(self.a, "query", "E0001")["note"]["raw"], guess)
        self.assertEqual(self.cli(self.b, "check")["issues"], [])
        self.assertEqual(before, self.snapshot())
        self.assertTrue(topic.read_text(encoding="utf-8").endswith("我的手记：对照学习率。\n"))
        self.assertFalse(any(self.a.iterdir()) or any(self.b.iterdir()))

    def test_override_does_not_rebind_and_unbind_preserves_vaults(self):
        local = self.b / "独立库"
        local_id = self.cli(self.b, "--vault", local, "init")["vault_id"]
        self.cli(self.a, "--vault", self.shared, "bind")
        before = self.snapshot()
        for args, scope, path, vid in [((), "global", self.shared, self.vid),
                                       (("--vault", local), "explicit", local, local_id)]:
            result = self.cli(self.b, *args, "status")
            self.assertEqual((result["scope"], result["path"], result["vault_id"]),
                             (scope, str(path), vid))
        self.assertEqual(self.cli(self.b, "query")["vault_id"], self.vid)
        self.assertEqual(before, self.snapshot())
        self.cli(self.a, "unbind")
        self.assertEqual(self.cli(self.b, "query")["vault_id"], local_id)
        self.cli(self.a, "query", fail=True)
        before.pop(self.binding)
        self.assertEqual(before, self.snapshot())

    def test_missing_or_replaced_default_never_silently_redirects(self):
        local = self.b / "独立库"
        local_id = self.cli(self.b, "--vault", local, "init")["vault_id"]
        self.cli(self.a, "--vault", self.shared, "bind")
        self.shared.rename(self.root / "已移动")

        def assert_blocked(other_id):
            before = self.snapshot()
            self.cli(self.b, "query", fail=True)
            plan = dict(vault_id=other_id, author="self", raw_only=True, title="误写", raw="不能写入")
            self.cli(self.b, "add", fail=True, plan=plan)
            self.assertEqual(self.cli(self.b, "--vault", local, "query")["vault_id"], local_id)
            self.assertEqual(before, self.snapshot())

        assert_blocked(local_id)
        replacement_id = self.cli(self.a, "--vault", self.shared, "init")["vault_id"]
        self.assertNotEqual(replacement_id, self.vid)
        assert_blocked(replacement_id)

    def test_bind_requires_initialized_vault_and_honors_home_fallback(self):
        del self.env["XDG_CONFIG_HOME"]
        before = self.snapshot()
        self.cli(self.a, "--vault", self.b, "bind", fail=True)
        self.assertEqual(before, self.snapshot())
        self.cli(self.a, "--vault", self.shared, "bind")
        self.assertTrue((Path(self.env["HOME"]) / ".config/knowledge-skill/config.json").is_file())
        self.assertEqual(self.cli(self.b, "query")["vault_id"], self.vid)

    def test_rebind_is_explicit_and_old_plan_cannot_follow_it(self):
        local = self.b / "独立库"
        local_id = self.cli(self.b, "--vault", local, "init")["vault_id"]
        self.cli(self.a, "--vault", self.shared, "bind")
        before = self.snapshot()
        self.cli(self.b, "--vault", self.shared, "bind")
        self.cli(self.a, "bind", fail=True)
        self.cli(self.a, "--vault", self.shared, "--vault", local, "bind", fail=True)
        self.cli(self.a, "--vault", local, "unbind", fail=True)
        self.assertEqual(before, self.snapshot())
        self.cli(self.b, "--vault", local, "bind")
        self.assertEqual(self.cli(self.a, "status")["vault_id"], local_id)
        before = self.snapshot()
        plan = dict(vault_id=self.vid, author="self", raw_only=True, title="旧计划", raw="不能写入")
        self.cli(self.a, "add", plan=plan, fail=True)
        self.assertEqual(before, self.snapshot())

    def test_bad_settings_never_redirect_or_overwrite(self):
        self.cli(self.b, "--vault", self.b / "本地库", "init")
        self.cli(self.a, "--vault", self.shared, "bind")
        self.binding.write_text('{"default_vault":"."}', encoding="utf-8")
        before = self.snapshot()
        self.cli(self.b, "status", fail=True)
        self.cli(self.b, "--vault", self.shared, "bind", fail=True)
        self.cli(self.b, "unbind", fail=True)
        self.assertEqual(before, self.snapshot())
        saved = self.binding.rename(self.root / "saved")
        self.binding.symlink_to(saved)
        self.cli(self.b, "query", fail=True)
        self.cli(self.b, "unbind", fail=True)
        self.assertTrue(self.binding.is_symlink())
        broken = self.root / "broken"
        broken.symlink_to(self.root / "offline", target_is_directory=True)
        for base in ("relative", str(broken)):
            self.env["XDG_CONFIG_HOME"] = base
            self.cli(self.b, "query", fail=True)
            self.assertEqual(self.cli(self.b, "--vault", self.shared, "status")["vault_id"], self.vid)
