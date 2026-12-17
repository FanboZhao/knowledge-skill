<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Knowledge Skill for Codex" />
</p>

**Knowledge Skill 是一款 Codex 笔记技能，能把你在不同对话里记下的想法整理到一起，以后问一句就能找回原话。**

比如，你在两次聊天里记下了不同的咖啡配方。一个月后，你问“上次那杯好喝的咖啡是怎么冲的？”它就能找出你喜欢的比例和当时的评价。**只记你指定的内容。**

[看三个生活例子 →](https://zhaofanbo.com/knowledge-skill/)　 · 　[三步开始](#三步开始)　 · 　[接入 Obsidian](#接入-obsidian)

## 三步开始

**把下面三条消息逐条发给电脑上的 Codex。** 前两步只做一次。需要 macOS 或 Linux、Python 3.10+ 和本地文件访问权限。

**1 · 安装 Skill**

```text
$skill-installer 请安装下面的 Skill
https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2 · 新开一个会话，选个文件夹放笔记**　可以替换下面的目录。

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，并设为跨项目默认库。
```

**3 · 存下第一条笔记**　把咖啡的例子换成你自己想记的话。

```text
$knowledge 帮我记下，15 克咖啡粉加 250 克水，我觉得有点淡。
```

记好后，点开 Codex 给出的文件链接，就能看到原话和整理后的笔记。也可以从 `MyKnowledge/Home.md` 开始读。

## 以后怎么接着用？

**再试一次，接着记。** 不用找回原来的聊天，也不用记住笔记叫什么。

```text
$knowledge 补到上次的咖啡笔记里。今天还是 15 克咖啡粉，水减到 220 克。这杯我很喜欢。
```

**想用时，直接问。** 这次只查笔记，不会新增一条记录。

```text
$knowledge 上次那杯好喝的咖啡，我是怎么冲的？
```

[![两次咖啡笔记。第一次 15 克粉配 250 克水，偏淡。后来 15 克粉配 220 克水，更合口味。](assets/trace.svg)](https://zhaofanbo.com/knowledge-skill/)

[看咖啡、读书和拍照的完整例子](https://zhaofanbo.com/knowledge-skill/) · [看看实际生成的 Markdown 文件（实验笔记示例）](examples/Home.md)

## 平时怎么用

| 想做的事 | 发给 Codex 的消息 |
| --- | --- |
| 保存上一段 | `$knowledge 把我上一段话记下来，和以前关于这件事的笔记放在一起。` |
| 只存原话 | `$knowledge 只保存我上一段的原话，不做整理。` |
| 先看效果 | `$knowledge 先给我看看你会怎么整理上一段，暂时别保存。` |
| 检查问题 | `$knowledge 找找哪些笔记重复了，哪些说法前后矛盾，先别改。` |
| 确认位置 | `$knowledge 我现在用的是哪个知识库？给我完整路径。` |

## 接入 Obsidian

在 Obsidian 里选择 **管理仓库 → 打开本地仓库**，选中包含 `Home.md` 的 `MyKnowledge` 文件夹。Codex 和 Obsidian 共用同一组文件，无需导入或插件。

- **`Home.md`** 是首页，按问题浏览主题。
- **`Knowledge/`** 存放当前理解、来源和演变。自己的补充写在主题页的“我的手记”下。
- **`Entries/`** 保留每次原话、当次整理和更正依据。请保留文件名与管理标记。

## 常见问题

<details>
<summary><strong>换个项目后，为什么能找到笔记却不能写入？</strong></summary>

你已经告诉 Codex 笔记放在哪儿，但新项目可能还没有修改这个文件夹的权限。在 Codex 项目里添加知识库文件夹，或在启动 CLI 时使用下面的命令，路径改为自己的库。

```sh
codex --add-dir "$HOME/Documents/MyKnowledge"
```

普通网页聊天无法仅凭这个 Skill 直接访问本机目录。

</details>

<details>
<summary><strong>已有知识库，怎样绑定、临时切换或解绑？</strong></summary>

如果你已经用这个技能建过知识库，可以直接指定原来的文件夹。普通 Markdown 文件夹建议先在独立子目录建库，现有笔记不会自动导入。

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
