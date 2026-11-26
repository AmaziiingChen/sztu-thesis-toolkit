# 论文排版参考

## 文件职责

| 路径 | 作用 |
| --- | --- |
| `thesis/sztuthesis_main.tex` | 装订入口，决定包含哪些内容文件 |
| `thesis/SZTUthesis.cls` | 排版引擎，不要为了正文内容改它 |
| `thesis/content/info.tex` | 封面信息 |
| `thesis/content/abstractcn.tex` | 中文摘要 |
| `thesis/content/abstracten.tex` | 英文摘要 |
| `thesis/content/content.tex` | 正文章节 |
| `thesis/content/additional.tex` | 附加内容 |
| `thesis/content/appendix_example.tex` | 附录示例 |
| `thesis/thesis-references.bib` | 参考文献 |
| `thesis/images/` | 用户图片；`school_title.pdf` 是封面校名图，不要替换 |

## 封面字段

`thesis/content/info.tex` 使用这些命令，按用户提供的信息填写：

```tex
\titlecn{中文题目}
\titleen{English Title}
\priormajor{专业}
\author{姓名}
\supervisor{指导教师}
\subsupervisor{副指导教师}   % 没有就留空
\department{学院}
\studentid{学号}
\thesisdate{year=2027,month=5,day=1}
```

不要编造姓名、学号、导师、日期。用户没给就留占位并集中列出待确认项。

## 编译

在仓库根目录：

```powershell
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc thesis
```

输出：`thesis/sztuthesis_main.pdf`。

等价于：

```powershell
cd thesis
py -3 scripts/build_thesis.py
```

编译链：XeLaTeX → BibTeX → XeLaTeX → XeLaTeX；有 `latexmk` 时由 `latexmk -xelatex` 负责。

## 字体

- 必需：SimSun（宋体）、SimHei（黑体）、KaiTi（楷体）、STZhongsong（华文中宋）、Times New Roman 常规/粗体/斜体/粗斜体。
- 字体检查成功后写 `thesis/sztu-fonts.local.tex`；该文件含本机路径，不提交。
- Windows 的华文中宋文件名通常是 `STZHONGS.TTF`，字体策略同时接受 `STZhongsong.ttf` 和 `STZHONGS.TTF`。
- 缺字体时编译停止，**不允许替换字体**。

## 排版约束

- 只改 `thesis/content/`、`thesis/thesis-references.bib`、`thesis/images/`；
- 不手改生成的 `.aux`、`.bbl`、`.toc`、PDF；
- 不把本机字体路径写进 `.tex` 或 `.cls`；
- 不删 `content` 里的占位章节而不补内容；
- 不改 `SZTUthesis.cls` 来适配某段正文；确需改动时先说明依据并检查 `thesis/docs/artifact.md`、`thesis/docs/layout.json`。

## 交付前检查

1. PDF 能打开，页数合理；
2. 封面、摘要、目录、正文、参考文献、附录顺序正确；
3. 中文没有空白/方框；
4. 参考文献编号和引用能对上；
5. 明确说明哪些页做了目检，哪些只做了文本/页数检查。
