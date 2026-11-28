# 深圳技术大学论文工作区

这是由 `sztu-thesis-toolkit` skill 初始化出来的论文工作区。`thesis/` 是本科毕业论文 LaTeX 工程，`templates/` 是 7 套过程文档管线，`tools/` 是检查与渲染脚本。

## 快速开始

```powershell
python tools/check_env.py
python tools/render.py --doc thesis
```

论文 PDF 输出到 `thesis/sztuthesis_main.pdf`；过程文档输出到 `work/<doc>/main.pdf`。用户提供的 `work/<doc>.json` 是源数据，会进版本控制；`work/<doc>/` 和 PDF 是生成物，不提交。

## 目录

| 路径 | 内容 |
| --- | --- |
| `thesis/` | 论文 LaTeX 工程、学生起始内容、图片和字体说明 |
| `templates/` | 开题报告、任务书、中期检查、四张评审/答辩/成绩表的 schema、fixture、spec 和 LaTeX 管线 |
| `tools/` | `check_env.py`、`render.py`、`check_delivery.py`、`check_profile.py`、`validate_fixtures.py` |
| `AGENTS.md` | Agent 在本工作区的工程约定和授权边界 |

## 注意

- 商业字体不随包提供。首次使用先跑 `tools/check_env.py`；缺字体按提示安装，或把合法字体放到项目根目录的 `fonts.local/`。
- 只做 LaTeX → PDF，不生成 Word。
- 编译成功不等于内容正确。交付前运行 `tools/check_delivery.py`，并至少目检 1 页 150 DPI 中文密集页。
- 学校/导师的最终验收不由本工具完成。
- 许可：GPL-3.0；模板来源与修改见 `NOTICE.md`。
