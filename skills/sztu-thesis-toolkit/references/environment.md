# 环境参考

## 必需

- Python 3.10+
- TeX Live（或 MacTeX），且 PATH 中有：
  - `xelatex`：实际编译器；
  - `bibtex`：论文参考文献；
  - `kpsewhich`：检查 LaTeX 宏包是否存在；
  - `pdfinfo`：检查所有文档的页数，缺少时交付门禁无法验证；
  - `pdftotext`：交付门禁检查文本层、占位词和 citation；缺少时门禁失败；
  - `pdftoppm`：CJK 字形门禁和 150 DPI 目检。
- LaTeX 宏包：`ctex`、`fontspec`、`xeCJK`、`geometry`、`graphicx`、`xcolor`、`amsmath`、`amssymb`、`booktabs`、`longtable`、`array`、`multirow`、`makecell`、`caption`、`subcaption`、`float`、`enumitem`、`fancyhdr`、`titlesec`、`setspace`、`hyperref`、`tcolorbox`、`tabularray`、`tikz/pgf`、`ntheorem`、`titletoc`、`lastpage`。完整安装 TeX Live 最省事；最小安装缺包时 `check_env.py` 会报出缺哪一个。
- 字体：
  - 论文：宋体、黑体、楷体、华文中宋、Times New Roman 常规/粗体/斜体/粗斜体；
  - 任务书：另需华文行楷（Windows 常见文件名 `STXINGKA.TTF`）；
  - 中期检查：另需方正小标宋简体（Windows 常见安装名 `方正小标宋简体.ttf` 或 `FZXBSJW.TTF`）。
- Python 包：`Pillow`、`jsonschema`、`referencing`；不依赖 `python-docx`。

可选：

- `latexmk`：论文自动决定 XeLaTeX/BibTeX 次数；没有时 `build_thesis.py` 用固定四步链。

## 安装

在项目根目录：

```powershell
python -m pip install -r requirements.txt
```

命令都在项目根目录执行。Windows 上如果 `python` 不可用，用 `py -3` 代替，并确认装包和运行脚本使用同一个解释器。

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
python tools/check_env.py
```

只做某一类文档时：

```powershell
python tools/check_env.py --doc thesis
python tools/check_env.py --doc proposal
```

它会检查通用工具/宏包和 Python 包；字体按 `--doc` 只查该类，缺省逐套运行论文和 7 套过程文档的 `--check-fonts`。缺字体时按提示处理：

```powershell
# 指定已有字体目录；成功后会记住该目录，过程文档也会使用
python thesis/scripts/check_fonts.py --font-dir "C:\你的字体文件夹"

# 或者把合法字体放到项目根目录的 fonts.local/
```

检查通过后生成 `thesis/sztu-fonts.local.tex` 和 `thesis/sztu-fonts.local.json`，两者都含本机路径，不提交。

注意：

- 不能用其他字体替代宋体、黑体、楷体、华文中宋、华文行楷、方正小标宋简体；缺字体时模板停止编译。
- 商业字体不要从网络下载，也不要提交到仓库；让用户使用自己合法安装的字体，或把字体文件放进 `fonts.local/`。
- 本机装了 Office 时，`方正小标宋简体` 可能在 `%LOCALAPPDATA%\Microsoft\Windows\Fonts\`，华文行楷通常在 `C:\Windows\Fonts\`。
- 字体检查只证明“文件能被 XeLaTeX 加载”，不证明版式已验收。

## 统一检查

```powershell
python tools/check_env.py
```

加 `--no-fonts` 可跳过字体检查（只检查 Python/TeX/宏包）；只做某一类文档时用 `--doc <doc>` 缩小范围。

## Schema 校验

```powershell
python tools/validate_fixtures.py
```

它用 `jsonschema` 校验 7 套过程文档的 fixtures；修改 schema、fixture 或渲染器后先跑这一步。

## 交付门禁

编译完成后运行：

```powershell
# 论文
python tools/check_delivery.py --doc thesis --pdf thesis/sztuthesis_main.pdf

# 过程文档
python tools/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
```

它检查 PDF 存在、页数（所有文档都需要 `pdfinfo`）、四张单页表是否 1 页、文本层（需要 `pdftotext`）、源数据/schema、封面占位词和 citation。citation 默认读 PDF 旁同名 `.log`/`.blg`，只拦未定义 key/BibTeX 缺失条目；日志在别处时加 `--log <path>`。带 `comments` 栏的三张单页表如果是有意留白手写，加 `--allow-blank-form`；它只跳过 `comments` 空白提示，不改变其他错误。答辩记录没有 `comments` 栏。占位词默认分两档：封面/示例数据等硬占位失败，`待定`/`暂无`/`待确认` 等只提示；`--strict-placeholders` 可把软提示也升级为失败。多份文档可选用 `check_profile.py` 查公共 metadata 冲突。它不能证明内容正确；通过后仍要目检 150 DPI 中文页。

## 目录

- 论文工作目录：`thesis/`
- 过程文档：`templates/`
- 输出：`work/`
- 字体本地目录：`fonts.local/`


