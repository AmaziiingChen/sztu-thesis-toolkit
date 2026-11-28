# skill-overlays

`skills/sztu-thesis-toolkit/assets/` 由 `tools/sync_skill_assets.py` 从根目录
`thesis/`、`templates/` 生成。这里放**有意不同**的文件；生成时按相同相对路径覆盖。

不要直接改 `skills/.../assets/thesis/` 或 `assets/templates/`，否则下次生成会被覆盖。

每个 overlay 是基于源文件的整文件替换。`tools/skill-overlays.bases.json` 记录它
所基于的源文件 SHA-256；源文件改了而 overlay 没改时，`--check` 报“overlay 基线过期”，
`--write` 也会拒绝生成。确认 overlay 已同步后：

```powershell
python tools/sync_skill_assets.py --refresh-bases
python tools/sync_skill_assets.py --write
python tools/sync_skill_assets.py --check
```

`--refresh-bases` 只应在确认 overlay 已按新源文件更新后运行；它不会替你改 overlay。

当前覆盖 11 个文件：分发版的路径改写、只做 LaTeX→PDF 的范围声明，
以及 `thesis/docs/thesis-package-files.json` 这类分发版额外文件（该文件没有同路径根目录
源文件；根目录 `docs/` 有一份独立来源记录，它不是 overlay 的源，因此该文件不参与基线比较）。
