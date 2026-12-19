<div align="center">
  <img src="skills/knowledge/assets/knowledge.svg" width="68" alt="三页叠放的笔记">
  <h1>Knowledge Skill</h1>
  <p>用 Codex 建一个本地 Markdown 知识库。换个项目，也能找回自己的原话。</p>
  <p><strong><a href="https://zhaofanbo.com/knowledge-skill/#story">在线演示</a></strong> · <a href="examples/Home.md">示例库</a> · <a href="#安装">安装</a> · <a href="#接入-obsidian">Obsidian</a></p>
</div>

[![读书打卡有 100 人报名。只问了坚持到最后的 20 人，恰好漏掉了中途退出的 80 人。](assets/trace.svg)](https://zhaofanbo.com/knowledge-skill/#story)

## 那 80 人为什么退出了？

示例库里有一段[读书打卡记录](examples/Entries/E0003.md)。100 人报名，只有坚持到最后的 20 人给了反馈。他们都说活动好，却没人问过退出的人。

后来你记下了[幸存者偏差](examples/Knowledge/K0003-幸存者偏差.md)。Codex 用「退出」找回旧笔记，把两页连起来，还在[复盘](examples/Knowledge/K0002-读书打卡.md)里留下一句回访建议。

> 你是从哪天开始没再打卡的？当时发生了什么？

## 安装

在 macOS 或 Linux 上使用本机 Codex，需要 Python 3.10+ 和本地读写权限。依次发送下面两条消息。

**1. 安装技能**

```text
$skill-installer 请安装下面的 Skill
https://github.com/FanboZhao/knowledge-skill/tree/v0.2.0/skills/knowledge
```

**2. 新开会话，选择一个私人目录**

```text
$knowledge 在 ~/Documents/MyKnowledge 创建个人知识库，
并设为跨项目默认库。
```

打开返回目录里的 `Home.md` 就能看到知识库首页。如果已经建过库，直接绑定原目录即可。

## 试一试

**先记下来。** 写一段自己的理解，再发送这条消息。

```text
$knowledge 保存我上一段的原话，找找相关的旧笔记。
如果有联系，请把两页连起来，写清原因。
```

**再回头看。** 换到另一个有权读取该目录的项目，把「读书打卡」换成刚才的关键词。

```text
$knowledge 找出我对读书打卡的原话。只查阅，不写入。
```

普通聊天不会自动入库。只有主动调用 `$knowledge` 并明确要求保存时，才会收录指定内容。

## 接入 Obsidian

选择「管理仓库 → 打开本地仓库」，打开 `MyKnowledge`。Codex 和 Obsidian 共用同一套 Markdown 文件，无需插件。

从 [Home.md](examples/Home.md) 进入[主题页](examples/Knowledge/K0003-幸存者偏差.md)，可以回看[当时的原话](examples/Entries/E0004.md)。如果后来改变了看法，也能[对照更正前后的记录](examples/Knowledge/K0001-室外泛化.md)。写在「我的手记」里的文字会在更新时保留。

## 常见问题

<details>
<summary>换个项目后，为什么能找到笔记却不能写入？</summary>

默认库只记录位置和标识。请在新项目中选择「编辑项目 → 添加文件夹」，添加知识库目录。命令行用户也可以这样启动 Codex。

```sh
codex --add-dir "$HOME/Documents/MyKnowledge"
```

普通网页聊天无法仅凭这个技能访问本机目录。

</details>

<details>
<summary>如何切换、迁移或解除默认库？</summary>

从 v0.1.0 升级可直接绑定原库。移动目录后按新路径重新绑定。已有的普通 Markdown 文件不会自动导入。

- `$knowledge 显示当前知识库的完整路径。`
- `$knowledge 把已有的 ~/Documents/MyKnowledge 设为默认知识库。`
- `$knowledge 这次只查 ./LabNotes，不改变默认库。`
- `$knowledge 解除默认库绑定，保留所有笔记。`

</details>

<details>
<summary>能逐字核对原话吗？笔记会上传吗？</summary>

聊天里的原话由模型转录。需要逐字核对时，把选中的文字保存为 UTF-8 纯文本文件，让 Codex 用技能直接读取并核对。

脚本不上传笔记。Codex 读到的内容可能进入模型上下文。请把私人知识库放在公开仓库之外。

</details>

## 参与开发

<details>
<summary>本地测试与开发文档</summary>

脚本只依赖 Python 标准库，测试使用独立临时目录。

```sh
git clone https://github.com/FanboZhao/knowledge-skill.git
cd knowledge-skill
python3 -B -m unittest discover -s tests -v
```

[设计与示例](DESIGN.md) · [技能规则](skills/knowledge/SKILL.md) · [命令与故障恢复](skills/knowledge/references/operations.md)

</details>

[版本说明](https://github.com/FanboZhao/knowledge-skill/releases/tag/v0.2.0) · [MIT 许可](LICENSE)
