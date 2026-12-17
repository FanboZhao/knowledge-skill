# 本地调用

使用 Python 3.10+，macOS 或 Linux，仅依赖标准库。下例的 `$KB` 指向本技能目录下的 `scripts/knowledge.py`，`$V` 为用户选定的库根目录。shell 变量只在各自进程内有效。脚本输出单个 JSON，错误、部分写入或结构检查有问题时退出码非零。读取返回的具体内容再做判断。

## 定位与只读

```sh
python3 "$KB" --vault "$V" init
python3 "$KB" --vault "$V" query
python3 "$KB" --vault "$V" query '方向'
python3 "$KB" --vault "$V" query K0001
python3 "$KB" --vault "$V" query E0001
python3 "$KB" --vault "$V" check
```

仅 init 强制显式路径。当前项目就是用户绑定的库或仅有一个已绑定的直接子库时，其他命令可以省略 `--vault "$V"`。没有指定位置时，不跨项目搜索。遇到多个库只对用户指定的库操作。

query 返回 vault_id 和匹配的记录、主题列表。关键词按子串搜索，分别查同义词。同一编号的完整内容在 note，related_entries 列出对应主题下的记录或对本条记录的更正。更正可继续按编号追查。主题的 body 仅含可维护区，base 是整个文件的内容摘要。写入前取最新版本，不要自行计算摘要。check 的 issues 只涵盖结构与精确重复候选，语义由 Agent 判断。

## 记录

add 和 update 从标准输入读一个 JSON 对象。用带引号的 here-document 或等效方式传递，确保文本不被 shell 执行。分隔符不能出现在输入中。替换示例中的值，不能直接提交示例。

```sh
python3 "$KB" --vault "$V" add <<'KNOWLEDGE_INPUT'
{
  "vault_id": "使用 query 返回值",
  "author": "self",
  "title": "探针读出了左右",
  "raw": "我从隐藏层读出了左右。我猜策略也用了方向。",
  "summary": "我能读出左右。策略是否利用方向还只是猜测。",
  "topics": [{
    "new": "方向探针",
    "title": "能读出方向，策略就用了吗？",
    "aliases": ["方向可解码性"],
    "body": "## 当前理解\n\n我观察到探针能读出左右。[[entry]]\n\n## 待验证\n\n我猜策略也用了方向。[[entry]]"
  }]
}
KNOWLEDGE_INPUT
```

- raw 与 raw_file 必选其一。raw 精确保留模型提供的字面文本，标记 transcribed。raw_file 只接受用户指定的绝对路径 UTF-8 纯文本文件，读取全文并核对后标记 direct。不要把部分选区扩大成整个文件。
- author 为 self、external、assistant 或 unknown。可选 source 只含获准记录的来源说明。可选 supplement 放 Agent 自己的补充。
- 只保存原文时发送 `"raw_only": true`，省略 summary、supplement 和 topics。相同作者、原文、来源和目标的重复提交会复用已有记录。仅在用户明确想再记一次重读经历时加 `"reread": true`。
- 一个请求可带多个主题。新页 new 是文件短名，允许中英文、数字、空格、下划线和连字符。旧页用 id 与 query 给出的 base 替代 new、title、aliases。body 是**完整管理区**，不含边界标记和手记。逐项保留旧链接，已生成的普通相对链接可以原样复用。
- 每个 body 必须引用本次记录 `[[entry]]`。引用旧记录用 `[[E0001]]`，关联真实主题用 `[[K0001|主题名]]`。同次按 topics 数组顺序用 `[[T1]]`、`[[T2|下游读出]]` 跨页引用。脚本在编号分配后将这些标记展开成 Markdown 相对链接。禁止把这些占位符用在原文之外的其他非 body 字段来生成链接。

## 明确更正

仅补充资料或产生疑问仍用 add。用户明确撤回某一判断时用 update，revises 指向原始记录，target_quote 必须是其中唯一出现的原文，不能用整理稿代替。多句有歧义时给出候选让用户选择。

```json
{
  "vault_id": "使用 query 返回值",
  "author": "self",
  "title": "撤回策略使用方向的猜测",
  "raw": "我收回这个猜测，策略到底用没用还不知道。",
  "summary": "我撤回了原先的猜测，目前未知。",
  "revises": "E0001",
  "target_quote": "我猜策略也用了方向。",
  "topics": [{
    "id": "K0001",
    "base": "使用 query K0001 返回的 note.base",
    "body": "## 当前理解\n\n探针能读出左右。[[E0001]] 策略是否使用方向仍未知。[[entry]]\n\n## 理解演变\n\n我曾猜测策略也用了方向。[[E0001]] 现已撤回。[[entry]]"
  }]
}
```

## 按需保存导航

只有用户明确要求生成并保存领域地图或资料索引时才用 update 的 page 形式。先 query 完整相对路径，已有页面需附最新 note.base，保留有效内容和关联。新页不传 base。仅限单层文件名，不允许覆盖未托管的文件。两种索引页分别使用如下格式。

```json
{"vault_id":"…","page":"Maps/神经表征.md","body":"- [[K0001|方向探针]] 讨论表征与信息使用的区别。"}
```

```json
{"vault_id":"…","page":"Sources/阅读索引.md","body":"- [[E0007|论文摘录]] 记录了读出实验的条件。"}
```

## 失败处理

- saved、duplicate、repaired 分别代表正常写入、已存在、补全成功。capture 为已有记录的实际获取方式。written 列出经过回读的文件。
- 若 base 已变化，重读并保留新内容。不能确认用户手改意图时停止，给出拟议差异。如果 partial，先查 entry_id、written、pending 和 check。不要重建记录或重发 reread。仍在本次授权内可用 resume 补全，遇到冲突则停止。
- 用户要求补全缺失链接或页面时，执行 update，输入 `{"vault_id":"…","resume":"E0001","topics":[…]}`。topics 的顺序与原记录一致，已有页面提供最新 id、base 和完整 body，缺失页面使用原新建规格。已完成引用的页面会跳过。禁止利用修复改写历史。
