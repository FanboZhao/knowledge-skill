#!/usr/bin/env python3
"""Explicit local knowledge operations. See references/operations.md for the JSON format."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True

from binding import bind, locate, unbind
from notes import START, END, dump_entry, dump_topic, managed, parse_entry, parse_topic, replace_managed
from vault import (CONFIG, HOME, PAGE, Vault, catalog, choose_root, initialize, link, read,
                   references, retarget_home, safe, save, unique_quote)

FIELDS = {"vault_id", "title", "author", "source", "raw", "raw_file", "summary", "supplement",
          "topics", "raw_only", "reread", "revises", "target_quote"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def string(d, key):
    value = d.get(key)
    require(isinstance(value, str) and value.strip(), f"需要非空文本 {key}")
    return value


def next_id(prefix, keys):
    return f"{prefix}{max((int(k[1:]) for k in keys), default=0)+1:04d}"


def validate_request(v, op, data):
    require(not v.errors, "请先检查库结构 " + " / ".join(v.errors))
    require(isinstance(data, dict) and data.get("vault_id") == v.id, "目标库 ID 不匹配，请先 query")
    if "resume" in data:
        require(op == "update" and data.keys() <= {"vault_id", "resume", "topics"}, "修复只接受 resume 和 topics")
        require(string(data, "resume") in v.entries, "找不到待修复记录")
    else:
        require(not (data.keys() - FIELDS), "未知字段 " + ", ".join(sorted(data.keys() - FIELDS)))
        for flag in ("raw_only", "reread"):
            require(isinstance(data.get(flag, False), bool), f"{flag} 须为布尔值")
        require(("raw" in data) != ("raw_file" in data), "请只提供 raw 或 raw_file 之一")
        string(data, "title")
        string(data, "author")
        if op == "update":
            old = v.entries.get(string(data, "revises"))
            quote = string(data, "target_quote")
            require(old and unique_quote(old["raw"], quote), "修订原句必须在指定记录中唯一出现")
            require(data["author"] == "self", "本人更正必须来自本人的表达，外部观点请用 add 单列")
        else:
            require(not {"revises", "target_quote"} & data.keys(), "更正请使用 update")
    specs = data.get("topics", [])
    if data.get("raw_only"):
        require(op == "add" and specs == [] and not {"summary", "supplement"} & data.keys(),
                "仅保存原话时不接受整理或主题")
        return
    if "resume" not in data:
        string(data, "summary")
    require(isinstance(specs, list) and specs, "请提供主题，或明确使用 raw_only")
    for spec in specs:
        require(isinstance(spec, dict) and (("id" in spec) != ("new" in spec)), "主题需指定 id 或 new")
        string(spec, "body")
        if "id" in spec:
            require(spec.keys() <= {"id", "base", "body"}, "已有主题只接受 id、base 和 body")
            require(string(spec, "id") in v.topics, "找不到已有主题")
        else:
            require(spec.keys() <= {"new", "title", "aliases", "body"}, "新主题包含未知字段")
            slug = string(spec, "new")
            require(re.fullmatch(r"[\w -]{1,80}", slug) and slug == slug.strip(), "主题短名请用中英文、数字、空格、下划线或连字符")
            string(spec, "title")


def source(data):
    if "raw_file" not in data:
        return string(data, "raw"), "transcribed"
    path = Path(string(data, "raw_file")).expanduser()
    require(path.is_absolute() and not path.is_symlink() and path.is_file(), "raw_file 需指定绝对路径的普通文件")
    return path.read_bytes().decode("utf-8"), "direct"


def topic_identity(v, key):
    if key in v.topics:
        return v.topics[key]["path"]
    return next((p for p in references(managed(v.home)) if p.startswith(f"Knowledge/{key}-")), None)


def matches(v, spec, key):
    if "id" in spec:
        return spec["id"] == key
    return topic_identity(v, key) == f"Knowledge/{key}-{spec['new']}.md"


def same_topics(v, specs, keys):
    remaining = list(keys)
    for spec in specs:
        hit = next((k for k in remaining if matches(v, spec, k)), None)
        if not hit:
            return False
        remaining.remove(hit)
    return not remaining


def used_ids(v, prefix):
    # Broken links still reserve their IDs. Never let a missing note silently
    # point at a newly captured, unrelated thought.
    reserved = set(v.topics if prefix == "K" else v.entries)
    for e in v.entries.values():
        if prefix == "K":
            reserved.update(e["topics"])
        elif "revises" in e:
            reserved.add(e["revises"])
    for body in [managed(v.home), *(n["body"] for n in v.topics.values()), *(n["body"] for n in v.pages.values())]:
        for path in references(body):
            match = re.match(rf"{prefix}[0-9]{{4,}}", Path(path).name)
            if match:
                reserved.add(match[0])
    return reserved


def plan_entry(v, data, specs):
    if "resume" in data:
        old = v.entries[data["resume"]]
        keys = old["topics"]
        require(len(specs) == len(keys) and all(
            matches(v, spec, k) or ("new" in spec and not topic_identity(v, k))
            for spec, k in zip(specs, keys)), "修复必须按原记录的主题和顺序提交")
        return old, None
    raw, capture = source(data)
    attrs = {k: data[k] for k in ("author", "source", "revises", "target_quote") if k in data}
    indexed = references(managed(v.home))
    for e in reversed(list(v.entries.values())):
        if e["raw"] != raw or any(e.get(k) != data.get(k)
                for k in ("author", "source", "revises", "target_quote")):
            continue
        for key in e["topics"]:
            body = v.topics.get(key, {}).get("body", "")
            require("../" + e["path"] in references(body),
                    f"{e['id']} 的主题未完成，请用 update resume 续写")
            require(v.topics[key]["path"] in indexed,
                    f"{e['id']} 的首页链接缺失或已改名，请检查 {key} 后用 update resume 补全")
        if not data.get("reread") and same_topics(v, specs, e["topics"]):
            return e, None
        for s in specs:
            if "new" in s and any(v.topics[k]["title"] == s["title"] for k in e["topics"]):
                raise ValueError(f"{e['id']} 已有相同原文和主题标题，请按编号回查，避免重复建页")
    reserved = used_ids(v, "K")
    keys = []
    new_topics = set()
    for spec in specs:
        if "new" in spec:
            label = (spec["new"], spec["title"])
            require(label not in new_topics, "同一请求中出现重复主题")
            new_topics.add(label)
            same_title = next((k for k, topic in v.topics.items()
                               if topic["title"] == spec["title"] and matches(v, spec, k)), None)
            require(not same_title, f"已有同名同标题的主题 {same_title}，请先回查并复用或区分短名")
            key = next_id("K", reserved)
            reserved.add(key)
        else:
            key = spec["id"]
        keys.append(key)
    if "revises" in attrs:
        prior = v.entries[attrs["revises"]]["topics"]
        require(not prior or set(prior).intersection(keys), "更正必须涉及原记录的相关主题")
    eid = next_id("E", used_ids(v, "E"))
    meta = dict(id=eid, created_at=datetime.now().astimezone().isoformat(timespec="seconds"),
                capture=capture, topics=keys, **attrs)
    text = dump_entry(meta, data["title"], raw, data.get("summary", ""), data.get("supplement", ""))
    note = parse_entry(text)
    require(note["raw"] == raw, "原文字节核对失败")
    return dict(note, path=f"Entries/{eid}.md"), text


def render_links(body, targets, tokens):
    def expand(m):
        target = tokens.get(m[1], m[1])
        require(target in targets, f"链接目标不存在 {target}")
        return link(m[2] or target, targets[target])

    body = re.sub(r"\[\[([^|\]\n]+)(?:\|([^\]\n]+))?\]\]", expand, body)
    require("[[" not in body and "]]" not in body, "未解析的引用")
    require(references(body) <= set(targets.values()), "存在无效的相对链接")
    return body


def save_page(v, data):
    require(data.keys() <= {"vault_id", "page", "base", "body"}, "索引页只接受 page、base 和 body")
    path = string(data, "page")
    page = PAGE.fullmatch(path)
    require(page, "索引页路径应为 Maps/名称.md 或 Sources/名称.md")
    old = v.texts.get(path)
    targets = {k: "../" + n["path"] for k, n in (v.entries | v.topics).items()}
    body = render_links(string(data, "body"), targets, {})
    prefix = "../Knowledge/" if page[1] == "Maps" else "../Entries/"
    require(any(ref.startswith(prefix) for ref in references(body)), "地图需引用已有主题，资料索引需引用已有记录")
    if old is not None:
        require(data.get("base") == v.pages[path]["base"], "索引页有变化，请先重新读取")
        text = replace_managed(old, body)
    else:
        require(not safe(v.root, path).exists() and "base" not in data, "页面尚未托管或已被移除")
        text = replace_managed(f"# {page[2]}\n\n{START}\n{END}\n", body)
        safe(v.root, page[1]).mkdir(exist_ok=True)
    if text != old:
        save(v.root, path, text, old)
    return dict(vault_id=v.id, status="saved" if text != old else "duplicate",
                written=[path] if text != old else [])


def plan_pages(v, entry, specs, retry):
    """Resolve links using all target IDs up front, including two new pages pointing to each other."""
    topics = v.topics.copy()
    keys = entry["topics"]
    for key, spec in zip(keys, specs):
        if key not in topics:
            name = f"Knowledge/{key}-{spec['new']}.md"
            topics[key] = dict(title=spec["title"], path=name)
    targets = {i: "../" + n["path"] for i, n in v.entries.items()}
    targets[entry["id"]] = "../" + entry["path"]
    targets.update((i, Path(t["path"]).name) for i, t in topics.items())
    tokens = {f"T{i}": key for i, key in enumerate(keys, 1)}
    tokens["entry"] = entry["id"]

    writes = []
    for key, spec in zip(keys, specs):
        path = topics[key]["path"]
        old = v.texts.get(path)
        previous = references(v.topics[key]["body"]) if old is not None else set()
        if retry and targets[entry["id"]] in previous:
            continue
        body = render_links(spec["body"], targets, tokens)
        refs = references(body)
        require(targets[entry["id"]] in refs, f"{key} 缺少本次记录引用 [[entry]]")
        require(previous <= refs, f"{key} 需保留原有来源与关联，撤回的观点移到历史区")
        if old is None:
            meta = {"id": key, "aliases": spec.get("aliases", [])}
            text = dump_topic(meta, topics[key]["title"], body)
        else:
            require(spec.get("base") == v.topics[key]["base"], f"{key} 内容已变化或缺少 base，请重新读取并合并")
            text = replace_managed(old, body)
        parse_topic(text)
        writes.append((path, text, old))
    if keys:
        # Keep the existing labels, order and manual notes.
        nav = managed(v.home)
        if retry:
            nav = retarget_home(nav, {k: topics[k] for k in keys})
        present = references(nav)
        missing = {k: topics[k] for k in keys if topics[k]["path"] not in present}
        if missing:
            nav = (nav + "\n" if nav else "") + catalog(missing)
        if nav != managed(v.home):
            writes.append((HOME, replace_managed(v.home, nav), v.home))
    return writes


def execute(v, op, data):
    if op == "update" and isinstance(data, dict) and "page" in data:
        require(data.get("vault_id") == v.id and not v.errors, "请先核对库 ID 和结构")
        return save_page(v, data)
    validate_request(v, op, data)
    specs = data.get("topics", [])
    entry, text = plan_entry(v, data, specs)
    pages = plan_pages(v, entry, specs, text is None) if text or "resume" in data else []
    result = dict(vault_id=v.id, entry_id=entry["id"], entry_path=entry["path"],
                  capture=entry["capture"], topics=entry["topics"], written=[])
    if text is None and not pages:
        return dict(result, status="duplicate")
    if text is not None:
        save(v.root, entry["path"], text)
        result["written"].append(entry["path"])
    try:
        require(parse_entry(read(v.root, entry["path"]))["raw"] == entry["raw"], "原文回读失败")
        for path, content, old in pages:
            save(v.root, path, content, old)
            result["written"].append(path)
    except (OSError, ValueError) as exc:
        return dict(result, status="partial", error=str(exc), pending=[p for p, _, _ in pages
                                                                     if p not in result["written"]])
    return dict(result, status="saved" if text is not None else "repaired")


def run(args):
    if args.action in ("init", "bind"):
        require(args.vault and args.vault.strip(), "建库或绑定需要明确指定 --vault")
        root = choose_root(args.vault)
        return initialize(root) if args.action == "init" else bind(root)
    if args.action == "unbind":
        require(args.vault is None, "unbind 只解除用户默认设置，请勿指定 --vault")
        return unbind()
    root, scope, vault_id = locate(args.vault)
    if args.action == "status":
        return dict(scope=scope, path=str(root), vault_id=vault_id)
    if args.action == "query":
        return Vault(root).query(args.term)
    if args.action == "check":
        return Vault(root).check()
    data = json.load(sys.stdin)
    # A process exit releases the lock, including after a failed write.
    import fcntl
    with safe(root, CONFIG).open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        vault = Vault(root)
        require(vault.id == vault_id, "目标库已变化，请重新查询")
        return execute(vault, args.action, data)


def main():
    parser = argparse.ArgumentParser(description="本地个人知识库", allow_abbrev=False)
    parser.add_argument("--version", action="version", version="knowledge 0.2.0")
    parser.add_argument("--vault", action="append", help="知识库根目录")
    commands = parser.add_subparsers(dest="action", required=True)
    for verb in ("init", "bind", "status", "unbind", "add", "update", "check"):
        commands.add_parser(verb)
    commands.add_parser("query").add_argument("term", nargs="?", default="")
    try:
        args = parser.parse_args()
        if args.vault:
            require(len(args.vault) == 1, "每次操作只能指定一个 --vault")
            args.vault = args.vault[0]
        result = run(args)
    except (OSError, ValueError) as exc:
        result = dict(status="error", error=str(exc))
    print(json.dumps(result, ensure_ascii=False))
    return 1 if result.get("status") in ("error", "partial") or result.get("issues") else 0


if __name__ == "__main__":
    sys.exit(main())
