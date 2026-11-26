# SZTU 论文与过程文档工具包

把深圳技术大学本科毕业论文和 7 套过程文档的 LaTeX 模板，做成一个可交给 Agent 使用的工程：

- 用户提供正文/数据；
- Agent 按 Skill 的指引填进模板；
- 运行一条命令；
- 得到编译好的 PDF。

**只做 LaTeX → PDF，不生成 Word。** 主要面向中文 Windows。

覆盖 8 种文档：

| 文档 | 输入 | 输出 |
| --- | --- | --- |
| 毕业论文 | `thesis/content/` 的 `.tex` | `thesis/sztuthesis_main.pdf` |
| 开题报告 | JSON | `main.pdf` |
| 任务书 | JSON | `main.pdf` |
| 中期检查 | JSON | `main.pdf` |
| 指导教师评审表 | JSON | 单页 `main.pdf` |
| 评阅教师评审表 | JSON | 单页 `main.pdf` |
| 答辩记录 | JSON | 单页 `main.pdf` |
| 成绩评定表 | JSON | 单页 `main.pdf` |

## 目录结构

```text
sztu-thesis-toolkit/
├─ AGENTS.md                     # 仓库级规则
├─ README.md
├─ LICENSE / NOTICE.md / requirements.txt / .gitignore
├─ .agents/
│  └─ skills/
│     └─ sztu-thesis-toolkit/
│        ├─ SKILL.md             # Agent 从这里开始
│        ├─ references/          # 论文、过程文档、环境、排错
│        └─ scripts/
│           ├─ check_env.py
│           ├─ check_delivery.py
│           ├─ check_profile.py  # 可选：跨文档 metadata 一致性
│           ├─ render.py
│           └─ validate_fixtures.py
├─ thesis/                       # 论文工作目录
│  ├─ SZTUthesis.cls / sztuthesis_main.tex / gbt7714*
│  ├─ content/ images/ scripts/ .vscode/
│  ├─ docs/                      # 版式、字体、包清单
│  └─ 写作与排版.md
├─ templates/                    # common + 7 套过程文档
└─ docs/                         # 仓库级说明
```

## 快速开始

需要：

- Python 3.10+
- TeX Live（`xelatex`、`bibtex`、`kpsewhich`、`pdfinfo`，推荐 `latexmk`）
- 论文：宋体、黑体、楷体、华文中宋、Times New Roman
- 任务书：另需华文行楷；中期检查：另需方正小标宋简体
- Python 包：`python-docx`、`Pillow`、`jsonschema`

在仓库根目录运行：

```powershell
py -3 -m pip install -r requirements.txt
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py
py -3 .agents/skills/sztu-thesis-toolkit/scripts/validate_fixtures.py
```

`py -3` 是 Windows 的 Python Launcher（启动器）写法；在 venv/conda 里请改用 `python`，否则可能装包和运行不是同一个解释器。

环境检查通过后：

```powershell
# 论文（编辑 thesis/content/ 之后）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc thesis

# 开题报告（示例数据）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc proposal --data templates\proposal\fixtures\normal.json --out work\proposal --overwrite

# 指导教师评审表（单页）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc advisor-review --data templates\advisor-review\fixtures\normal.json --out work\advisor-review --overwrite

# 交付门禁：检查页数、占位词、JSON schema、citation（用你自己的 work\<doc>.json，不要用 normal.json）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json

# 可选：检查多份文档的公共 metadata 是否一致（不改任何 JSON）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_profile.py --json work\<doc>.json --json work\<other>.json
```

`--doc` 可选：`thesis`、`proposal`、`task-book`、`midterm`、`advisor-review`、`reviewer-review`、`defense-record`、`grade-assessment`。

## 给 Agent 用

1. 读 `AGENTS.md`；
2. 读 `.agents/skills/sztu-thesis-toolkit/SKILL.md`；
3. 按文档类型选择 `references/` 中的对应说明；
4. 论文改 `thesis/content/`，过程文档按 `templates/<doc>/schema/` 生成 JSON；顶层只能是 `schema_version`/`metadata`/`sections`；
5. 用 `scripts/render.py` 编译，跑 `scripts/check_delivery.py` 检查页数/单页表/占位词/citation，再目检中文；改 schema/fixture 后先跑 `validate_fixtures.py`；多份文档可选用 `check_profile.py` 查 metadata 冲突。

## 字体

论文的华文中宋在 Windows 上通常是 `STZHONGS.TTF`，字体策略同时接受
`STZhongsong.ttf` 和 `STZHONGS.TTF`。任务书还要求华文行楷（`STXINGKA.TTF`），
中期检查要求方正小标宋简体（常见为 `方正小标宋简体.ttf`）。如果 `check_env.py` 报缺字体：

```powershell
py -3 thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"
```

成功后 `thesis/sztu-fonts.local.json` 会记住该目录，7 套过程文档也会读取它；
也可以把合法字体放到仓库根目录的 `fonts.local/`。字体检查通过后会生成
`thesis/sztu-fonts.local.tex`（含本机路径，不提交）。缺字体时模板会停止编译，不会自动替换。

## 验证边界

- `check_delivery.py` 只覆盖页数、单页表、文本层、占位词和 citation 定义完整性，不证明内容正确；citation 只拦未定义 key/BibTeX 缺失条目，不检查 GB/T 7714 格式；
- `check_profile.py` 只比较各方都有的 metadata 字段，不合并、不改写 JSON，也不证明内容正确；
- 自动检查只覆盖编译、页数、文本提取和字体可加载；
- `pdftotext` 能提取中文不等于字形正确，至少目检 1 页中文密集内容（150 DPI）；
- 学校/导师的最终验收不由本工具完成。

## 许可

GPL-3.0，见 `LICENSE`。来源与再分发说明见 `NOTICE.md`。
