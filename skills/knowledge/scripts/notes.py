"""Markdown codecs for knowledge records. Callers must read UTF-8 without newline conversion."""

from datetime import datetime
import json
import re


START = "<!-- knowledge:start -->"
END = "<!-- knowledge:end -->"
_SUMMARY = "## 当次整理 · Agent"
_SUPPLEMENT = "## Agent 补充 · 未采纳"
_WARNING = "> 转录未核对"
_ENTRY = ("id", "created_at", "author", "capture", "topics", "source", "revises", "target_quote")
_TOPIC = ("id", "aliases")


def _validate(meta: dict, title: str, fields: tuple[str, ...]) -> None:
    if not isinstance(title, str) or not title.strip() or re.search(r"[\r\n]", title):
        raise ValueError("标题必须是非空单行文本")
    if not isinstance(meta, dict) or meta.keys() - set(fields):
        raise ValueError("元数据包含未知字段")
    for key, value in meta.items():
        if key in ("topics", "aliases"):
            if (not isinstance(value, list)
                    or any(not isinstance(item, str) or not item.strip() for item in value)
                    or len(set(value)) != len(value)):
                raise ValueError(f"{key} 必须是不重复的字符串数组")
        elif not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} 必须是非空字符串")

    if fields == _TOPIC:
        if not re.fullmatch(r"K[0-9]{4,}", meta.get("id", "")):
            raise ValueError("无效的主题 id")
        return
    if not re.fullmatch(r"E[0-9]{4,}", meta.get("id", "")):
        raise ValueError("无效的记录 id")
    if meta.get("author") not in ("self", "external", "assistant", "unknown"):
        raise ValueError("无效的 author")
    if meta.get("capture") not in ("direct", "transcribed"):
        raise ValueError("无效的 capture")
    if "topics" not in meta or any(not re.fullmatch(r"K[0-9]{4,}", t) for t in meta["topics"]):
        raise ValueError("topics 必须包含有效主题编号或为空数组")
    stamp = meta.get("created_at", "")
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:[0-5]\d)", stamp):
        raise ValueError("created_at 必须是包含时区的 ISO 时间")
    datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if ("revises" in meta) != ("target_quote" in meta):
        raise ValueError("revises 与 target_quote 必须成对出现")
    if "revises" in meta and (not re.fullmatch(r"E[0-9]{4,}", meta["revises"])
                              or meta["revises"] == meta["id"]):
        raise ValueError("revises 必须指向另一条记录")


def _header(meta, title, fields):
    _validate(meta, title, fields)
    lines = [f"{key}: {json.dumps(meta[key], ensure_ascii=False)}" for key in fields if key in meta]
    return "\n".join(["---", *lines, "---", "", f"# {title}", "", ""])


def _read_header(text, fields):
    if not isinstance(text, str):
        raise ValueError("笔记必须是文本")
    head = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(?:\r?\n)*# ([^\r\n]+)\r?\n", text, re.S)
    if not head:
        raise ValueError("缺少元数据或标题")
    meta = {}
    for line in head[1].split("\n"):
        key, sep, value = line.partition(":")
        if not sep or key in meta:
            raise ValueError("元数据格式错误或字段重复")
        meta[key] = json.loads(value)
    _validate(meta, head[2], fields)
    return meta, head[2], text[head.end():].lstrip("\r\n")


def _check_sections(raw, summary, supplement):
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("原文不能为空")
    for part in (summary, supplement):
        if not isinstance(part, str) or (part and not part.strip()):
            raise ValueError("整理和补充必须是文本")
        if any(line in (_SUMMARY, _SUPPLEMENT) for line in part.splitlines()):
            raise ValueError("正文中出现重复分区标题")
    if supplement and not summary:
        raise ValueError("只保存原话时不能添加补充")


def dump_entry(meta: dict, title: str, raw: str, summary: str = "", supplement: str = "") -> str:
    text = _header(meta, title, _ENTRY)
    _check_sections(raw, summary, supplement)
    if meta["capture"] == "transcribed":
        text += _WARNING + "\n\n"
    longest = max((len(run) for run in re.findall(r"`+", raw)), default=0)
    fence = "`" * max(3, longest + 1)
    text += f"## 原文\n\n{fence}text\n{raw}\n{fence}\n"
    if summary:
        text += f"\n{_SUMMARY}\n\n{summary}\n"
    if supplement:
        text += f"\n{_SUPPLEMENT}\n\n{supplement}\n"
    return text


def parse_entry(text: str) -> dict:
    meta, title, rest = _read_header(text, _ENTRY)
    if meta["capture"] == "transcribed":
        if not rest.startswith(_WARNING):
            raise ValueError("缺少转录未核对提示")
        rest = rest[len(_WARNING):].lstrip("\r\n")
    opening = re.match(r"## 原文\r?\n\r?\n(`{3,})text(\r?\n)", rest)
    if not opening:
        raise ValueError("原文区格式错误")
    # A separate delimiter newline follows the payload, even if it already ends in a newline.
    fence, nl = opening.groups()
    raw, closing, tail = rest[opening.end():].partition(nl + fence)
    if not closing or fence in raw or (tail and not tail.startswith(nl)):
        raise ValueError("原文围栏无效")
    summary = supplement = ""
    tail = tail.removesuffix(nl)
    if tail:
        prefix = nl * 2 + _SUMMARY + nl * 2
        if not tail.startswith(prefix):
            raise ValueError("整理区格式错误")
        summary, sep, supplement = tail[len(prefix):].partition(nl * 2 + _SUPPLEMENT + nl * 2)
        if not summary or (sep and not supplement):
            raise ValueError("整理区或补充区缺少正文")
    _check_sections(raw, summary, supplement)
    return dict(meta, title=title, raw=raw, summary=summary, supplement=supplement)


def _bounds(text):
    if not isinstance(text, str) or text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("管理区标记必须各出现一次")
    start = re.search(r"(?m)^<!-- knowledge:start -->[ \t]*(\r?\n)", text)
    end = re.search(r"(?m)^<!-- knowledge:end -->[ \t]*\r?$", text)
    if not start or not end or end.start() < start.end():
        raise ValueError("管理区标记必须按顺序独占一行")
    return start.end(), end.start(), start[1]


def managed(text: str) -> str:
    left, right, nl = _bounds(text)
    return text[left:right].removesuffix(nl)


def replace_managed(text: str, body: str) -> str:
    left, right, nl = _bounds(text)
    if not isinstance(body, str) or START in body or END in body:
        raise ValueError("管理区正文无效或含嵌套标记")
    body = body.replace("\r\n", "\n").replace("\n", nl)
    return text[:left] + (body + nl if body else "") + text[right:]


def dump_topic(meta: dict, title: str, body: str) -> str:
    text = _header(meta, title, _TOPIC) + f"{START}\n{END}\n\n## 我的手记\n"
    return replace_managed(text, body)


def parse_topic(text: str) -> dict:
    meta, title, _ = _read_header(text, _TOPIC)
    return dict(meta, title=title, body=managed(text))
