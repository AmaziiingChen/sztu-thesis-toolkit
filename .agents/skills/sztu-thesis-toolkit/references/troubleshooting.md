# 常见问题

## 先看第一个错误

编译失败时不要连续重跑。先看日志里的第一个 `!` 或 `Error`，修完再跑。

## latexmk 第一轮报 `Missing input file '...toc'` / `Missing bbl file`

这是正常的中途提示，不是失败：第一轮还没有生成目录和参考文献，后面的轮次会补上。判断成败看最终退出码和 PDF，不要因为这几行就中断或手工造 `.toc`/`.bbl`。

## 找不到 xelatex / bibtex / kpsewhich / pdfinfo

- 安装 TeX Live（完整安装通常自带全部工具）；
- 把 `xelatex`、`bibtex`、`kpsewhich`、`pdfinfo` 所在目录加入 PATH；
- 重开终端后运行 `py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py`。

`pdfinfo` 是必需项：四张单页表要靠它确认页数。缺少时不会删除已生成的 PDF，而是直接报错，不要把该 PDF 当成功结果。

## 命令里的 `py -3` 指向了错误的 Python

文档里的 `py -3` 是 Windows Python Launcher（启动器）写法。在 venv 或 conda 环境里，`py -3` 可能绕过当前环境；此时把 `py -3` 换成 `python`，并确保 `pip install -r requirements.txt` 和运行脚本用的是同一个解释器。

## 缺字体

```
Required font ... is missing
Font substitution is forbidden.
```

处理：

1. 运行 `py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py`；
2. 看缺的是论文 5 类字体，还是任务书的华文行楷 / 中期检查的方正小标宋简体；
3. 安装对应字体，或把合法字体放到仓库根目录 `fonts.local/`，或用：

   ```powershell
   py -3 thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"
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
- 把中文密集页渲染成 150 DPI PNG 看一眼：

  ```powershell
  pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
  py -3 thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
  ```

- 仍然异常时报告字体/渲染器问题，不要用其他字体硬替。

## 交付门禁失败

`check_delivery.py` 的失败项按顺序处理：

- `PDF 不存在`：先跑 `render.py`；
- `页数` 或 `单页表必须 1 页`：单页表缩短内容，非单页文档检查是否编译完整；
- `PDF 含占位/示例文字`：替换封面“填写姓名”等占位、示例姓名/学号/学院；论文还要查 `thesis/content/*.tex`；
- `schema ...`：按 `templates/<doc>/schema/` 修正 JSON，不要改 schema 迁就数据；
- `未定义 citation ...`：检查正文 `\cite{key}` 与 `thesis/thesis-references.bib` 是否拼写一致；`.log` 显示 `Citation ... undefined`、`.blg` 显示 `I didn't find a database entry` 都是同一个问题。门禁默认读 PDF 旁同名 `.log`/`.blg`；日志在别处时加 `--log <path>`。未使用条目、空字段只提示，不会让门禁失败；
- `文本层过短/没有可提取文本`：检查字体嵌入和 PDF 是否空白；
- `comments 为空` 只是提示：如果是有意留白手写，加 `--allow-blank-form`。

门禁通过只说明这些自动项没发现问题，不说明内容正确；仍要目检 150 DPI 中文页。

## 跨文档 metadata 不一致

`check_profile.py` 只比较 `title`、`student_name`、`student_id`、`college`、`major`、`advisor` 这些各方都有的字段；论文从 `thesis/content/info.tex` 读取对应值。它不会自动合并或改写 JSON：先确认哪份文档是准的，再手工改其余文档。缺字段不报错，只有同一字段出现不同值才失败。

## 输出还是旧 PDF

- `render.py` 和 `build_thesis.py` 在编译前会删掉旧 PDF；
- 过程渲染器编译失败时也会删掉本次生成的半成品 PDF；
- 如果绕过这些入口直接跑 `xelatex`，请自己确认时间戳，不要把旧 PDF 当新结果交付。

## `--no-compile` 后没有 PDF

这是预期行为：只生成 TeX，不编译。去掉 `--no-compile` 再跑，或直接打开 `main.tex` 检查。

## 路径含空格/中文

- 用引号包住路径；
- 优先把仓库放在普通英文路径下；
- 不要手工拼接 shell 命令；用 `render.py` 传参数。

## 找不到字段 / JSON 校验失败

- 先运行 `py -3 .agents/skills/sztu-thesis-toolkit/scripts/validate_fixtures.py`，确认 fixtures 与 schema 一致；
- 再看 `templates/<doc>/schema/` 和 `templates/<doc>/fixtures/normal.json`；
- 顶层只能是 `schema_version`、`metadata`、`sections`，没有 `student`/`document`/`content` 分组；
- 不要猜，也不要改渲染器来适配猜出来的字段名。

## 没有 `build.sh`

仓库只保留 `thesis/scripts/build_thesis.py`（Windows 用 `py -3`），不维护 bash 入口。用：

```powershell
py -3 thesis/scripts/build_thesis.py
```

## 权限/覆盖

- 覆盖输出前确认目录；
- 不删除用户已有文件；
- `--overwrite` 只用于明确的测试输出目录。
