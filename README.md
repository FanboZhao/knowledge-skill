<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Knowledge Skill for Codex" />
</p>

**Knowledge Skill 是一个帮你维护个人知识库的 Codex 技能，能保留你指定的原话，主动寻找新知识和旧笔记之间的联系。**

[看互动演示 ↗](https://zhaofanbo.com/knowledge-skill/)　·　[安装](#安装)　·　[试一试](#试一试)　·　[接入 Obsidian](#接入-obsidian)

[![你今天只提到幸存者偏差。Agent 找到上个月的读书打卡复盘，发现你只问了坚持到最后的 20 人，恰好漏掉了最想了解的 80 人。](assets/trace.svg)](https://zhaofanbo.com/knowledge-skill/#story)

## 你没提读书打卡，Agent 怎么找到了这条笔记？

上个月，你在[读书打卡复盘](examples/Entries/E0003.md)里留了个问题。100 人报名，你只问了坚持到最后的 20 人，他们都说活动挺好。**那 80 人为什么退出了？**

今天，你和 AI 聊到幸存者偏差。在另一个对话里，你发了这条消息。

```text
$knowledge 记下这句话。翻翻以前的笔记，如果它能解释哪个旧问题，就把两页连起来，写清原因。
我理解的幸存者偏差，就是只看到了留下来的人，忽略了那些离开的人。
```

**你没有指定要关联哪一页。** 这次，Agent 搜“幸存者偏差”没找到旧笔记。它把你说的“离开”换成“退出”再查，找到了上个月的复盘。

> 你最想了解的 80 人，恰好一个都没问到。留下来的 20 人给了好评，依然无法解释其他人为什么退出。

Agent 保留了[今天的原话](examples/Entries/E0004.md)，并让两页笔记互相链接。

| 实际生成的笔记 | Agent 写下的联系 |
| --- | --- |
| [更新 · 读书打卡复盘](examples/Knowledge/K0002-读书打卡.md) | 用「幸存者偏差」解释反馈漏掉了谁。退出原因仍然未知。 |
| [新建 · 幸存者偏差](examples/Knowledge/K0003-幸存者偏差.md) | 用你办过的读书活动举例，链接回当时的问题。 |

Agent 的建议会单独列出。比如下次可以问中途退出的人，“你是从哪天开始没再打卡的？当时发生了什么？”

## 安装

在电脑上的 Codex 里逐条发送下面两条消息。需要 macOS 或 Linux、Python 3.10+ 和本地文件访问权限。

**1. 安装 Skill**

```text
$skill-installer 请安装下面的 Skill
https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2. 新开一个会话，选个私人文件夹放笔记**　可以把路径换成自己的。

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，并设为跨项目默认库。
```

## 试一试

和 AI 聊完或读完论文，用自己的话说说你刚弄懂了什么，再发这条消息。

```text
$knowledge 把我上一段话记下来。翻翻以前的笔记，如果它能解释哪个旧问题，就把两页连起来，写清原因。
```

**只有你明确要求时才会写入。** 普通聊天不会自动入库。只说“帮我记下”也可以，但 Agent 可能漏掉措辞不同的旧笔记。想找关联时，建议加上“翻翻以前的笔记”。

<details>
<summary><strong>新库还没有笔记？用两次对话试出上面的效果</strong></summary>

在测试库里先发第一条消息，等保存完成后另开一次对话，再发第二条。下面是虚构示例，两条都会写入当前选定的库。

```text
$knowledge 帮我记下这次经历。
我组织了一次读书打卡，100 人报名，20 人坚持到了最后。我只问了这 20 人，他们都说活动挺好。那 80 人为什么退出了？
```

```text
$knowledge 记下这句话。翻翻以前的笔记，如果它能解释哪个旧问题，就把两页连起来，写清原因。
我理解的幸存者偏差，就是只看到了留下来的人，忽略了那些离开的人。
```

点开 Codex 返回的两个主题，查看它为什么把两页连起来。也可以直接翻阅[公开示例](examples/Home.md)，无需安装或写入自己的库。

</details>

| 还想做什么 | 发给 Codex 的消息 |
| --- | --- |
| 先看关联 | `$knowledge 我上一段话和以前哪些笔记有关？说明理由，先别保存。` |
| 只存原话 | `$knowledge 只保存我上一段的原话，不做整理。` |
| 回顾变化 | `$knowledge 我对这件事的理解后来变了吗？找出当时的原话。` |
| 检查矛盾 | `$knowledge 哪些笔记前后矛盾？先别改。` |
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
