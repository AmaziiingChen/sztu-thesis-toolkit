---
name: sztu-thesis-toolkit-dev
description: 仓库维护入口。实际排版 skill 在 skills/sztu-thesis-toolkit；本目录只是发现指针，不包含脚本或 references 副本。
metadata:
  internal: true
---

# SZTU 论文工具包（仓库维护入口）

本目录只用于让 Agent 在仓库里发现这个 skill。真正的 skill、脚本、references 和资产都在：

- `skills/sztu-thesis-toolkit/SKILL.md`
- `skills/sztu-thesis-toolkit/scripts/`
- `skills/sztu-thesis-toolkit/references/`
- `skills/sztu-thesis-toolkit/assets/`

开发时先读仓库根 `AGENTS.md`，命令从仓库根运行：

```powershell
python skills/sztu-thesis-toolkit/scripts/check_env.py
python skills/sztu-thesis-toolkit/scripts/render.py --doc thesis
```

不要在本目录放脚本、references 或资产副本；两份实现必然漂移。
