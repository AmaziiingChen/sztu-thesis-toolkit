# 常见问题

## 先看第一个错误

编译失败时不要连续重跑。先看日志里的第一个 `!` 或 `Error`，修完再跑。

## 找不到 xelatex / bibtex / kpsewhich / pdfinfo

- 安装 TeX Live（完整安装通常自带全部工具）；
- 把 `xelatex`、`bibtex`、`kpsewhich`、`pdfinfo` 所在目录加入 PATH；
- 重开终端后运行 `py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py`。

`pdfinfo` 是必需项：四张单页表要靠它确认页数。缺少时不会删除已生成的 PDF，而是直接报错，不要把该 PDF 当成功结果。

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
