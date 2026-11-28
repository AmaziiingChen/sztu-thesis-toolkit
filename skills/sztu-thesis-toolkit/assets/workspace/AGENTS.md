# 论文项目约定

本目录是论文项目。正文、数据、图片、生成的 TeX 与 PDF 都在这里。

开始前先读同目录的 `README.md`；用户的最新要求优先于本文件。

## 目录

- `thesis/`：论文 LaTeX 工程。只改 `content/`、`thesis-references.bib` 和用户自己的 `images/`。
- `templates/`：7 套过程文档的 schema、fixture、spec 与 LaTeX 管线。输入 JSON，输出 PDF。
- `tools/`：环境检查、渲染、交付门禁、fixture 校验和 metadata 一致性检查脚本。
- `thesis/docs/`：论文格式说明、字体发现说明和原始学生包清单。

## 开始前

- 运行 `python tools/check_env.py`；它检查 Python/TeX 宏包、`pdfinfo`，并逐套检查论文与 7 套过程文档的字体（论文 5 类 + 任务书华文行楷 + 中期检查方正小标宋简体）。
- 修改 schema、fixture 或渲染器后，先运行 `python tools/validate_fixtures.py`。
- 编译成功后运行 `python tools/check_delivery.py --doc <doc> --pdf <pdf> [--json <json>]`；它检查页数、单页表、文本层、占位词和 citation（默认读 PDF 旁同名 `.log`/`.blg`，可用 `--log` 指定），但不能证明内容正确。硬占位会失败，`待定`/`暂无` 等软提示只警告；只有 `--strict-placeholders` 才把软提示也当失败。
- 多份文档共用同一人/题目时，可选运行 `python tools/check_profile.py --json <a.json> --json <b.json> [--thesis-info thesis/content/info.tex]`；它只报告 metadata 冲突，不合并、不改写 JSON。
- 过程文档 JSON 顶层只能是 `schema_version`、`metadata`、`sections`；没有 `student`/`document`/`content` 分组。`work/*.json` 是源数据，会进版本控制；`work/<doc>/` 和 PDF 是生成物，已忽略。

Windows 上如果 `python` 不可用，可把命令中的 `python` 换成 `py -3`。

## 任务边界

- 本工作区只做 LaTeX → PDF，不生成 Word，不做 `.docx` 转换。
- 用户提供正文、数据、图片和文献；不要编造实验、数据、作者、文献、DOI、签名、成绩或导师意见。
- 缺少信息时先完成有依据的部分，再集中列出待确认项。
- 不把示例正文、公式或文献当成用户的实际研究。

## 论文工程（`thesis/`）

- 只改 `thesis/content/`、`thesis/thesis-references.bib` 和用户自己的 `thesis/images/`；章节可以拆文件，主入口始终是 `thesis/sztuthesis_main.tex`。
- `thesis/SZTUthesis.cls` 是排版引擎，`thesis/sztuthesis_main.tex` 是装订入口。确需改动时先说明依据，检查 `thesis/docs/artifact.md` 与 `thesis/docs/layout.json`，并验证影响范围。
- 不手改生成的 PDF、`.bbl`、`.aux`、`.toc`；不要把本机字体路径写进共享源码。
- 用 `python tools/render.py --doc thesis` 编译；等价于在 `thesis/` 下运行 `python scripts/build_thesis.py`。
- 失败先处理日志中的第一个错误；缺字体就修环境，不替换字体；不交付旧 PDF。

## 过程文档（`templates/`）

- 输入是 JSON；先看 `templates/<doc>/schema/` 和 `templates/<doc>/fixtures/normal.json`。
- 不要改 `templates/<doc>/latex/render.py`、`templates/<doc>/spec/layout.json` 或 `templates/common/` 来迁就内容。
- 评审表/答辩记录/成绩评定表必须单页；溢出时缩短内容，不缩字号。
- 用 `python tools/render.py --doc <doc> --data <json> --out <目录>` 渲染。

## 中文检查

- `pdftotext` 能提取中文，不等于字形正确。
- 至少把 1 页中文密集内容渲染成 150 DPI 图片亲眼看：

  ```powershell
  pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
  python thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
  ```

- 没逐页检查就明确说“未逐页检查”。
- 学校/导师的最终验收不由本工具完成；不要声称已经通过。

## 文件与授权

- 保护用户已有文件；覆盖前保留可恢复版本，不做大范围删除或按忽略规则清理。
- 未经用户明确授权，不上传论文、学生信息、数据、字体，不创建公开仓库，不发布安装包。
- 字体、官方 Word/PDF 模板、学校标识不随仓库再分发；不要从网络下载商业字体。
