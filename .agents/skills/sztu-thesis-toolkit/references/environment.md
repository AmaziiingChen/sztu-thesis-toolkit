# 环境参考

## 必需

- Python 3.10+
- TeX Live（或 MacTeX），且 PATH 中有：
  - `xelatex`：实际编译器；
  - `bibtex`：论文参考文献；
  - `kpsewhich`：检查 LaTeX 宏包是否存在；
  - `pdfinfo`：检查单页表页数。缺少时四张单页表会失败，不会把已生成的 PDF 当成功结果。
- LaTeX 宏包：`ctex`、`fontspec`、`xeCJK`、`tcolorbox`、`tabularray`、`tikz/pgf`、`geometry`。完整安装 TeX Live 最省事；最小安装缺包时 `check_env.py` 会报出缺哪一个。
- 字体：
  - 论文：宋体、黑体、楷体、华文中宋、Times New Roman 常规/粗体/斜体/粗斜体；
  - 任务书：另需华文行楷（Windows 常见文件名 `STXINGKA.TTF`）；
  - 中期检查：另需方正小标宋简体（Windows 常见安装名 `方正小标宋简体.ttf` 或 `FZXBSJW.TTF`）。
- Python 包：`python-docx`、`Pillow`、`jsonschema`。

可选：

- `latexmk`：论文自动决定 XeLaTeX/BibTeX 次数；没有时 `build_thesis.py` 用固定四步链。
- `pdftotext`、`pdftoppm`：提取中文和渲染 150 DPI 页面做目检。

## 安装

在仓库根目录：

```powershell
py -3 -m pip install -r requirements.txt
```

`py -3` 是 Windows Python Launcher（启动器）写法；在 venv 或 conda 里改用 `python`，并确认装包和运行脚本使用同一个解释器。

TeX Live 安装后确认：

```powershell
xelatex --version
bibtex --version
kpsewhich --version
pdfinfo -v
```

如果命令找不到，把 TeX Live 的 `bin\windows` 加入 PATH 后重开终端。

## 字体

先运行完整检查：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py
```

它会检查论文 5 类字体，也逐套运行 7 套过程文档的 `--check-fonts`。缺字体时按提示处理：

```powershell
# 指定已有字体目录；成功后会记住该目录，过程文档也会使用
py -3 thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"

# 或者把合法字体放到仓库根目录的 fonts.local/
```

检查通过后生成 `thesis/sztu-fonts.local.tex` 和 `thesis/sztu-fonts.local.json`，两者都含本机路径，不提交。

注意：

- 不能用其他字体替代宋体、黑体、楷体、华文中宋、华文行楷、方正小标宋简体；缺字体时模板停止编译。
- 商业字体不要从网络下载，也不要提交到仓库；让用户使用自己合法安装的字体，或把字体文件放进 `fonts.local/`。
- 本机装了 Office 时，`方正小标宋简体` 可能在 `%LOCALAPPDATA%\Microsoft\Windows\Fonts\`，华文行楷通常在 `C:\Windows\Fonts\`。
- 字体检查只证明“文件能被 XeLaTeX 加载”，不证明版式已验收。

## 统一检查

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_env.py
```

加 `--no-fonts` 可跳过字体检查（只检查 Python/TeX/宏包）。

## Schema 校验

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/validate_fixtures.py
```

它用 `jsonschema` 校验 7 套过程文档的 fixtures；修改 schema、fixture 或渲染器后先跑这一步。

## 交付门禁

编译完成后运行：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf <pdf> --json <json>
```

它检查 PDF 存在、页数、四张单页表是否 1 页、文本层、源数据/schema、封面占位词和 citation。citation 默认读 PDF 旁同名 `.log`/`.blg`，只拦未定义 key/BibTeX 缺失条目；日志在别处时加 `--log <path>`。四张单页表如果是有意留白手写，加 `--allow-blank-form`。多份文档可选用 `check_profile.py` 查公共 metadata 冲突。它不能证明内容正确；通过后仍要目检 150 DPI 中文页。

## 目录

- 论文工作目录：`thesis/`
- 过程文档：`templates/`
- 输出：`work/`
- 字体本地目录：`fonts.local/`
