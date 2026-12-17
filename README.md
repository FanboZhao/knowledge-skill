<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Knowledge Skill — Keep your words. Trace how ideas change." />
</p>

<p align="center">
  <a href="https://github.com/FanboZhao/knowledge-skill/releases/tag/v0.2.0"><img alt="Release v0.2.0" src="https://img.shields.io/badge/release-v0.2.0-137666?labelColor=15343c" /></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-35749b?labelColor=15343c" />
  <a href="#obsidian"><img alt="Obsidian compatible" src="https://img.shields.io/badge/Obsidian-Markdown-7058b5?labelColor=15343c" /></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-b46a2c?labelColor=15343c" /></a>
</p>

<p align="center">
  <strong>你决定哪句话值得留下。Codex 保留原话，把后来的理解和更正连回同一个问题。</strong>
  <br />
  A personal Markdown vault for Codex. Save ideas on request and revisit them across projects.
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="examples/Home.md">打开示例库</a> ·
  <a href="#跨项目使用">跨项目使用</a> ·
  <a href="#obsidian">Obsidian</a> ·
  <a href="DESIGN.md">设计说明</a>
</p>

## 从一句话到一页笔记

> `$knowledge` 记下我的理解。验证集准确率提高了两个百分点。我猜室外照片也会分得更准。

过了几天，换到另一个项目，你想更正第二句话。

> `$knowledge` 我收回关于室外照片的猜测。室外数据还没测过。请更正上次的记录。

**验证集上的观察仍然成立，室外效果回到“未知”。** 打开下面的虚构示例，可以从当前判断一路点回当时的原话。

| 打开示例文件 | 里面有什么 |
| --- | --- |
| [主题 · 室外泛化](examples/Knowledge/K0001-室外泛化.md) | 当前理解、判断的依据、想法如何变化 |
| [第一次记录 · E0001](examples/Entries/E0001.md) | 原话和当次整理，观察与猜测分开写 |
| [后来的更正 · E0002](examples/Entries/E0002.md) | 新的原话、被撤回的原句、对应记录编号 |

## 快速开始

需要可访问本地文件的 **Codex**、**macOS 或 Linux** 和 **Python 3.10+**。存储脚本只用 Python 标准库，整理与关联由当前 Agent 完成。Obsidian 可选。

**1. 全局安装**　将这一行发给 Codex。安装后在新会话里输入 `$knowledge`。

```text
$skill-installer install https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2. 选择一个私人文件夹**　把示例路径换成自己的。如果已有旧版库，直接要求绑定原目录即可。

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，并设为跨项目默认库。
```

**3. 换个项目回查**　先确认库名，再写入第一条自己的理解。

```text
$knowledge 当前使用哪个知识库？只显示路径和选择依据。
```

<details>
<summary>只想在本项目试用，或从 v0.1.0 升级？</summary>

在 Codex 中打开克隆后的项目。仓库内的 `.agents/skills/knowledge` 指向 [Skill 源码](skills/knowledge)，无需全局安装。只想试用时，在项目内创建 `MyKnowledge` 即可，省略“设为默认库”。

```sh
git clone https://github.com/FanboZhao/knowledge-skill.git
cd knowledge-skill
```

v0.1.0 的笔记格式继续可用。若已有同名用户级安装，请先让 Codex 核对安装位置并更新原副本，避免重复安装。更新 Skill 后，明确要求绑定已有库。无需迁移笔记。

</details>

## 跨项目使用

**一个默认库，多处调用。** 全局安装让 Codex 找到 Skill，绑定决定笔记存在哪里。只有你明确要求写入时才会保存。普通对话、回查和预览不会触发收录。

| 想做什么 | 在 Codex 中输入 |
| --- | --- |
| 收录 | `$knowledge 记下我上一段的理解，关联到已有主题。` |
| 只保存原话 | `$knowledge 只存下面这句话，不整理。` |
| 回查 | `$knowledge 我对室外泛化的判断变过吗？给我看两次原话。` |
| 检查 | `$knowledge 检查断链和前后矛盾，先列出问题。` |
| 切换默认库 | `$knowledge 把已有的 ~/Documents/Notes 设为默认知识库。` |
| 临时选库 | `$knowledge 这次只查 ./LabNotes，不改变默认库。` |
| 解除绑定 | `$knowledge 解除默认库绑定，保留所有笔记。` |

选库顺序为 **本次指定 → 用户默认 → 当前项目唯一库**。默认库路径失效或库 ID 改变时，操作会停止。绑定信息保存在 `~/.config/knowledge-skill/config.json`，也支持 `XDG_CONFIG_HOME`。

> [!TIP]
> 跨项目写入仍受当前会话权限限制。若目标库不可写，可在 Codex 项目中添加该文件夹，或在启动 CLI 时使用 `codex --add-dir "$HOME/Documents/MyKnowledge"`。只需授权所选的库目录。

## Obsidian

在 Obsidian 的「管理仓库」中选择「打开本地仓库」，选中包含 `Home.md` 的文件夹。从首页点进主题，再沿着文中的来源链接回到原话。两个工具读写同一组 Markdown 文件，无需导入或安装插件。

```text
MyKnowledge/
├── Home.md          主题入口
├── Knowledge/       按问题整理的当前理解和演变
├── Entries/         每次收录的原话、当次整理与更正
├── Maps/            按需生成的领域地图
├── Sources/         按需生成的资料索引
└── .knowledge/      库标识与格式版本
```

自己的补充写在主题页的 **我的手记** 下。Agent 更新主题时只替换管理标记之间的内容。保留原有文件名和标记，方便持续回查。

## 数据与边界

- **原文核对**　聊天内容经模型转录，会标记为 `transcribed`。需要逐字核对时，可指定完整的 UTF-8 纯文本文件。脚本直接读取并回读核对，标记为 `direct`。
- **隐私**　脚本不会上传笔记。Agent 读取的内容可能进入模型上下文。请把正式库放在私人目录，并检查 Git 跟踪和备份设置。
- **使用范围**　适合本地单人使用。普通网页聊天无法仅凭安装此 Skill 访问电脑文件。多端同步由用户自行管理。

<details>
<summary>开发与验证</summary>

```sh
python3 -B -m unittest discover -s tests -v
```

[测试](tests)使用临时目录，覆盖跨项目绑定、原文保留、修订追溯、重复提交、断链、并发冲突与中断恢复。观点归属和整理质量仍需结合实际表达判断。

</details>

[Skill 规则](skills/knowledge/SKILL.md) · [命令与故障恢复](skills/knowledge/references/operations.md) · [完整设计](DESIGN.md) · [MIT License](LICENSE)
