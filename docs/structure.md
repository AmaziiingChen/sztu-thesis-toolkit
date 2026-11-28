# 仓库结构说明

这个仓库同时承担两件事：根目录是开发源，`skills/` 下是可分发的只读 skill。

- `skills/sztu-thesis-toolkit/`：唯一实现，仓库开发和用户分发共用。它只有 `SKILL.md`、`references/`、`scripts/` 和 `assets/`，**不是工作区**。用户安装后，`scripts/init_workspace.py` 在用户当前工作目录创建 `thesis/`、`templates/`、`tools/` 等文件，之后所有编辑和编译都在工作区。
- `.agents/skills/sztu-thesis-toolkit/`：仅用于发现的指针，只有 `SKILL.md`，没有 `scripts/` 或 `references/` 副本。
- `thesis/`：开发源的论文工作目录。编译入口、模板引擎、正文、图片、参考文献和论文相关说明都在这里；Agent 只改 `content/`、`thesis-references.bib`、`images/`。
- `templates/`：开发源的 7 套过程文档管线，共享 `templates/common/`。
- `docs/`：仓库级说明（本文件）。
- `AGENTS.md`：仓库级硬约束；`README.md`：人看的总览。

## skill 与工作区的边界

```text
skill 安装目录（只读）                用户当前工作目录（可写）
skills/sztu-thesis-toolkit/          <cwd>/
├─ SKILL.md                          ├─ AGENTS.md
├─ references/                       ├─ thesis/
├─ scripts/                          ├─ templates/
│  └─ init_workspace.py  ──────────► ├─ tools/
└─ assets/                           ├─ work/
   ├─ thesis/                        └─ *.pdf
   ├─ templates/
   └─ workspace/
```

`init_workspace.py` 只写 `--workspace`（默认 cwd），只补齐缺少的目录/文件，不覆盖已有内容；如果目标在 skill 目录内则拒绝。skill 目录本身不接收论文内容。

## 路径约束

- `thesis/scripts/check_fonts.py` 从 `thesis/` 向上定位工作区根，读取 `templates/common/` 的字体策略，配置写到 `thesis/`。
- `tools/*.py` 通过 `AGENTS.md` + `thesis/` 定位工作区根，不依赖固定盘符；因此工作区可以放在任意目录。
- `skills/sztu-thesis-toolkit/scripts/*.py` 从自身位置向上找 `AGENTS.md` + `thesis/`，定位到仓库根或用户工作区；`.agents` 指针不包含可执行副本。
- 过程文档渲染器仍以 `templates/` 为根，路径逻辑不变。
- `skills/sztu-thesis-toolkit/scripts/init_workspace.py` 用自身位置找 `assets/`，只把资产复制到 cwd，不在 skill 内编译。

## 生成与检查

`skills/sztu-thesis-toolkit/assets/thesis/` 和 `assets/templates/` 由 `tools/sync_skill_assets.py` 生成：它复制根目录源文件，再叠加 `tools/skill-overlays/` 中有意改写的文件。

```powershell
# 仅当改动落在 overlay 覆盖的文件，且 overlay 已同步更新时：
python tools/sync_skill_assets.py --refresh-bases
python tools/sync_skill_assets.py --write
python tools/sync_skill_assets.py --check
```

`tools/skill-overlays.bases.json` 记录每个 overlay 创建时的源文件哈希。源文件改了而
overlay 没改时，`--check` 会失败；确认 overlay 已同步后运行
`python tools/sync_skill_assets.py --refresh-bases` 再 `--write`。基线过期时 `--write`
拒绝生成，避免用旧 overlay 覆盖新源文件。

发布前应检查：

- `tools/sync_skill_assets.py --check` 退出 0；
- `assets/` 中不包含字体、官方 Word/PDF、私有论文内容、生成 PDF；
- 根目录文档与 skill 文档的路径都指向“工作区”，不再出现“skill 即工作区”的写法。

## 来源

论文模板继承自 SZTU-ACM/SZTU-Thesis-Latex-Template，详细来源、修改和许可见根目录 `NOTICE.md` 与 `docs/thesis-package-files.json`。
