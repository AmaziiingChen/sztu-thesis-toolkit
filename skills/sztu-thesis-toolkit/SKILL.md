---
name: sztu-thesis-toolkit
description: 把用户提供的正文、数据和图片排成深圳技术大学本科毕业论文、开题报告、任务书、中期检查、指导教师评审表、评阅教师评审表、答辩记录与成绩评定表的 PDF。任务书也可导出可编辑的 Word，支持 2027 届新版选题信息。用户要求生成或修改这些文档时使用。
---

# 深圳技术大学论文排版

## 一、开始

如果 `tools/` 不存在，或缺少要做的文档目录，运行：

```powershell
python "<skill-dir>/scripts/init_workspace.py" --doc <doc>
```

只做一类文档时加 `--doc`，例如 `--doc task-book`；不加会复制论文和 7 套过程文档。初始化只补齐缺少的部分，不覆盖已有文件。`<skill-dir>` 是本 `SKILL.md` 所在目录。用户指定其他目录时，加 `--workspace "D:\my-thesis"`。

## 二、环境检查

```powershell
python tools/check_env.py
```

只做一类文档时可以缩小范围，例如 `python tools/check_env.py --doc thesis`。它检查 Python 3.10+、`xelatex`、`bibtex`、`kpsewhich`、`pdfinfo`、`pdftotext`、`pdftoppm`、LaTeX 宏包、`Pillow`、`jsonschema`、`referencing`。字体检查默认逐套检查论文和 7 套过程文档，`--doc` 时只查该类。

- 缺 Python 包：`python -m pip install -r requirements.txt`
- 缺 TeX Live：安装后把 `xelatex`、`bibtex`、`kpsewhich` 所在目录加入 PATH
- 缺 Poppler：安装 `pdfinfo`、`pdftotext`、`pdftoppm`；交付门禁和 CJK 检查都要用
- 缺字体：`python thesis/scripts/check_fonts.py --font-dir "字体目录"`，或把合法字体放到项目根目录的 `fonts.local/`；成功后会记住目录，过程文档也使用
- 不要把其他字体替代宋体、黑体、楷体、华文中宋、Times New Roman、华文行楷、方正小标宋简体；模板在缺字体时会停止编译

## 三、判断文档类型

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

资料不完整时，先完成明确给出的部分，集中列出缺失字段；影响交付的必填字段先向用户确认，不要编造或用占位符硬排。

## 四、论文流程

1. 读 `<skill-dir>/references/thesis.md`；
2. 只改 `thesis/content/`、`thesis/thesis-references.bib`、`thesis/images/`；
3. 运行：

```powershell
python tools/render.py --doc thesis
```

4. 检查 `thesis/sztuthesis_main.pdf`：页数、目录、参考文献、中文封面；
5. 跑交付门禁：

   ```powershell
   python tools/check_delivery.py --doc thesis --pdf thesis/sztuthesis_main.pdf
   ```

6. 不要手改 PDF、`.bbl`、`.aux`、`.toc`；不要改 `thesis/SZTUthesis.cls` 来迁就正文。

## 五、过程文档流程

1. 读 `<skill-dir>/references/process-docs.md`；顶层只能是 `schema_version`、`metadata`、`sections`，没有 `student`/`document`/`content` 分组；
2. 按 `templates/<doc>/schema/` 把用户文字转成 JSON，写到 `work/<doc>.json`；`work/*.json` 是源数据，会进版本控制，`work/<doc>/` 和 PDF 是生成物；
3. 可先用 `--no-compile` 跑一遍结构校验；
4. 运行：

```powershell
python tools/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite
```

5. 跑交付门禁：

   ```powershell
   python tools/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
   ```

   带 `comments` 栏的三张单页表如果是有意留白供手写，加 `--allow-blank-form`；它只跳过 `comments` 空白提示，其他错误照常失败。答辩记录没有 `comments`，无需这个参数。

6. 检查输出 `main.pdf` 的页数和字段。

任务书按 `metadata.graduation_year` 选择版式。2027 届起按新版分别填写选题性质、主要来源和题目拟定方式。封面题目交给渲染器测量并自动换行。需要 Word 或从旧工作区使用新版时，按 `<skill-dir>/references/process-docs.md` 的任务书流程操作。

评审表、答辩记录、成绩评定表必须单页；溢出时缩短内容，不要缩字号，也不要改 `spec/layout.json`。有 `comments` 栏的评审表与成绩表默认空数组，留白给教师手写。

## 六、中文与交付检查

编译成功后先跑交付门禁；它检查 PDF 存在、页数、单页表页数、文本层、源数据/schema、封面占位和 citation：

```powershell
# 论文
python tools/check_delivery.py --doc thesis --pdf thesis/sztuthesis_main.pdf

# 过程文档
python tools/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
```

citation 检查默认读 PDF 同目录同名 `.log`（`.blg` 也自动读）；日志不在旁边时用 `--log <path>`。它只拦未定义 citation key、BibTeX 找不到条目或打不开数据库文件；未使用条目、空字段只提示不失败，GB/T 7714 格式仍需人工/学校检查。

占位词分两档：封面占位、示例姓名/学号、`此处填写`、`关键词一` 等硬占位直接失败；`待定`、`暂无`、`待确认`、`张三` 等正常写作也可能出现的软提示只警告。只有明确要求“零占位”时才加 `--strict-placeholders`。

跨文档 metadata 是可选项，不强制单一 profile，也不改任何 JSON。需要查论文与过程文档的 `title/student_name/student_id/college/major/advisor` 是否一致时：

```powershell
python tools/check_profile.py --json work\proposal.json --json work\task-book.json --thesis-info thesis/content/info.tex
```

只比较各方都有的字段；有冲突返回 1，不自动合并。它不能证明内容正确；通过后仍要目检：

```powershell
# 论文：快速目检第 1 页；validator 会渲染全文做字形门禁
pdftoppm -f 1 -l 1 -r 150 -png thesis/sztuthesis_main.pdf work\check-thesis
python thesis/scripts/validate_cjk_render.py thesis/sztuthesis_main.pdf

# 过程文档
pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
python thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
```

- 先打开 PNG 亲眼看中文密集页；`pdftotext` 能提取中文，不等于字形正确；
- `validate_cjk_render.py` 会把整份 PDF 光栅化后逐页比对，页数多时较慢；`pdftoppm -f 1 -l 1` 只是快速目检；
- 至少把 1 页中文密集内容渲染成 150 DPI 图片；没逐页检查就明确说“未逐页检查”；
- 交付时写清：文档类型、输出 PDF 路径、页数、哪些检查做了、哪些没做；
- 学校/导师的最终验收不由本工具完成，不要声称已经通过；
- 修改 schema/fixture 后先运行 `python tools/validate_fixtures.py`。

## 七、失败处理

- 先看日志第一个错误，不要连续重试；
- 缺字体：修环境，不替换字体；
- 单页表溢出：删减/压缩文字，不缩字号；
- 找不到字段：查 schema 和 `normal.json`，不要改渲染器；
- 初始化只补齐缺少的部分，不覆盖已有文件；已有 `README.md` 等会保留，不会再整单失败。

## 八、参考文档

| 文件 | 内容 |
| --- | --- |
| `<skill-dir>/references/thesis.md` | 论文内容文件、编译链、字体与常见错误 |
| `<skill-dir>/references/process-docs.md` | 7 套文档字段、JSON 示例、单页规则 |
| `<skill-dir>/references/environment.md` | Python/TeX/字体安装与路径 |
| `<skill-dir>/references/troubleshooting.md` | 常见报错与处理顺序 |
