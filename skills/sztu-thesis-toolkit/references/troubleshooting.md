# 常见问题

## 先看第一个错误

编译失败时不要连续重跑。先看日志里的第一个 `!` 或 `Error`，修完再跑。

## latexmk 第一轮报 `Missing input file '...toc'` / `Missing bbl file`

这是正常的中途提示，不是失败：第一轮还没有生成目录和参考文献，后面的轮次会补上。判断成败看最终退出码和 PDF，不要因为这几行就中断或手工造 `.toc`/`.bbl`。

## 找不到 xelatex / bibtex / kpsewhich / pdfinfo / pdftotext / pdftoppm

- 安装 TeX Live（完整安装通常自带全部工具）；
- 把 `xelatex`、`bibtex`、`kpsewhich` 所在目录加入 PATH；
- Poppler 的 `pdfinfo`、`pdftotext`、`pdftoppm` 单独安装；Windows 可用 Poppler for Windows 并把 `bin` 加入 PATH；
- 重开终端后运行 `python tools/check_env.py`（只查一类文档用 `--doc <doc>`）。

`pdfinfo` 是所有文档的必需项：交付门禁靠它确认页数，四张单页表还要求正好 1 页。`pdftotext` 用于文本层/占位/citation 检查，`pdftoppm` 用于 150 DPI 目检和 CJK 字形门禁。缺少时不会把未验证的 PDF 当成功结果。

## `python` / `py -3` 指向了错误的解释器

文档默认写 `python`，便于在不同 Agent 环境和 venv/conda 中使用。Windows 上如果只有 Python Launcher，可把 `python` 换成 `py -3`；但 `py -3` 可能绕过当前虚拟环境，导致装包和运行脚本不是同一个解释器。先确认 `python -c "import sys; print(sys.executable)"` 与装包用的解释器一致。

## 缺字体

```
Required font ... is missing
Font substitution is forbidden.
```

处理：

1. 运行 `python tools/check_env.py`；只查一类文档用 `python tools/check_env.py --doc <doc>`；
2. 看缺的是论文 5 类字体、任务书的华文行楷，还是中期检查的方正小标宋简体；
3. 安装对应字体，或把合法字体放到项目根目录 `fonts.local/`，或用：

   ```powershell
   python thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"
   ```

   成功后 `thesis/sztu-fonts.local.json` 会记住该目录，7 套过程文档也会使用它；
4. 重新编译。

不要改 `SZTUthesis.cls` 换字体，也不要用其他字体替代。

## 单页表溢出

```
SINGLE_PAGE_OVERFLOW
```

评审表/答辩记录/成绩评定表必须单页。删减文字、压缩表格内容、调整换行；不要缩字号，不要改 `spec/layout.json`。

## 中文显示为空白/方框

- 先确认字体检查通过；
- 用 `pdftotext` 只能证明有文本层，不能证明字形正确；
- 把中文密集页渲染成 150 DPI PNG 看一眼，再跑完整字形门禁：

  ```powershell
  # 论文
  pdftoppm -f 1 -l 1 -r 150 -png thesis/sztuthesis_main.pdf work\check-thesis
  python thesis/scripts/validate_cjk_render.py thesis/sztuthesis_main.pdf

  # 过程文档
  pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
  python thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
  ```

  `validate_cjk_render.py` 会把整份 PDF 光栅化后逐页比对，页数多时较慢；只跑 `pdftoppm` 是快速目检，不能代替完整门禁。

- 仍然异常时报告字体/渲染器问题，不要用其他字体硬替。

## 交付门禁失败

`check_delivery.py` 的失败项按顺序处理：

- `PDF 不存在`：先跑 `render.py`；
- `页数` 或 `单页表必须 1 页`：单页表缩短内容，非单页文档检查是否编译完整；
- `PDF 含占位/示例文字`：替换封面“填写姓名”等硬占位、示例姓名/学号/学院；论文还要查 `thesis/content/*.tex`；
- `含可能未完成词` 只是软提示：`待定`、`暂无`、`待确认`、`张三` 等正常写作可能出现；确认无误可忽略，只有 `--strict-placeholders` 才失败；
- `schema ...`：按 `templates/<doc>/schema/` 修正 JSON，不要改 schema 迁就数据；
- `未定义 citation ...`：检查正文 `\cite{key}` 与 `thesis/thesis-references.bib` 是否拼写一致；`.log` 显示 `Citation ... undefined`、`.blg` 显示 `I didn't find a database entry` 都是同一个问题。门禁默认读 PDF 旁同名 `.log`/`.blg`；日志在别处时加 `--log <path>`。未使用条目、空字段只提示，不会让门禁失败；
- `文本层过短/没有可提取文本`：检查字体嵌入和 PDF 是否空白；
- `comments 为空` 只是提示：如果是有意留白手写，加 `--allow-blank-form`；答辩记录没有 `comments`，不会出现这条提示。

门禁通过只说明这些自动项没发现问题，不说明内容正确；仍要目检 150 DPI 中文页。

## 跨文档 metadata 不一致

`check_profile.py` 只比较 `title`、`student_name`、`student_id`、`college`、`major`、`advisor` 这些各方都有的字段；论文从 `thesis/content/info.tex` 读取对应值。它不会自动合并或改写 JSON：先确认哪份文档是准的，再手工改其余文档。缺字段不报错，只有同一字段出现不同值才失败。

## 输出还是旧 PDF

- `render.py` 和 `build_thesis.py` 在编译前会删掉旧 PDF；
- proposal/task-book/midterm 的 LaTeX 渲染器编译失败时会删掉本次半成品 PDF；四张单页表则保留本次 PDF 供检查，并提示“不要作为交付结果”；
- 如果绕过这些入口直接跑 `xelatex`，请自己确认时间戳，不要把旧 PDF 当新结果交付。

## `--no-compile` 后没有 PDF

这是预期行为：只生成 TeX，不编译；如果输出目录里已有旧 `main.pdf`，`render.py` 会把它改名为 `main.previous.pdf`，并明确提示“不得作为本次结果”。去掉 `--no-compile` 再跑，或直接打开 `main.tex` 检查。

## 路径含空格/中文

- 用引号包住路径；
- 优先把仓库放在普通英文路径下；
- 不要手工拼接 shell 命令；用 `render.py` 传参数。

## 找不到字段 / JSON 校验失败

- 先运行 `python tools/validate_fixtures.py`，确认 fixtures 与 schema 一致；
- 再看 `templates/<doc>/schema/` 和 `templates/<doc>/fixtures/normal.json`；
- 顶层只能是 `schema_version`、`metadata`、`sections`，没有 `student`/`document`/`content` 分组；
- 不要猜，也不要改渲染器来适配猜出来的字段名。

## 没有 `build.sh`

仓库只保留 `thesis/scripts/build_thesis.py`（Windows 用 `py -3`），不维护 bash 入口。用：

```powershell
python thesis/scripts/build_thesis.py
```

## 权限/覆盖

- 覆盖输出前确认目录；
- 不删除用户已有文件；
- `--overwrite` 只用于明确的测试输出目录。


