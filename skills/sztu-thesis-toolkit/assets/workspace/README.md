# 深圳技术大学论文工作区

这是由 `sztu-thesis-toolkit` skill 初始化出来的论文工作区。`thesis/` 是本科毕业论文 LaTeX 工程，`templates/` 是已复制的过程文档管线，`tools/` 是检查与渲染脚本。

## 快速开始

```powershell
python tools/check_env.py
python tools/render.py --doc thesis
```

论文 PDF 输出到 `thesis/sztuthesis_main.pdf`；过程文档输出到 `work/<doc>/main.pdf`。用户提供的 `work/<doc>.json` 是源数据，会进版本控制；`work/<doc>/` 和 PDF 是生成物，不提交。

任务书按 `metadata.graduation_year` 选择 2027 届新版或旧版选题信息。生成可编辑的 `work/task-book/task-book.docx` 时，先安装 `python-docx` 和 Wingdings 2 字体，再运行：

```powershell
python tools/render.py --doc task-book --format word --data work\task-book.json
```

## 目录

| 路径 | 内容 |
| --- | --- |
| `thesis/` | 论文 LaTeX 工程、学生起始内容、图片和字体说明 |
| `templates/` | 按初始化选择复制的过程文档管线；只做论文时只保留 `common/` |
| `tools/` | `check_env.py`、`render.py`、`check_delivery.py`、`check_profile.py`、`validate_fixtures.py` |

## 注意

- 商业字体不随包提供。首次使用先跑 `tools/check_env.py`；缺字体按提示安装，或把合法字体放到项目根目录的 `fonts.local/`。
- 编译成功不等于内容正确。交付前运行 `tools/check_delivery.py`，并至少目检 1 页 150 DPI 中文密集页。
- 学校/导师的最终验收不由本工具完成。
- 许可：GPL-3.0；模板来源与修改见 `NOTICE.md`。
