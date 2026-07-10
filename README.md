# Daily Shutdown Draft：每日收尾草稿 Skill

[简体中文](README.md) | [English](README.en.md)

`Daily Shutdown Draft` 是一个可安装的 Codex skill，并附带可选的 Raycast Script Command。它会根据当天的 Git 元数据、Obsidian 笔记路径和训练日志路径，生成一份可继续补充的每日研究收尾草稿。

采集器只读取 Git 分支、提交、工作树状态，以及文件路径和修改时间；不会读取笔记正文、日志正文、密钥、浏览器数据或其他未纳入范围的个人目录。

## 会生成什么

默认检查以下范围：

- `~/Desktop/paper/code`
- `~/workspace/papers/code`
- `~/workspace/records` 中当天修改的 Obsidian 笔记路径

默认输出位置：

```text
~/workspace/records/ai知识库/每日收尾/YYYY-MM-DD-Daily-Shutdown-Draft.md
```

草稿包含：

- 当天有提交或未提交改动的仓库、分支与工作树状态；
- 当天修改的 Obsidian 笔记链接；
- 当天修改的日志类文件路径；
- “已完成工作、证据与解释、风险、明日最小行动、需要沉淀的知识”等待填写区。

## 安装为 Codex Skill

### 方式一：让 Codex 根据本 README 安装（推荐）

在 Codex 中直接发送下面这段话：

```text
请阅读 https://github.com/luxiaogen/Daily-Shutdown-Draft-skill/blob/main/README.md，
并按其中说明将 daily-shutdown-draft 安装到 ~/.codex/skills/daily-shutdown-draft。
如果目标目录已存在，请先展示差异并征求我的确认，不要直接覆盖。
```

这适合希望由 Codex 先阅读仓库 README、确认目录结构和安装路径后再安装的场景。

### 方式二：命令行直接安装

```bash
git clone https://github.com/luxiaogen/Daily-Shutdown-Draft-skill.git \
  ~/.codex/skills/daily-shutdown-draft
```

安装后重启 Codex，然后在对话中这样调用：

```text
使用 $daily-shutdown-draft 创建今天的每日收尾草稿。
```

### 更新已安装的 Skill

```bash
git -C ~/.codex/skills/daily-shutdown-draft pull --ff-only
```

## 在终端中使用

建议先预演。预演只报告将要采集的范围和输出位置，不会创建笔记：

```bash
python3 scripts/collect_daily_shutdown.py --dry-run
```

确认范围后，创建当天的 Obsidian 草稿：

```bash
python3 scripts/collect_daily_shutdown.py
```

指定日期，或将范围缩小到一个项目：

```bash
python3 scripts/collect_daily_shutdown.py \
  --date 2026-07-10 \
  --project-root ~/Desktop/paper/code/baseline/LoDA_ICML2026 \
  --notes-root ~/workspace/records \
  --dry-run
```

除非显式加上 `--force`，采集器不会覆盖当天已经存在的草稿。

## 添加到 Raycast

1. 在 Raycast 中打开 **Extensions -> Script Commands -> Add Script Directory**。
2. 选择已克隆 skill 的 `scripts/` 目录。
3. 搜索并运行 **Daily Shutdown Draft**。
4. 先选择 **Preview**，确认范围无误后再选择 **Create Obsidian note**。

Raycast 命令与终端脚本使用同一套默认范围；只有选择 `Create Obsidian note` 时才会写入 Obsidian。

## 验证

项目只依赖 Python 标准库：

```bash
python3 -m unittest discover -s tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```
