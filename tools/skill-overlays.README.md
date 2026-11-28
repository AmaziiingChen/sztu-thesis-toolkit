# skill-overlays

`skills/sztu-thesis-toolkit/assets/` 由 `tools/sync_skill_assets.py` 从根目录
`thesis/`、`templates/` 生成。这里放**有意不同**的文件；生成时按相同相对路径覆盖。

不要直接改 `skills/.../assets/thesis/` 或 `assets/templates/`，否则下次生成会被覆盖。
改根目录源文件后：

```powershell
python tools/sync_skill_assets.py --write
python tools/sync_skill_assets.py --check
```

当前覆盖 11 个文件：分发版的路径改写、只做 LaTeX→PDF 的范围声明，
以及 `thesis/docs/thesis-package-files.json` 这类分发版额外文件。
