# Knowledge Skill

**把你亲自想明白的事，连同当时的原话，一起留下来。**

A local Markdown skill for Codex. Choose what to save, keep your original words alongside the agent’s summary, and trace how your understanding changes over time.

[上手](#上手) · [示例](#一次收录和一次更正) · [完整设计](DESIGN.md) · [Skill 规则](skills/knowledge/SKILL.md) · [MIT](LICENSE)

## 上手

需要可读写本地文件的 Codex、macOS 或 Linux、Python 3.10 及以上。存储脚本只用 Python 标准库。整理和语义判断由当前 Agent 完成。可选用 Obsidian 打开知识库目录。

**在一个项目里试用**　克隆仓库，在 Codex 中打开该目录并开始新会话。仓库的 `.agents/skills/knowledge` 指向 [skills/knowledge](skills/knowledge)，无需全局安装。

```sh
git clone https://github.com/FanboZhao/knowledge-skill.git
cd knowledge-skill
```

**在其他项目中使用**　也可以选择用 Codex 的安装技能安装这个子目录。安装前先查看 [Skill 规则](skills/knowledge/SKILL.md) 和[脚本](skills/knowledge/scripts)。

```text
$skill-installer install https://github.com/FanboZhao/knowledge-skill/tree/main/skills/knowledge
```

在可以访问目标文件夹的项目中，第一次使用时明确选定目录。例如：

> $knowledge 在当前项目下创建 MyKnowledge 作为我的个人知识库。

当前目录或其直接子目录中只有一个已初始化的库时，后续可以省略路径。有多个库时，明确指定本次使用的目录。已有 Obsidian 笔记可保留原位，先在其中新建独立子目录试用。

## 一次收录和一次更正

设想你在读一篇机器学习论文。

**收录**

> $knowledge 记下我的理解。验证集准确率提高了两点。我猜换到室外拍摄的图片上也会更好。

一条记录保存两句原话和当次整理。主题页会区分验证集上的观察与对室外效果的猜测。

**更正**

> $knowledge 更正上次关于室外效果的判断。我收回那个猜测。室外数据还没测过。

原记录保留。新记录指明撤回的是哪句话，主题页保留验证集上的观察，把室外效果更新为“未知”。

**回查**

> $knowledge 我最初怎么想的？现在还确定什么？请给出原话和出处。

Agent 先核对主题与更正记录，再分别引用两次表达。查询和检查不写入知识库。

| 想做的事 | 可以这样说 |
|---|---|
| 只存原话 | `$knowledge 只保存下面的原话，不做整理。` |
| 预览 | `$knowledge 先展示准备怎样整理，不要写入。` |
| 关联已有问题 | `$knowledge 把这个反例补充到“分布偏移”，说明它与验证集的关系。` |
| 检查 | `$knowledge 检查重复记录、失效链接和前后矛盾，先列出问题。` |
| 建立地图 | `$knowledge 用已经收录的主题整理一张机器学习地图并保存。` |

## 你的文件

```text
MyKnowledge/
├── Home.md              主题入口
├── Entries/             每次收录的原文、当次整理和修订信息
├── Knowledge/           当前理解、依据、关联和演变
├── Maps/                按需保存的领域地图
├── Sources/             按需保存的资料索引
└── .knowledge/          库标识与格式版本
```

一条记录可以关联多个主题。Agent 更新已有主题时只替换管理标记之间的内容。请把自己的补充写在标记外的“我的手记”中。若中途失败，先检查回执，按[恢复说明](skills/knowledge/references/operations.md)补全原记录。

## 使用边界

- **主动收录。** Codex 配置关闭了隐式技能调用。Skill 要求本次指令有明确写入意图。它不会在后台抓取会话。这一约束不限制其他有文件权限的工具。
- **原话核对。** 直接读取指定的 UTF-8 纯文本文件时，程序可以逐字回读核对。聊天文字经模型转录，标记为 `transcribed`，不能独立核对聊天原文。论文摘录、个人理解和 AI 补充分开记录。
- **隐私。** 脚本不上传笔记。Agent 读取的文本仍可能进入模型上下文。建议将正式库放在独立的私人目录。本仓库只对默认试用路径等设置了 [Git 忽略规则](.gitignore)，请另行确认其他目录的跟踪与备份设置。
- **适用范围。** 第一版面向本地单人使用，按需扫描 Markdown。跨设备同步、多人并发编辑、网页端直接访问电脑文件夹均未提供。

## 验证

```sh
python3 -B -m unittest discover -s tests -v
```

测试在临时目录运行，覆盖完整收录流程、作者归属、原文保真、重复提交、读取旧版本后的冲突、修正范围、断链、并发写入和中断恢复。语气、观点归属与关联质量还需要结合实际对话评估。

[设计与完整示例](DESIGN.md) · [脚本调用和故障恢复](skills/knowledge/references/operations.md) · [测试用例](tests)
