"""Exercise the public CLI with the three fictitious captures in DESIGN.md."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote


CLI = Path(__file__).resolve().parents[1] / "skills/knowledge/scripts/knowledge.py"


class KnowledgeFlow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.vault = self.root / "私人 知识库"
        self.vault.mkdir()
        self.vault_id = self.run_cli("init")["vault_id"]

    def run_cli(self, *args, plan=None):
        result = subprocess.run(
            [sys.executable, "-B", CLI, "--vault", self.vault, *args],
            input=json.dumps(plan, ensure_ascii=False) if plan else "",
            cwd=self.root, encoding="utf-8", capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def snapshot(self):
        return {p: (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.vault.rglob("*") if p.is_file()}

    def test_direction_probe(self):
        selected = self.root / "选区.txt"
        common = dict(vault_id=self.vault_id, author="self", raw_file=str(selected))
        guess = "我猜策略转弯时也用到了这个信号。"
        original = "我试了个方向探针，能从隐藏层读出左右。" + guess
        selected.write_text(original, encoding="utf-8")
        first = dict(common, title="探针读出了左右", summary="我能读出左右。" + guess,
                     topics=[dict(new="方向探针", title="能读出方向，策略就用了吗？",
                                  aliases=["方向可解码性"], body="我读出了左右。" + guess + " [[entry]]")])
        receipt = self.run_cli("add", plan=first)
        self.assertEqual((receipt["status"], receipt["entry_id"]), ("saved", "E0001"))
        before = self.snapshot()
        retry = self.run_cli("add", plan=first)
        self.assertEqual((retry["status"], retry["entry_id"]), ("duplicate", "E0001"))
        self.assertEqual(self.snapshot(), before)

        probe = self.vault / "Knowledge/K0001-方向探针.md"
        margin = "用户手记：下次组会讲这个例子。\n"
        with probe.open("a", encoding="utf-8") as f:
            f.write(margin)

        def existing(body):
            topics = self.run_cli("query", "方向可解码性")["topics"]
            base = next(t["base"] for t in topics if t["id"] == "K0001")
            return dict(id="K0001", base=base, body=body)

        selected.write_text(
            "假设第一维存方向，策略只看第二维，探针照样能从第一维读出方向。那我之前的猜法还站得住吗？",
            encoding="utf-8",
        )
        second = dict(common, title="假想反例", summary="我开始怀疑之前的猜测。", topics=[
            existing("我能读出左右，但猜测待辨析。[[E0001]]\n\n[[T2|下游读出]] 可以看不同维度。[[entry]]"),
            dict(new="下游读出", title="下游读出", body="策略可以看其他维度。[[entry]] 这会影响 [[T1|方向探针]] 的解释。"),
        ])
        self.assertEqual(self.run_cli("add", plan=second)["entry_id"], "E0002")
        readout = self.vault / "Knowledge/K0002-下游读出.md"
        self.assertIn(readout.name, unquote(probe.read_text(encoding="utf-8")))
        self.assertIn(probe.name, unquote(readout.read_text(encoding="utf-8")))
        before_revision = self.snapshot()

        selected.write_text(
            "我收回策略大概用了方向这个猜测。探针能读出左右这个观察保留。策略到底用没用，我还不知道。",
            encoding="utf-8",
        )
        current = "我能读出左右。[[E0001]] 策略有没有用，我还不知道。[[entry]]"
        revision = dict(common, title="撤回猜测", summary="我保留观察，撤回猜测。",
                        revises="E0001", target_quote=guess, topics=[
                            existing(current + "\n\n[[K0002|下游读出]] 的反例引发疑问。[[E0002]]")])
        self.assertEqual(self.run_cli("update", plan=revision)["entry_id"], "E0003")
        final = self.snapshot()
        for path in [readout, self.vault / "Entries/E0001.md", self.vault / "Entries/E0002.md"]:
            self.assertEqual(final[path], before_revision[path])
        self.assertTrue(probe.read_text(encoding="utf-8").endswith(margin))

        catalog = self.run_cli("query")
        self.assertEqual((len(catalog["entries"]), len(catalog["topics"])), (3, 2))
        first_note = self.run_cli("query", "E0001")["note"]
        self.assertEqual(first_note["raw"], original)
        self.assertEqual(first_note["capture"], "direct")
        self.assertEqual(first_note["summary"], first["summary"])
        self.assertEqual(self.run_cli("query", "E0002")["note"]["topics"], ["K0001", "K0002"])
        last_note = self.run_cli("query", "E0003")["note"]
        self.assertEqual((last_note["revises"], last_note["target_quote"]), ("E0001", guess))
        body = self.run_cli("query", "K0001")["note"]["body"]
        self.assertIn("我还不知道", body)
        self.assertNotIn(guess, body)
        for entry in ("E0001", "E0002", "E0003"):
            self.assertIn(f"../Entries/{entry}.md", body)
        self.assertEqual(self.run_cli("check")["issues"], [])
        self.assertEqual(self.snapshot(), final)
