<div align="center">
  <img src="skills/knowledge/assets/knowledge.svg" width="76" alt="三页叠放的笔记">
  <h1>Knowledge Skill · 个人知识库</h1>
  <p>在 Codex 里说「<code>$knowledge</code> 帮我记下来」，它会保留你的原话，找出新知识和旧笔记之间的联系。</p>
  <p><a href="https://zhaofanbo.com/knowledge-skill/#story"><strong>在线演示 ↗</strong></a> · <a href="#安装">安装</a> · <a href="#试一试">试一试</a> · <a href="examples/Home.md">示例知识库</a> · <a href="#接入-obsidian">接入 Obsidian</a></p>
  <p><sub>在线演示无需安装。日常聊天不会自动入库，笔记以 Markdown 文件保存在你的电脑上。</sub></p>
</div>

[![上个月的读书打卡复盘和今天记下的幸存者偏差连在了一起。你只问了坚持到最后的 20 人，恰好漏掉了想了解的 80 人。](assets/trace.svg)](https://zhaofanbo.com/knowledge-skill/#story)

## 只提了「幸存者偏差」，怎么找到了读书打卡？

和 AI 聊完，你只记下了[一句话](examples/Entries/E0004.md)。

> 我理解的幸存者偏差，就是只看到了留下来的人，忽略了那些离开的人。

1. **找回旧问题。** 搜「幸存者偏差」没有结果。Codex 把「离开」换成「退出」再查，翻到了你上个月写的那条[读书打卡记录](examples/Entries/E0003.md)。
2. **看看漏了谁。** 打开[互动演示](https://zhaofanbo.com/knowledge-skill/#story)，切换「问过的 20 人」和「没问的 80 人」。100 人报名，所有好评都来自坚持到最后的 20 人。这些好评解释不了另外 80 人为什么退出。
3. **顺着链接读回去。** 打开[幸存者偏差](examples/Knowledge/K0003-幸存者偏差.md)，点「Agent 关联」里的[读书打卡复盘](examples/Knowledge/K0002-读书打卡.md)。两页都写了关联的理由，旧笔记里还多了一条回访建议。

> 你是从哪天开始没再打卡的？当时发生了什么？

## 安装

在本机 Codex 中依次发送下面两条消息。需要 macOS 或 Linux、Python 3.10+ 和本地文件读写权限。

**1. 安装技能**

```text
$skill-installer 请安装下面的 Skill
https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2. 新开一个会话，选个地方放笔记**　可以把路径换成自己的私人目录。

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，并设为跨项目默认库。
```

打开 Codex 返回的文件夹，里面的 `Home.md` 就是知识库首页。

## 试一试

读完一篇论文，或者刚和 AI 聊明白一个问题，先用自己的话写一段理解，再发这条消息。

```text
$knowledge 记下我上一段话，找找相关的旧笔记。
如果有联系，请把两页连起来，写清原因。
```

新库里还没有旧笔记也没关系，可以先记下一个没想通的问题。

<details>
<summary><strong>用两次对话试一遍读书打卡的例子</strong></summary>

建议在测试库里试。下面的虚构示例会写入当前知识库。

**第一次对话，留一个问题。**

```text
$knowledge 帮我记下这次经历。
我组织了一次读书打卡，100 人报名，20 人坚持到了最后。
我只问了这 20 人，他们都说活动挺好。那 80 人为什么退出了？
```

**保存后另开一次对话，只说新概念。**

```text
$knowledge 记下这句话。翻翻以前的笔记，如果有联系就把两页连起来，写清原因。
我理解的幸存者偏差，就是只看到了留下来的人，忽略了那些离开的人。
```

如果 Codex 没找到旧笔记，试着提醒它用「退出」再查一次。

</details>

| 想做什么 | 可以这样问 Codex |
| --- | --- |
| 先看看，不保存 | `$knowledge 我刚才的理解和以前哪些笔记有关？先别写入。` |
| 只留原话 | `$knowledge 只保存我上一段的原话，不做整理。` |
| 找回当时的想法 | `$knowledge 我当时怎么看读书打卡的反馈？找出我的原话。` |
| 回顾理解的变化 | `$knowledge 我对这件事的理解变过吗？对照一下前后的原话。` |

## 接入 Obsidian

在 Obsidian 里选择 **管理仓库 → 打开本地仓库**，选中 `MyKnowledge`。它和 Codex 共用同一套 Markdown 文件，无需导入或安装插件。

| 想看什么 | 在示例库里打开 |
| --- | --- |
| 有哪些主题 | [Home.md](examples/Home.md) |
| 现在怎么理解，和哪些笔记有关 | [Knowledge / 读书打卡复盘](examples/Knowledge/K0002-读书打卡.md) |
| 当时是怎么说的 | [Entries / 那 80 人为什么退出了？](examples/Entries/E0003.md) |
| 后来为什么改了主意 | [Knowledge / 一次从猜测到更正的记录](examples/Knowledge/K0001-室外泛化.md) |

想自己补两句，可以写在主题页底部的「我的手记」里。Codex 更新主题时会保留这一段。

## 常见问题

<details>
<summary><strong>换个项目后，为什么能找到笔记却不能写入？</strong></summary>

设置默认库只告诉 Codex 笔记在哪儿。要让新项目能写入，在本地项目菜单中选择「编辑项目 → 添加文件夹」，添加你的 `MyKnowledge`。

如果使用命令行，可以这样启动 Codex，路径换成自己的库。

```sh
codex --add-dir "$HOME/Documents/MyKnowledge"
```

普通网页聊天无法仅凭这个技能访问本机目录。

</details>

<details>
<summary><strong>已经有笔记了，怎么接着用？</strong></summary>

用这个技能建过库，直接绑定原目录就行。从 v0.1.0 升级也无需迁移笔记。移动文件夹后，按新路径重新绑定。已有的普通 Markdown 笔记不会自动导入。

| 操作 | 发给 Codex 的消息 |
| --- | --- |
| 确认位置 | `$knowledge 我现在用的是哪个知识库？给我完整路径。` |
| 绑定已有库 | `$knowledge 把已有的 ~/Documents/MyKnowledge 设为默认知识库。` |
| 临时切换 | `$knowledge 这次只查 ./LabNotes，不改变默认库。` |
| 解除绑定 | `$knowledge 解除默认库绑定，保留所有笔记。` |

</details>

<details>
<summary><strong>原话能逐字核对吗？笔记会上传吗？</strong></summary>

聊天里的原话由模型转录。需要逐字核对时，请把选中的内容单独存成 UTF-8 纯文本文件，让 Codex 用技能直接读取并核对。

脚本不上传笔记。Codex 读到的内容可能进入模型上下文。建议把私人知识库放在公开代码仓库之外。

</details>

## 参与开发

用 Codex 打开克隆的仓库即可试用 `$knowledge`。脚本只依赖 Python 标准库，测试使用独立临时目录。

```sh
git clone https://github.com/FanboZhao/knowledge-skill.git
cd knowledge-skill
python3 -B -m unittest discover -s tests -v
```

[设计与示例](DESIGN.md) · [Skill 规则](skills/knowledge/SKILL.md) · [命令与故障恢复](skills/knowledge/references/operations.md) · [版本说明](https://github.com/FanboZhao/knowledge-skill/releases/tag/v0.2.0) · [MIT 许可](LICENSE)
