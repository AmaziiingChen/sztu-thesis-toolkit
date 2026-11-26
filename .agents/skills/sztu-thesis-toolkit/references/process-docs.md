# 过程文档参考

7 套文档都是 LaTeX 管线，输入 JSON，输出 `main.pdf`。

| `--doc` | 文档 | 单页 | 根 `schema_version` |
| --- | --- | --- | --- |
| `proposal` | 开题报告 | 否 | `0.2` |
| `task-book` | 任务书 | 否 | `0.1` |
| `midterm` | 中期检查 | 否 | `0.1` |
| `advisor-review` | 指导教师评审表 | 是 | `0.1` |
| `reviewer-review` | 评阅教师评审表 | 是 | `0.1` |
| `defense-record` | 答辩记录 | 是 | `0.1` |
| `grade-assessment` | 成绩评定表 | 是 | `0.1` |

## 先找字段

不要猜字段名。按顺序读：

1. `templates/<doc>/schema/*.json`：字段、类型、必填；
2. `templates/<doc>/fixtures/normal.json`：一份完整示例；
3. `templates/<doc>/spec/layout.json`：版式位置，不要改它来迁就内容。

顶层字段永远是这三个：

```json
{
  "schema_version": "0.2",
  "metadata": {},
  "sections": {}
}
```

**没有** `student`、`document`、`content` 这种外层分组。把学生信息放进 `metadata`，把正文/表格内容放进 `sections`。

## 正确的开题报告示例

`proposal` 的 `metadata` 必填 `title`、`student_name`、`student_id`、`major`、`college`、`advisor`；`sections` 必填五项，`significance_and_status` 至少两段：

```json
{
  "schema_version": "0.2",
  "metadata": {
    "title": "基于示例数据的本科毕业论文过程文档生成系统设计",
    "student_name": "陈示例",
    "student_id": "202600000001",
    "major": "计算机科学与技术",
    "college": "大数据与互联网学院",
    "advisor": "李示例"
  },
  "sections": {
    "significance_and_status": [
      "第一段：研究背景与意义。",
      "第二段：国内外研究现状。"
    ],
    "research_content": [
      "本课题研究内容如下：",
      "第一，分析官方文件的结构与字段。",
      "第二，实现数据模型与渲染管线。"
    ],
    "methods_and_means": [
      "本课题采用模板蒸馏和对照实验。"
    ],
    "research_steps": [
      "完成需求分析与字段建模。",
      "完成 LaTeX 渲染与验收。"
    ],
    "references": [
      "[1] 示例文献. 示例出版社, 2025."
    ]
  }
}
```

## 正确的单页评审表示例

`advisor-review` 的 `metadata` 必填 `title`、`student_name`、`student_id`、`college`、`major`；`sections` 的字段都可省略，省略时渲染器补空值，适合先印空白表再手写。`comments` 默认也是空数组（留白给教师手写），不是必须由 Agent 填一段评语：

```json
{
  "schema_version": "0.1",
  "metadata": {
    "title": "基于示例数据的系统设计",
    "student_name": "陈示例",
    "student_id": "202600000001",
    "college": "大数据与互联网学院",
    "major": "计算机科学与技术",
    "advisor": "李示例"
  },
  "sections": {
    "comments": ["该论文选题合理，研究方法清晰。"],
    "division_of_work": ["独立完成研究与撰写。"],
    "suggested_grade": "89.5",
    "date": "2026-06-01"
  }
}
```

其余三张单页表（`reviewer-review`、`defense-record`、`grade-assessment`）使用同一套字段：

| `sections` 键 | 类型 | 说明 |
| --- | --- | --- |
| `comments` | 文本块数组 | 评语/答辩记录；默认空数组，留白给教师手写 |
| `division_of_work` | 文本块数组 | 分工情况 |
| `suggested_grade` | 字符串 | 建议成绩，如 `89.5` |
| `questions` | 数组 | 每项 `{question: [文本块], answer: [文本块]}` |
| `members` | 字符串数组 | 答辩小组成员 |
| `final_grade` | 字符串 | 最终成绩；可空，非负十进制 |
| `date` | 字符串 | `YYYY-MM-DD`；可空，留手写位 |
| `editable_headings` | 布尔 | 是否允许 Agent 改写提示语 |
| `writing_guidance` | 对象 | 显式提示段落；一般不要动 |

`date` 和 `final_grade` 允许空字符串；不要用“待定”“暂无”之类占位，留空即可。

## 任务书与中期检查的字段

`task-book`：

- `metadata`：`graduation_year`、`title`、`student_name`、`student_id`、`college`、`major`、`class_name`、`advisor`；
- `sections`：`basic_content_and_requirements`、`schedule`、`required_materials`、`references`、`topic_information`（对象，含 `nature`、`source`）。

`midterm`：

- `metadata`：`student_name`、`college`、`major`、`class_name`、`advisor`、`check_date`、`title`；
- `sections`：`directory`（`{level, title, number?}` 数组，`number` 可为 `null` 让渲染器自动编号）、`main_research_content`、`progress`。

这两套的完整示例见各自 `fixtures/normal.json`；字段名以上表为准。

## 文本块写法

普通段落直接写字符串。需要上标/下标/粗体时写对象：

```json
{"runs": [
  {"text": "g-C"},
  {"text": "3", "script": "sub"},
  {"text": "N"},
  {"text": "4", "script": "sub"}
]}
```

有序/无序列表用 `{"type": "ordered_list", "items": [...]}` 或 `{"type": "unordered_list", "items": [...]}`；嵌套最多 4 层。开题报告的 `research_content` 等字段可含图片块，但单页表的 `comments` 只放段落/列表。

## 生成与渲染

把用户文字转成 JSON，写到 `work/<doc>.json`。保留用户明确给出的姓名、学号、题目、学院、专业、日期；用户没给的信息留空或写“待确认”，不要编造。

在仓库根目录：

```powershell
# 先校验 JSON 结构（不编译）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite --no-compile

# 再编译
py -3 .agents/skills/sztu-thesis-toolkit/scripts/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite

# 交付门禁（用你自己的 JSON，不要用 normal.json）
py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
```

输出：`work/<doc>/main.pdf`。

多份文档共用同一人/题目时，可选跑 `check_profile.py` 查 `title`/`student_name`/`student_id`/`college`/`major`/`advisor` 是否一致；它只报告冲突，不合并 JSON，也不要求存在 `work/profile.json`。

不传 `--data` 时会用 `templates/<doc>/fixtures/normal.json`，那是**示例数据**，只能用于试跑，不能当用户内容交付。

## 单页规则

四张评审/记录/成绩表必须单页。溢出时：

- 删减或压缩文字；
- 调整表格内换行；
- 不缩字号；
- 不改 `templates/<doc>/spec/layout.json`、`templates/common/` 或渲染器。

渲染器会在写 TeX 之前用真实字体宽度做预检，以 `SINGLE_PAGE_OVERFLOW` 失败；不是编译完才发现。学院 + 专业同排时，两者合计 18 个汉字可通过，19 个会触发溢出；超长时先缩短字段，不要缩字号。缺少 `pdfinfo` 时会直接报错，不会把未验证的 PDF 当成功。

有意的空白表（`comments` 留空、打印后手写）不算错误；交付门禁会把它标为待确认，加 `--allow-blank-form` 表示这是预期状态。

## 不要做的事

- 不把示例姓名/学号/成绩当成用户数据；
- 不改 `templates/<doc>/latex/render.py` 或 `templates/common/`；
- 不把 Word 作为输出；
- 不在未检查 PDF 的情况下说“已完成”。
