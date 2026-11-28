# 给 Agent 的工程约定

本文件适用于整个仓库。开始前先读 `README.md` 和
`skills/sztu-thesis-toolkit/SKILL.md`；用户的最新要求优先于本文件。

## 仓库结构

- `skills/sztu-thesis-toolkit/`：唯一实现，含 `SKILL.md`、`references/`、`scripts/` 和 `assets/`。仓库开发和用户分发都使用这一份脚本。
- `.agents/skills/sztu-thesis-toolkit/`：仅用于发现的指针，没有脚本或 references 副本；不要在这里再放实现。
- `skills/sztu-thesis-toolkit/` 不是工作区，不要在这里写论文、生成 PDF 或运行编译。根目录是开发源。修改 `thesis/` 或 `templates/` 后：若改动落在 overlay 覆盖的文件，先同步更新 overlay 并运行 `python tools/sync_skill_assets.py --refresh-bases`；再运行 `--write` 生成 `assets/`，最后 `--check` 复验。
- `thesis/`：论文工作目录。学生和 Agent 只改 `content/`、`thesis-references.bib` 和 `images/`。
- `templates/`：7 套过程文档的 LaTeX 管线，输入 JSON，输出 PDF。
- `docs/`：仓库级说明；论文相关说明在 `thesis/docs/`。

## 开始前

- 运行 `py -3 skills/sztu-thesis-toolkit/scripts/check_env.py`；它检查 Python/TeX 宏包、`pdfinfo`，并逐套检查论文与 7 套过程文档的字体（论文 5 类 + 任务书华文行楷 + 中期检查方正小标宋简体）。
- 修改 schema、fixture 或渲染器后，先运行 `python skills/sztu-thesis-toolkit/scripts/validate_fixtures.py`。
- 编译成功后运行 `python skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf <pdf> [--json <json>]`；它检查页数、单页表、文本层、占位词和 citation（默认读 PDF 旁同名 `.log`/`.blg`，可用 `--log` 指定），但不能证明内容正确。
- 多份文档共用同一人/题目时，可选运行 `check_profile.py --json <a.json> --json <b.json> [--thesis-info thesis/content/info.tex]`；它只报告 metadata 冲突，不合并、不改写 JSON。
- 过程文档 JSON 顶层只能是 `schema_version`、`metadata`、`sections`；没有 `student`/`document`/`content` 分组。`work/*.json` 是源数据，会进版本控制；`work/<doc>/` 和 PDF 是生成物，已忽略。

## 任务边界

- 本仓库只做 LaTeX → PDF，不生成 Word，不做 `.docx` 转换。
- `skills/sztu-thesis-toolkit/` 只读：用户安装后，由 `scripts/init_workspace.py` 在用户当前工作目录创建工作区；不要把 skill 目录当工作区。
- 用户提供正文、数据、图片和文献；不要编造实验、数据、作者、文献、DOI、签名、成绩或导师意见。
- 缺少信息时先完成有依据的部分，再集中列出待确认项。
- 不把示例正文、公式或文献当成用户的实际研究。

## 论文工程（`thesis/`）

- 只改 `thesis/content/`、`thesis/thesis-references.bib` 和用户自己的 `thesis/images/`；章节可以拆文件，主入口始终是 `thesis/sztuthesis_main.tex`。
- `thesis/SZTUthesis.cls` 是排版引擎，`thesis/sztuthesis_main.tex` 是装订入口。确需改动时先说明依据，检查 `thesis/docs/artifact.md` 与 `thesis/docs/layout.json`，并验证影响范围。
- 不手改生成的 PDF、`.bbl`、`.aux`、`.toc`；不要把本机字体路径写进共享源码。
- 用 `py -3 skills/sztu-thesis-toolkit/scripts/render.py --doc thesis` 编译；等价于在 `thesis/` 下运行 `py -3 scripts/build_thesis.py`。
- 失败先处理日志中的第一个错误；缺字体就修环境，不替换字体；不交付旧 PDF。

## 过程文档（`templates/`）

- 输入是 JSON；先看 `templates/<doc>/schema/` 和 `templates/<doc>/fixtures/normal.json`。
- 不要改 `templates/<doc>/latex/render.py`、`templates/<doc>/spec/layout.json` 或 `templates/common/` 来迁就内容。
- 评审表/答辩记录/成绩评定表必须单页；溢出时缩短内容，不缩字号。
- 用 `py -3 skills/sztu-thesis-toolkit/scripts/render.py --doc <doc> --data <json> --out <目录>` 渲染。

## 中文检查

- `pdftotext` 能提取中文，不等于字形正确。
- 至少把 1 页中文密集内容渲染成 150 DPI 图片亲眼看：

  ```powershell
  pdftoppm -f 1 -l 1 -r 150 -png work\<doc>\main.pdf work\<doc>\page
  py -3 thesis/scripts/validate_cjk_render.py work\<doc>\main.pdf
  ```

- 没逐页检查就明确说“未逐页检查”。
- 学校/导师的最终验收不由本工具完成；不要声称已经通过。

## 文件与授权

- 保护用户已有文件；覆盖前保留可恢复版本，不做大范围删除或按忽略规则清理。
- 未经用户明确授权，不上传论文、学生信息、数据、字体，不创建公开仓库，不发布安装包。
- 字体、官方 Word/PDF 模板、学校标识不随仓库再分发；不要从网络下载商业字体。
