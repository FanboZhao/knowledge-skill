<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Knowledge Skill for Codex" />
</p>

在 Codex 里说 `$knowledge 记下我上一段的理解`，就能把原话和整理稿存为本地 Markdown 笔记。换个项目也能继续补充、更正和回查。**只有你主动要求时才会保存。**

**[▶ 免安装体验收录与更正](https://zhaofanbo.com/knowledge-skill/)**　 · 　[浏览示例笔记](examples/Home.md)　 · 　[接入 Obsidian](#接入-obsidian)

## 三条消息，存下第一条笔记

**逐条发给本机 Codex**，前两步只做一次。支持 macOS 和 Linux，需 Python 3.10+ 和本地文件权限。Obsidian 可选。

**1 · 安装 Skill**

```text
$skill-installer install https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2 · 新开一个会话，选择私人文件夹**　可以替换下面的目录。

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，并设为跨项目默认库。
```

**3 · 记录自己的理解**　把“记下我的理解。”后面的示例换成你的原话。

```text
$knowledge 记下我的理解。验证集准确率提高了两个百分点。我猜室外照片也会分得更准。
```

**怎样确认成功？** 打开 `MyKnowledge/Home.md`，点进主题，再点来源链接。你会看到原话和当次整理。以后在有权限的项目里，直接从第 3 步开始。

## 改变想法后，原话还在吗？

**还在。** 例如，你想撤回对室外照片的猜测，同时保留验证集上的观察。

```text
$knowledge 请更正上次的记录。我收回关于室外照片的猜测。室外数据还没测过。
```

[![两条原话关联同一主题。更正后保留验证集的提升，室外效果改为未知。点击打开演示](assets/trace.svg)](https://zhaofanbo.com/knowledge-skill/)

[查看第一条原话](examples/Entries/E0001.md) · [查看更正](examples/Entries/E0002.md) · [查看更新后的主题页](examples/Knowledge/K0001-室外泛化.md)

换个项目也可以直接问。回查只读取笔记，不会产生新记录。

```text
$knowledge 我最初怎么看室外效果？现在能确定什么？请给出两次原话。
```

[在交互演示中试一遍 →](https://zhaofanbo.com/knowledge-skill/) 演示用虚构内容回放整个过程，不连接你的知识库。

## 平时怎么用

| 想做的事 | 发给 Codex 的消息 |
| --- | --- |
| 保存上一段 | `$knowledge 记下我上一段的理解，关联到已有主题。` |
| 只存原话 | `$knowledge 只保存我上一段的原话，不做整理。` |
| 先看效果 | `$knowledge 预览你会怎样整理我上一段的话，先别写入。` |
| 检查问题 | `$knowledge 检查断链、重复和前后矛盾，先列出问题。` |
| 确认位置 | `$knowledge 我现在用的是哪个知识库？给我完整路径。` |

## 接入 Obsidian

在 Obsidian 里选择 **管理仓库 → 打开本地仓库**，选中包含 `Home.md` 的 `MyKnowledge` 文件夹。Codex 和 Obsidian 共用同一组文件，无需导入或插件。

- **`Home.md`** 是首页，按问题浏览主题。
- **`Knowledge/`** 存放当前理解、来源和演变。自己的补充写在主题页的“我的手记”下。
- **`Entries/`** 保留每次原话、当次整理和更正依据。请保留文件名与管理标记。

## 常见问题

<details>
<summary><strong>换个项目后，为什么能找到笔记却不能写入？</strong></summary>

全局安装让 Codex 找到 Skill，默认绑定告诉它去哪里找笔记。写入还需要当前会话对该目录有权限。在 Codex 项目里添加知识库文件夹，或在启动 CLI 时使用下面的命令，路径改为自己的库。

```sh
codex --add-dir "$HOME/Documents/MyKnowledge"
```

普通网页聊天无法仅凭这个 Skill 直接访问本机目录。

</details>

<details>
<summary><strong>已有知识库，怎样绑定、临时切换或解绑？</strong></summary>

已用本 Skill 建过库，可以直接绑定。普通 Markdown 文件夹建议先在独立子目录建库，现有笔记不会自动导入。

| 操作 | 发给 Codex 的消息 |
| --- | --- |
| 绑定已有库 | `$knowledge 把已有的 ~/Documents/MyKnowledge 设为默认知识库。` |
| 这次用其他库 | `$knowledge 这次只查 ./LabNotes，不改变默认库。` |
| 解除绑定 | `$knowledge 解除默认库绑定，保留所有笔记。` |

本次指定的目录优先，其次是用户默认库。未设置默认库时才使用当前目录及其直接子目录中唯一的库。默认路径失效或库 ID 变化时会停止操作。移动库后，用新路径重新绑定。

</details>

<details>
<summary><strong>原话能逐字核对吗？哪些内容会离开电脑？</strong></summary>

聊天原话由模型转录，标为 `transcribed`，无法独立核对。需要逐字核对时，指定完整的 UTF-8 纯文本文件，脚本会直接读取并回读验证，标为 `direct`。

脚本不上传笔记。Agent 读取的内容可能进入模型上下文。请将个人库放在私人目录，检查 Git 跟踪和备份设置。

</details>

<details>
<summary><strong>只想在一个项目试用，或从 v0.1.0 升级？</strong></summary>

克隆仓库，在 Codex 中打开该项目。项目已包含 `.agents/skills/knowledge` 入口。可直接要求 `$knowledge 在当前项目下创建 MyKnowledge`，不用设置跨项目默认库。

```sh
git clone https://github.com/FanboZhao/knowledge-skill.git
```

v0.1.0 用户可更新原安装后绑定原目录，无需迁移笔记。开发者可在仓库根目录执行 `python3 -B -m unittest discover -s tests -v` 运行隔离测试。

</details>

---

[版本说明](https://github.com/FanboZhao/knowledge-skill/releases/tag/v0.2.0) · [设计与示例](DESIGN.md) · [Skill 规则](skills/knowledge/SKILL.md) · [命令与故障恢复](skills/knowledge/references/operations.md) · [MIT 许可证](LICENSE)
