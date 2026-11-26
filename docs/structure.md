# 仓库结构说明

这个仓库同时承担两件事，所以目录按职责分开，不把论文工程摊在根目录：

- `.agents/skills/sztu-thesis-toolkit/`：Agent 的入口。`SKILL.md` 只写流程，细节拆到 `references/`，可执行脚本放在 `scripts/`。
- `thesis/`：论文工作目录。编译入口、模板引擎、正文、图片、参考文献和论文相关说明都在这里；Agent 只需要改 `content/`、`thesis-references.bib`、`images/`。
- `templates/`：7 套过程文档的 LaTeX 管线，共享 `templates/common/`。
- `docs/`：仓库级说明（本文件）。
- `AGENTS.md`：仓库级硬约束；`README.md`：人看的总览。

## 为什么论文工程不放在根目录

论文的 `SZTUthesis.cls`、`sztuthesis_main.tex`、`content/` 都要求彼此在同一工作目录下，字体配置 `sztu-fonts.local.tex` 也写在论文根目录。把论文整体放进 `thesis/`，既保留这个相对路径关系，又让仓库根目录保持“Agent 项目”的入口形态。

## 路径约束

- `thesis/scripts/check_fonts.py` 从 `thesis/` 向上定位仓库根，读取 `templates/common/` 的字体策略，配置写到 `thesis/`。
- `.agents/skills/sztu-thesis-toolkit/scripts/*.py` 通过 `AGENTS.md` + `thesis/` 定位仓库根，不依赖固定盘符。
- 过程文档渲染器仍以 `templates/` 为根，路径逻辑不变。

## 来源

论文模板继承自 SZTU-ACM/SZTU-Thesis-Latex-Template，详细来源、修改和许可见根目录 `NOTICE.md` 与 `docs/thesis-package-files.json`。
