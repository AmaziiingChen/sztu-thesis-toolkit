---
name: sztu-thesis-toolkit
description: 把用户提供的正文排版为深圳技术大学本科毕业论文或 7 套过程文档并编译 PDF。适用于中文 Windows、用户只给文字、需要 LaTeX→PDF 的场景；不生成 Word。
---

# 深圳技术大学论文排版 Skill

本仓库只有一种输出：**编译成功的 PDF**。用户给正文/数据，Agent 负责填入正确的输入文件、调用管线、检查结果。

## 路径约定

- 仓库根目录：包含 `AGENTS.md`、`thesis/`、`templates/`、`.agents/`。
- 论文工作目录：`thesis/`。
- 7 套过程文档：`templates/<doc>/`。
- 统一入口：`.agents/skills/sztu-thesis-toolkit/scripts/render.py`；环境检查：同目录 `check_env.py`；交付门禁：同目录 `check_delivery.py`；跨文档 metadata 一致性（可选）：同目录 `check_profile.py`。

以下命令默认在**仓库根目录**运行。

## 一、先检查环境

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py
```

它会检查 Python 3.10+、`xelatex`、`bibtex`、`kpsewhich`、`latexmk`、`pdfinfo`、`pdftotext`、`pdftoppm`、LaTeX 宏包、`python-docx`、`Pillow`，并逐套检查论文和 7 套过程文档的字体。

- 缺 Python 包：`py -3 -m pip install -r requirements.txt`
- 缺 TeX Live：安装后把 `xelatex`、`bibtex`、`kpsewhich`、`pdfinfo` 所在目录加入 PATH
- 缺字体：`py -3 thesis/scripts/check_fonts.py --font-dir "字体目录"`，或把合法字体放到仓库根目录的 `fonts.local/`；成功后会记住目录，过程文档也使用
- 不要把其他字体替代宋体、黑体、楷体、华文中宋、Times New Roman、华文行楷、方正小标宋简体；模板在缺字体时会停止编译
- `pdfinfo` 缺少时四张单页表会直接报错，不会把未验证的 PDF 当成功结果

## 二、判断文档类型

| 用户要做 | `--doc` | 输入 |
| --- | --- | --- |
| 毕业论文 | `thesis` | `thesis/content/*.tex` |
| 开题报告 | `proposal` | JSON |
| 任务书 | `task-book` | JSON |
| 中期检查 | `midterm` | JSON |
| 指导教师评审表 | `advisor-review` | JSON |
| 评阅教师评审表 | `reviewer-review` | JSON |
| 答辩记录 | `defense-record` | JSON |
| 成绩评定表 | `grade-assessment` | JSON |

不确定字段时，先读 `templates/<doc>/schema/` 和 `templates/<doc>/fixtures/normal.json`；不要猜字段名。

## 三、论文流程

1. 读 `references/thesis.md`；
2. 只改 `thesis/content/`、`thesis/thesis-references.bib`、`thesis/images/`；
3. 运行：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc thesis
```

4. 检查 `thesis/sztuthesis_main.pdf`：页数、目录、参考文献、中文封面；
5. 跑交付门禁：

   ```powershell
   py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc thesis --pdf thesis/sztuthesis_main.pdf
   ```

6. 不要手改 PDF、`.bbl`、`.aux`、`.toc`；不要改 `thesis/SZTUthesis.cls` 来迁就正文。

## 四、过程文档流程

1. 读 `references/process-docs.md`；顶层只能是 `schema_version`、`metadata`、`sections`，没有 `student`/`document`/`content` 分组；
2. 按 `templates/<doc>/schema/` 把用户文字转成 JSON，写到 `work/<doc>.json`；
3. 可先用 `--no-compile` 跑一遍结构校验；
4. 运行：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite
```

5. 跑交付门禁：

   ```powershell
   py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
   ```

   四张单页表如果是有意留白供手写，加 `--allow-blank-form`。

6. 检查输出 `main.pdf` 的页数和字段。

评审表、答辩记录、成绩评定表必须单页；溢出时缩短内容，不要缩字号，也不要改 `spec/layout.json`。`comments` 默认为空数组，留白给教师手写，不是必须由 Agent 填评语。

## 五、中文与交付检查

编译成功后先跑交付门禁；它检查 PDF 存在、页数、单页表页数、文本层、源数据/schema、封面占位和 citation：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf <pdf> --json <json>
```

citation 检查默认读 PDF 同目录同名 `.log`（`.blg` 也自动读）；日志不在旁边时用 `--log <path>`。它只拦未定义 citation key、BibTeX 找不到条目或打不开数据库文件；未使用条目、空字段只提示不失败，GB/T 7714 格式仍需人工/学校检查。

跨文档 metadata 是可选项，不强制单一 profile，也不改任何 JSON。需要查论文与过程文档的 `title/student_name/student_id/college/major/advisor` 是否一致时：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_profile.py --json work\proposal.json --json work\task-book.json --thesis-info thesis/content/info.tex
```

只比较各方都有的字段；有冲突返回 1，不自动合并。它不能证明内容正确；通过后仍要目检：

```powershell
pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
py -3 thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
```

- 先打开 PNG 亲眼看中文密集页；`pdftotext` 能提取中文，不等于字形正确；
- 至少把 1 页中文密集内容渲染成 150 DPI 图片；没逐页检查就明确说“未逐页检查”；
- 交付时写清：文档类型、输出 PDF 路径、页数、哪些检查做了、哪些没做；
- 学校/导师的最终验收不由本工具完成，不要声称已经通过。
- 修改 schema/fixture 后先运行 `py -3 .agents/skills/sztu-thesis-toolkit/scripts/validate_fixtures.py`。

## 六、失败处理

- 先看日志第一个错误，不要连续重试；
- 缺字体：修环境，不替换字体；
- 单页表溢出：删减/压缩文字，不缩字号；
- 找不到字段：查 schema 和 `normal.json`，不要改渲染器。

## 七、参考文档

| 文件 | 内容 |
| --- | --- |
| `references/thesis.md` | 论文内容文件、编译链、字体与常见错误 |
| `references/process-docs.md` | 7 套文档字段、JSON 示例、单页规则 |
| `references/environment.md` | Python/TeX/字体安装与路径 |
| `references/troubleshooting.md` | 常见报错与处理顺序 |
