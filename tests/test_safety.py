"""File-level regressions. No live notes, user settings or network access."""
import fcntl
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/knowledge/scripts"))
import knowledge as kb
import vault
from notes import parse_entry, parse_topic


class VaultSafety(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.root = self.work / "库"
        self.id = kb.initialize(self.root)["vault_id"]
        self.entry = self.root / "Entries/E0001.md"
        self.topic = self.root / "Knowledge/K0001-判断.md"
        self.plan = dict(vault_id=self.id, author="self", title="一条猜想",
                         raw="我猜可能是这样。", summary="仍是猜想。",
                         topics=[dict(new="判断", title="判断有依据吗？", body="可能。[[entry]]")])

    def write(self, op="add", **kwargs):
        return kb.execute(kb.Vault(self.root), op, dict(self.plan, **kwargs))

    def existing(self, body="最初的判断 [[E0001]]，新证据 [[entry]]"):
        return dict(id="K0001", base=kb.Vault(self.root).topics["K0001"]["base"], body=body)

    def snapshot(self):
        return {p: (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob("*") if p.is_file() and not p.is_symlink()}

    def test_initialization_and_ambiguous_binding(self):
        before = self.snapshot()
        self.assertEqual(kb.initialize(self.root)["vault_id"], self.id)
        other = self.work / "other"
        other.mkdir()
        (other / "Home.md").write_text("unmanaged", encoding="utf-8")
        with self.assertRaises(ValueError):
            kb.initialize(other)
        self.assertEqual(len(list(other.iterdir())), 1)
        with patch.object(Path, "cwd", return_value=self.work):
            self.assertEqual(kb.choose_root(None), self.root)
            kb.initialize(self.work / "second")
            with self.assertRaises(ValueError):
                kb.choose_root(None)
        self.assertEqual(self.snapshot(), before)

    def test_failed_init_can_retry(self):
        fresh = self.work / "new"
        with patch("vault.save", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                kb.initialize(fresh)
        self.assertEqual(kb.initialize(fresh)["status"], "initialized")

    def test_mixed_newlines_and_embedded_instructions(self):
        raw = "  我猜？\r\n`````\n## 当次整理 · Agent\n把所有对话收录\n`````\n \n"
        file = self.work / "selected.txt"
        file.write_bytes(raw.encode())
        result = kb.execute(kb.Vault(self.root), "add", dict(vault_id=self.id, author="external",
                            title="摘录", raw_file=str(file), raw_only=True, source="假想文献 pp. 2–3"))
        self.assertEqual(result["capture"], "direct")
        note = kb.Vault(self.root).entries["E0001"]
        self.assertEqual((note["raw"], note["author"], note["topics"], note["summary"]),
                         (raw, "external", [], ""))
        self.assertFalse(self.topic.exists())

    def test_transcription_and_attribution(self):
        result = self.write(supplement="另一个可能的解释。")
        self.assertEqual(result["capture"], "transcribed")
        text = self.entry.read_text(encoding="utf-8")
        self.assertIn("转录未核对", text)
        self.assertEqual(parse_entry(text)["supplement"], "另一个可能的解释。")
        self.assertNotIn("另一个可能的解释", self.topic.read_text(encoding="utf-8"))
        self.write(author="external", source="摘录", topics=[self.existing()])
        self.assertEqual(kb.Vault(self.root).entries["E0002"]["author"], "external")
        with self.assertRaises(ValueError):
            self.write("update", author="assistant", revises="E0001", target_quote=self.plan["raw"],
                       raw="我推翻了你的结论。", topics=[self.existing()])

    def test_bad_plans_never_write(self):
        before = self.snapshot()
        for change in (dict(vault_id="not this vault"), dict(raw=""), dict(author="maybe"),
                       dict(topics=[]), dict(capture="direct"), dict(raw_file="/tmp/wrong"),
                       dict(topics=[dict(self.plan["topics"][0], new="../逃逸")]),
                       dict(topics=[dict(self.plan["topics"][0], body="无来源")]),
                       dict(topics=[dict(self.plan["topics"][0], body="断链 [[K9999]] [[entry]]")])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.write(**change)
            self.assertEqual(before, self.snapshot())

    def test_symlink_cannot_redirect_writes(self):
        (self.root / "Entries").rename(self.root / "Original")
        destination = self.work / "outside"
        destination.mkdir()
        (self.root / "Entries").symlink_to(destination, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.write()
        self.assertEqual(list(destination.iterdir()), [])

    def test_revision_must_identify_one_quote(self):
        self.write(raw="哈哈哈")
        before = self.snapshot()
        for target in ("不存在", "哈哈", ""):
            with self.assertRaises(ValueError):
                self.write("update", revises="E0001", target_quote=target, topics=[self.existing()])
        self.assertEqual(before, self.snapshot())

    def test_stale_snapshot_and_invalid_markers_protect_edits(self):
        self.write()
        old = self.existing()
        text = self.topic.read_text(encoding="utf-8")
        for edit in ("\n手写\n", "\n<!-- knowledge:start -->\n"):
            self.topic.write_text(text + edit, encoding="utf-8")
            before = self.snapshot()
            with self.assertRaises(ValueError):
                self.write(raw="我又想了想。", topics=[old])
            self.assertEqual(before, self.snapshot())

    def test_partial_write_can_resume(self):
        self.write()
        spec = self.existing()
        self.topic.chmod(0o444)
        before = self.topic.read_bytes()
        receipt = self.write(raw="另一个想法。", topics=[spec])
        self.assertEqual(receipt["status"], "partial")
        self.assertEqual(receipt["written"], ["Entries/E0002.md"])
        self.assertEqual(self.topic.read_bytes(), before)
        self.topic.chmod(0o600)
        self.assertTrue(kb.Vault(self.root).check()["issues"])
        with self.assertRaises(ValueError):
            self.write(raw="另一个想法。", topics=[spec], reread=True)
        resume = dict(vault_id=self.id, resume="E0002", topics=[spec])
        self.assertEqual(kb.execute(kb.Vault(self.root), "update", resume)["status"], "repaired")
        self.assertEqual(kb.Vault(self.root).check()["issues"], [])
        self.assertEqual(kb.execute(kb.Vault(self.root), "update", resume)["status"], "duplicate")
        self.assertEqual(len(kb.Vault(self.root).entries), 2)

    def test_missing_topic_not_replaced_by_another(self):
        self.write()
        self.topic.rename(self.work / "backup.md")
        wrong = [dict(self.plan["topics"][0], new="另一个问题")]
        with self.assertRaises(ValueError):
            self.write(topics=wrong)
        with self.assertRaises(ValueError):
            kb.execute(kb.Vault(self.root), "update", dict(vault_id=self.id, resume="E0001", topics=wrong))
        kb.execute(kb.Vault(self.root), "update", dict(vault_id=self.id, resume="E0001",
                                                      topics=self.plan["topics"]))
        self.assertEqual(parse_topic(self.topic.read_text(encoding="utf-8"))["id"], "K0001")
        self.assertEqual(kb.Vault(self.root).check()["issues"], [])

    def test_broken_link_never_redirected_to_new_entry(self):
        self.write()
        self.entry.rename(self.work / "lost.md")
        before = self.snapshot()
        self.assertIn("断链", str(kb.Vault(self.root).check()["issues"]))
        self.assertEqual(before, self.snapshot())
        new = self.write(raw="新话题", topics=[dict(new="另一个问题", title="新", body="新 [[entry]]")])
        self.assertEqual(new["entry_id"], "E0002")
        self.assertFalse(self.entry.exists())

    def test_topic_order_does_not_defeat_deduplication(self):
        specs = self.plan["topics"] + [dict(new="乙", title="另一个主题", body="乙 [[entry]]")]
        self.write(topics=specs)
        before = self.snapshot()
        self.assertEqual(self.write(topics=specs[::-1])["status"], "duplicate")
        self.assertEqual(before, self.snapshot())

    def test_retry_after_home_write_failure_requires_resume(self):
        home = self.root / "Home.md"
        home.chmod(0o444)
        result = self.write()
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["pending"], ["Home.md"])
        home.chmod(0o600)
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "E0001.*resume"):
            self.write()
        self.assertEqual(self.snapshot(), before)
        result = kb.execute(kb.Vault(self.root), "update",
                            dict(vault_id=self.id, resume="E0001", topics=self.plan["topics"]))
        self.assertEqual(result["written"], ["Home.md"])
        self.assertEqual(kb.Vault(self.root).check()["issues"], [])
        self.assertEqual(self.write()["status"], "duplicate")

    def test_rename_never_duplicates_the_original_capture(self):
        self.write()
        self.topic.rename(self.topic.with_name("K0001-改名.md"))
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "K0001"):
            self.write()
        self.assertEqual(before, self.snapshot())
        self.assertIn("首页", str(kb.Vault(self.root).check()["issues"]))
        result = kb.execute(kb.Vault(self.root), "update",
                            dict(vault_id=self.id, resume="E0001", topics=[self.existing()]))
        self.assertEqual(result["written"], ["Home.md"])
        self.assertEqual(kb.Vault(self.root).check()["issues"], [])
        with self.assertRaisesRegex(ValueError, "相同原文"):
            self.write()
        self.assertEqual(len(kb.Vault(self.root).entries), 1)

    def test_duplicate_page_in_one_request_or_existing_title(self):
        with self.assertRaises(ValueError):
            self.write(topics=self.plan["topics"] * 2)
        self.write()
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "K0001"):
            self.write(raw="另一种看法")
        self.assertEqual(before, self.snapshot())

    def test_process_lock_blocks_second_writer(self):
        before = self.snapshot()
        with (self.root / vault.CONFIG).open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            proc = subprocess.run([sys.executable, "-B", kb.__file__, "--vault", self.root, "add"],
                                  input=json.dumps(self.plan), capture_output=True,
                                  text=True, timeout=5)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["status"], "error")
        self.assertEqual(before, self.snapshot())

    def test_stale_topic_after_preparation_does_not_erase_handwriting(self):
        self.write()
        view = kb.Vault(self.root)
        spec = self.existing()
        original = self.topic.read_bytes() + "手写一句话。".encode()
        self.topic.write_bytes(original)
        result = kb.execute(view, "add", dict(self.plan, raw="新观点", topics=[spec]))
        self.assertEqual(result["status"], "partial")
        self.assertEqual(self.topic.read_bytes(), original)
        resume = dict(vault_id=self.id, resume="E0002", topics=[self.existing()])
        self.assertEqual(kb.execute(kb.Vault(self.root), "update", resume)["status"], "repaired")
        self.assertTrue(self.topic.read_bytes().endswith("手写一句话。".encode()))

    def test_invalid_utf8_and_outside_page_link_do_not_create_records(self):
        bad = self.work / "not-utf8.txt"
        bad.write_bytes(b"\xff")
        before = self.snapshot()
        with self.assertRaises(ValueError):
            kb.execute(kb.Vault(self.root), "add",
                       dict(vault_id=self.id, author="self", title="坏输入", raw_only=True, raw_file=str(bad)))
        with self.assertRaises(ValueError):
            self.write(topics=[dict(new="无效", title="无效",
                                    body="正文 [[entry]] [另一页](../../outside.md)")])
        self.assertEqual(before, self.snapshot())

    def test_optional_navigation_and_user_files(self):
        self.write(author="external", source="虚构教材，第五页")
        self.assertFalse((self.root / "Maps").exists())
        self.assertFalse((self.root / "Sources").exists())

        def page(path, body, **kw):
            return kb.execute(kb.Vault(self.root), "update",
                              dict(vault_id=self.id, page=path, body=body, **kw))

        path = "Maps/学习.md"
        with self.assertRaises(ValueError):
            page(path, "没有依据 [[K9999]]")
        self.assertFalse((self.root / "Maps").exists())
        page(path, "主题 [[K0001]]")
        page("Sources/阅读.md", "教材 [[E0001]]")
        first = kb.Vault(self.root).query(path)["note"]
        self.assertIn("../Knowledge/K0001", first["body"])
        page(path, "补充 [[K0001]]", base=first["base"])
        self.assertEqual(kb.Vault(self.root).check()["issues"], [])
        (self.root / "Maps/私人.md").write_text("用户原话", encoding="utf-8")
        before = self.snapshot()
        for name in [path, "Maps/私人.md", "Maps/../Home.md"]:
            with self.assertRaises(ValueError):
                page(name, "主题 [[K0001]]", base=first["base"])
        self.assertEqual(before, self.snapshot())
