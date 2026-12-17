"""Local, single-writer Markdown vault. All paths in notes are data, never file arguments."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import quote, unquote
import uuid

from notes import START, END, managed, parse_entry, parse_topic


CONFIG = ".knowledge/config.json"
HOME = "Home.md"
LINK = re.compile(r"\[[^\]\n]*\]\(([^)\n]+)\)")
PAGE = re.compile(r"(Maps|Sources)/([\w-][\w -]{0,79})\.md")


def choose_root(path):
    if path:
        root = Path(path).expanduser()
        if root.is_symlink():
            raise ValueError("请直接选择真实目录")
        return root.resolve()
    here = Path.cwd()
    candidates = [p for p in (here, *here.iterdir())
                  if not p.is_symlink() and p.is_dir() and not (p / ".knowledge").is_symlink()
                  and (p / CONFIG).is_file()]
    if len(candidates) != 1:
        raise ValueError("当前项目未找到唯一的库，请明确指定 --vault")
    return candidates[0]


def safe(root, rel):
    path = root
    for part in Path(rel).parts:
        if part == ".." or os.path.isabs(part):
            raise ValueError(f"路径越界 {rel}")
        path /= part
        if path.is_symlink():
            raise ValueError(f"库内路径不得为符号链接 {rel}")
    return path


def read(root, rel):
    path = safe(root, rel)
    if not path.is_file():
        raise ValueError(f"缺少普通文件 {rel}")
    return path.read_bytes().decode("utf-8")


def save(root, rel, text, expected=None):
    """Commit one complete file. New notes must never replace an occupied path."""
    path = safe(root, rel)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(text.encode("utf-8"))
        safe(root, rel)
        if expected is None:
            os.link(tmp, path)
        else:
            if not path.stat().st_mode & 0o222 or not os.access(path, os.W_OK):
                raise ValueError(f"{rel} 是只读文件")
            if read(root, rel) != expected:
                raise ValueError(f"{rel} 已被修改，停止覆盖")
            tmp.chmod(path.stat().st_mode & 0o777)
            os.replace(tmp, path)
        if read(root, rel) != text:
            raise ValueError(f"回读不一致 {rel}")
    finally:
        tmp.unlink(missing_ok=True)


def identity(root):
    config = json.loads(read(root, CONFIG))
    if not isinstance(config, dict) or config.get("schema_version") != 1:
        raise ValueError("无法识别库格式")
    return str(uuid.UUID(str(config.get("vault_id"))))


def initialize(root):
    if safe(root, CONFIG).exists():
        return {"status": "existing", "vault_id": identity(root)}
    names = [".knowledge", "Entries", "Knowledge", HOME]
    conflicts = [name for name in names if safe(root, name).exists()]
    if conflicts:
        raise ValueError("目录存在同名内容，请选择独立子目录 " + ", ".join(conflicts))
    root.mkdir(parents=True, exist_ok=True)
    config = {"schema_version": 1, "vault_id": str(uuid.uuid4())}
    home = f"# 个人知识库\n\n## 主题\n\n{START}\n{END}\n"
    created = []
    try:
        for name in names[:-1]:
            (root / name).mkdir()
            created.append(root / name)
        save(root, HOME, home)
        created.append(root / HOME)
        save(root, CONFIG, json.dumps(config, indent=2) + "\n")
    except (OSError, ValueError):
        for path in reversed(created):
            try:
                if path.name != HOME:
                    path.rmdir()  # Only directories created here and still empty.
                elif read(root, HOME) == home:
                    path.unlink()
            except (OSError, ValueError):
                pass
        raise
    return {"status": "initialized", "vault_id": identity(root)}


def link(label, path):
    if not label.strip() or any(c in label for c in "[]\r\n"):
        raise ValueError("链接文字不能为空或包含方括号、换行")
    return f"[{label}]({quote(path, safe='/.-_')})"


def references(body):
    return {unquote(s.split("#", 1)[0]) for s in LINK.findall(body)
            if not s.startswith(("https://", "http://", "#", "mailto:"))}


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unique_quote(raw, text):
    return 0 <= raw.find(text) == raw.rfind(text)


def catalog(topics):
    return "\n".join("- " + link(f"{key} · {n['title']}", n["path"])
                     for key, n in sorted(topics.items()))


def retarget_home(body, topics):
    """On explicit repair, retarget only links whose stable topic IDs match."""
    def fix(match):
        target, separator, fragment = match[1].partition("#")
        old = unquote(target)
        key = re.match(r"Knowledge/(K[0-9]{4,})-", old)
        if not key or key[1] not in topics or topics[key[1]]["path"] == old:
            return match[0]
        path = quote(topics[key[1]]["path"], safe="/.-_")
        return match[0][:match.start(1) - match.start()] + path + separator + fragment + ")"
    return LINK.sub(fix, body)


class Vault:
    def __init__(self, root):
        self.root = root
        self.id = identity(root)
        self.entries, self.topics, self.pages, self.texts, self.errors = {}, {}, {}, {}, []
        for folder, parser, notes in (("Entries", parse_entry, self.entries),
                                      ("Knowledge", parse_topic, self.topics)):
            try:
                paths = sorted(safe(root, folder).iterdir())
            except (ValueError, OSError) as exc:
                self.errors.append(str(exc))
                continue
            for path in paths:
                if path.suffix != ".md":
                    continue
                rel = f"{folder}/{path.name}"
                try:
                    text = read(root, rel)
                    note = parser(text)
                    key = note["id"]
                    if key in notes:
                        raise ValueError(f"编号重复 {key}")
                    self.texts[rel] = text
                    notes[key] = dict(note, path=rel, base=digest(text))
                except (ValueError, OSError) as exc:
                    self.errors.append(f"{rel} · {exc}")
        for folder in ("Maps", "Sources"):
            try:
                for path in safe(root, folder).glob("*.md"):
                    rel = f"{folder}/{path.name}"
                    if not PAGE.fullmatch(rel):
                        continue
                    text = read(root, rel)
                    if START in text or END in text:
                        self.pages[rel] = dict(path=rel, body=managed(text), base=digest(text))
                        self.texts[rel] = text
            except (ValueError, OSError) as exc:
                self.errors.append(f"{folder} · {exc}")
        try:
            self.home = read(root, HOME)
            managed(self.home)
        except (ValueError, OSError) as exc:
            self.errors.append(f"{HOME} · {exc}")

    def query(self, term):
        term = term.strip().casefold()
        def matches(items, keys):
            return [{k: v for k, v in n.items() if k in keys}
                    for n in items.values()
                    if term in self.texts[n["path"]].casefold() or term in n["path"].casefold()]

        result = dict(vault_id=self.id, issues=self.errors,
                      pages=matches(self.pages, ("path", "base")),
                      topics=matches(self.topics, ("id", "title", "path", "aliases", "base")),
                      entries=matches(self.entries, ("id", "title", "path", "author", "capture",
                                                     "topics", "revises", "created_at")))
        key = term.upper()
        for path, page in self.pages.items():
            if path.casefold() == term:
                result["note"] = page
        note = self.entries.get(key) or self.topics.get(key)
        if note:
            result["note"] = note
            result["related_entries"] = [i for i, e in self.entries.items()
                                         if e.get("revises") == key or key in e["topics"]]
        return result

    def check(self):
        issues = self.errors.copy()
        home = references(managed(self.home)) if hasattr(self, "home") and not self.errors else None
        topic_paths = {t["path"] for t in self.topics.values()}
        if home is not None:
            for path in sorted(home ^ topic_paths):
                issues.append(f"首页链接缺失或失效 {path}")
        targets = {Path(p).name for p in topic_paths} | {"../" + e["path"] for e in self.entries.values()}
        page_targets = {"../" + n["path"] for n in (*self.topics.values(), *self.entries.values())}
        for path, page in self.pages.items():
            for missing in sorted(references(page["body"]) - page_targets):
                issues.append(f"{path} 断链 {missing}")
        refs = {}
        for key, note in self.topics.items():
            refs[key] = references(note["body"])
            for missing in sorted(refs[key] - targets):
                issues.append(f"{key} 断链 {missing}")
            if not any(p.startswith("../Entries/") and p in targets for p in refs[key]):
                issues.append(f"{key} 缺少有效记录来源")
        seen = {}
        for key, e in self.entries.items():
            signature = (e["author"], e["raw"], e.get("source"), tuple(sorted(e["topics"])))
            if signature in seen:
                issues.append(f"{key} 与 {seen[signature]} 可能重复")
            seen[signature] = key
            for topic in e["topics"]:
                if topic not in refs:
                    issues.append(f"{key} 缺少主题 {topic}")
                elif "../" + e["path"] not in refs[topic]:
                    issues.append(f"{topic} 尚未关联 {key}")
            if "revises" in e:
                old = self.entries.get(e["revises"])
                if not old or not unique_quote(old["raw"], e["target_quote"]):
                    issues.append(f"{key} 修订目标缺失或不唯一")
        return dict(vault_id=self.id, issues=issues, entries=len(self.entries), topics=len(self.topics))
