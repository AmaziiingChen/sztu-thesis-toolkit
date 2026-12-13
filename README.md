# SZTU 论文与过程文档工具包

把深圳技术大学本科毕业论文和 7 套过程文档的模板交给 Agent。用户提供正文、数据和图片，Agent 按 skill 流程生成 PDF；任务书还可生成可编辑的 Word。

> 桌面端应用：**[SZTU 文档工作台（SZTU Docs Studio）](https://docs.amaziiiing.com/)** —— 面向深圳技术大学（SZTU）本科生的本地优先毕业论文与过程文档工具（内置编译环境，支持 Windows / macOS，官网下载：<https://docs.amaziiiing.com/>）。

覆盖 8 种文档：

| 文档 | 输入 | 输出 |
| --- | --- | --- |
| 毕业论文 | `thesis/content/` 的 `.tex` | `thesis/sztuthesis_main.pdf` |
| 开题报告 | JSON | `main.pdf` |
| 任务书（含 2027 届新模板） | JSON | `main.pdf`、`task-book.docx` |
| 中期检查 | JSON | `main.pdf` |
| 指导教师评审表 | JSON | 单页 `main.pdf` |
| 评阅教师评审表 | JSON | 单页 `main.pdf` |
| 答辩记录 | JSON | 单页 `main.pdf` |
| 成绩评定表 | JSON | 单页 `main.pdf` |

主要面向中文 Windows；模板和脚本不绑定某个 Agent。

## 一分钟安装

把下面这段话完整发给你的 Agent：

```text
https://github.com/AmaziiingChen/sztu-thesis-toolkit

帮我安装这个仓库里的 skills/sztu-thesis-toolkit Skill。
```

也可以直接运行：

```powershell
npx --yes skills add AmaziiingChen/sztu-thesis-toolkit --skill sztu-thesis-toolkit --agent '*' -g --copy -y
```

安装后用 `npx skills list -g` 确认列表里有 `sztu-thesis-toolkit`，再重新加载 Skill。

## 两种使用方式

### 1. 作为 skill 安装（普通用户）

`skills/sztu-thesis-toolkit/` 是分发给 Agent 的只读 skill，包含流程、脚本和模板资产。把它放进所用 Agent 的 skills 目录，然后让 Agent 在当前工作目录初始化项目。

- 不同 Agent 的 skills 目录不同，按该 Agent 的文档放置；
- 首次使用时，Agent 在当前工作目录运行 `init_workspace.py`，生成 `tools/` 和要做的文档目录；只做一类文档可加 `--doc`；
- 之后的编辑、编译和 PDF 都留在当前工作目录。

### 2. 作为开发源（维护者）

克隆整个仓库用于修改模板、schema 或脚本。根目录的 `thesis/`、`templates/` 是开发源；`skills/sztu-thesis-toolkit/` 是唯一实现。`.agents/skills/sztu-thesis-toolkit/` 只是发现指针，不包含脚本副本。

## 仓库结构

```text
sztu-thesis-toolkit/
├─ AGENTS.md                     # 仓库级规则
├─ README.md
├─ LICENSE / NOTICE.md / requirements.txt / .gitignore
├─ .agents/
│  └─ skills/sztu-thesis-toolkit/
│     └─ SKILL.md                # 仅发现指针，指向 skills/ 下的唯一实现
├─ thesis/                       # 开发源：论文工程
├─ templates/                    # 开发源：common + 7 套过程文档
├─ docs/                         # 仓库级说明
├─ tests/                        # 契约回归测试（stdlib unittest）
├─ tools/                        # 维护脚本：资产同步、overlay
├─ .github/workflows/            # 静态 CI
└─ skills/
   └─ sztu-thesis-toolkit/       # 可分发的只读 skill
      ├─ SKILL.md                # 用户侧 Agent 入口
      ├─ references/
      ├─ scripts/
      │  ├─ init_workspace.py    # 在当前项目目录初始化
      │  ├─ check_env.py
      │  ├─ render.py
      │  ├─ check_delivery.py
      │  ├─ check_profile.py
      │  ├─ test_all.py          # 仓库本地验收，不复制到用户工作区
      │  └─ validate_fixtures.py
      └─ assets/
         ├─ thesis/              # 复制到工作区的论文模板
         ├─ templates/           # 复制到工作区的过程文档模板
         └─ workspace/           # 工作区 README / .gitignore 等
```

`skills/sztu-thesis-toolkit/assets/thesis/` 和 `assets/templates/` 由 `tools/sync_skill_assets.py` 生成，不是手工快照；`assets/workspace/` 是固定的工作区文件。修改根目录 `thesis/` 或 `templates/` 后：

```powershell
# 仅当改动落在 overlay 覆盖的文件，且 overlay 已同步更新时：
python tools/sync_skill_assets.py --refresh-bases
python tools/sync_skill_assets.py --write
python tools/sync_skill_assets.py --check
```

有意改写（分发版路径、交付范围声明等）放在 `tools/skill-overlays/`，不要直接改 `assets/`。
每个 overlay 基于源文件的哈希记录在 `tools/skill-overlays.bases.json`；源文件改动
而 overlay 未更新时，`--check` 会报告“overlay 基线过期”。基线过期时 `--write`
会拒绝覆盖，避免用旧 overlay 生成新资产。

## 使用 skill

把 `skills/sztu-thesis-toolkit/` 放进 Agent 的 skills 目录后，在对话中：

1. 首次使用，或需要补齐 `tools/` 与文档目录时，在当前项目目录运行初始化；只做一类文档加 `--doc`：

   ```powershell
   python "<skill-dir>/scripts/init_workspace.py" --doc task-book
   ```

   `<skill-dir>` 是 `SKILL.md` 所在目录。

2. 初始化后，所有命令都在当前工作目录运行：

   ```powershell
   python tools/check_env.py
   python tools/render.py --doc thesis
   ```

3. 过程文档：

   ```powershell
   python tools/render.py --doc proposal --data work\proposal.json --out work\proposal --overwrite
   python tools/check_delivery.py --doc proposal --pdf work\proposal\main.pdf --json work\proposal.json
   ```

初始化只补齐缺少的文件，已有内容保留。从旧工作区使用新版任务书时，在新目录初始化 `--doc task-book`，再用 `--data` 指向原数据。新版选题字段和 Word 导出依赖见 [过程文档说明](skills/sztu-thesis-toolkit/references/process-docs.md#任务书-task-book)。

`SKILL.md` 里有完整的论文/过程文档流程、字段约定、交付门禁和中文检查命令。`references/` 是展开说明。

## 开发源命令

在仓库根目录运行（用于维护模板和脚本）：

```powershell
python -m pip install -r requirements.txt
python skills/sztu-thesis-toolkit/scripts/check_env.py
python skills/sztu-thesis-toolkit/scripts/render.py --doc thesis
python skills/sztu-thesis-toolkit/scripts/validate_fixtures.py
python -m unittest discover -s tests -p "test_*.py" -v
python tools/sync_skill_assets.py --check
```

`tests/` 是仓库级契约测试，检查四张评审表只接受各自字段；它不随 skill 复制到用户工作区。`validate_fixtures.py` 校验 fixture 是否符合 schema，`sync_skill_assets.py --check` 校验分发资产与开发源、overlay 基线是否一致。

Windows 上请确认装包和运行脚本使用同一个 Python 解释器；如果 `python` 不在 PATH，Agent 应直接调用可用的解释器。

本地端到端（8 类文档，需要商业字体和 TeX Live）：

```powershell
python skills/sztu-thesis-toolkit/scripts/test_all.py
```

它会在临时目录初始化工作区、跑环境检查和 fixture 校验、编译 8 类文档；成功自动删除临时目录，失败保留并打印路径。它只用于仓库开发和本地验收，`init_workspace.py` 不会把它复制进用户工作区。GitHub Actions 跑脚本编译、工具分类检查、CLI/渲染器 `--help` 快速验证、schema/fixture 和资产一致性；8 类文档的完整编译在本地执行。

## 字体

论文需要宋体、黑体、楷体、华文中宋、Times New Roman；任务书另需华文行楷（`STXINGKA.TTF`），中期检查另需方正小标宋简体（常见 `方正小标宋简体.ttf`）。

缺字体时：

```powershell
python thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"
```

成功后会把目录记到 `thesis/sztu-fonts.local.json`，7 套过程文档也会读取；也可以把合法字体放到工作区根目录的 `fonts.local/`。字体会被 XeLaTeX 逐个试加载，缺字体时模板停止编译，不会自动替换。商业字体不随仓库分发。

## 检查范围

自动检查覆盖编译、页数、文本层、占位词、citation 定义和跨文档 metadata 冲突；内容正确性、GB/T 7714 格式和学校验收仍需人工确认。至少目检 1 页 150 DPI 中文密集页。

## 许可

GPL-3.0，见 `LICENSE`。来源与再分发说明见 `NOTICE.md`。

