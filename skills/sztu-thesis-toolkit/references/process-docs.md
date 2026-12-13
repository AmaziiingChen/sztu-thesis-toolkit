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
  "schema_version": "<按上表：0.1 或 0.2>",
  "metadata": {},
  "sections": {}
}
```

**没有** `student`、`document`、`content` 这种外层分组。把学生信息放进 `metadata`，把正文/表格内容放进 `sections`。下面示例里的 `<学生姓名>`、`<学号>`、`<导师姓名>` 只表示结构，必须换成用户给出的真实值，不能原样交付。

## 正确的开题报告示例

`proposal` 的 `metadata` 必填 `title`、`student_name`、`student_id`、`major`、`college`、`advisor`；`sections` 必填五项，`significance_and_status` 至少两段：

```json
{
  "schema_version": "0.2",
  "metadata": {
    "title": "基于示例数据的本科毕业论文过程文档生成系统设计",
    "student_name": "<学生姓名>",
    "student_id": "<学号>",
    "major": "计算机科学与技术",
    "college": "大数据与互联网学院",
    "advisor": "<导师姓名>"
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

指导教师、评阅、成绩三张表共用 `title`、`student_name`、`student_id`、`college`、`major`；答辩记录没有 `college`，共用 `title`、`student_name`、`student_id`、`major`。其余字段按表区分；写了本表不渲染的字段，渲染器会报 `metadata contains fields not used by <doc>` 或 `sections contains fields not used by <doc>`，不会静默丢弃。

| 文档 | 额外 `metadata` 字段 | `sections` 字段 |
| --- | --- | --- |
| `advisor-review` | `advisor`、`advisor_title` | `comments`、`division_of_work`、`suggested_grade`、`date` |
| `reviewer-review` | `reviewer`、`reviewer_title` | `comments`、`suggested_grade`、`date` |
| `defense-record` | `advisor`、`advisor_title`、`defense_time`、`defense_location`、`recorder`、`leader` | `questions`、`members`、`date` |
| `grade-assessment` | 无 | `comments`、`final_grade`、`date` |

`sections` 都可以省略，省略时渲染器补空值。有评语栏的表，`comments` 默认空数组，留白给教师手写。`date` 允许空字符串，留手写位；`final_grade` 只在成绩评定表中出现，可空，非负十进制。`editable_headings` 只在前三张有 `comments` 栏的表接受；答辩记录没有 `editable_headings` 提示，不接受该字段，只有 `writing_guidance.questions`。`writing_guidance` 四张表都接受，键按表收窄：指导老师表为 `comments`/`division_of_work`，评阅表与成绩表为 `comments`，答辩记录只有 `questions`。

`待定`、`暂无` 只触发软提示；交付版留空更干净。`填写姓名`、示例姓名/学号等硬占位会被门禁拒绝。

## 任务书与中期检查的字段

### 任务书 `task-book`

- `metadata`：`graduation_year`、`title`、`student_name`、`student_id`、`college`、`major`、`class_name`、`advisor`；
- `sections`：`basic_content_and_requirements`、`schedule`、`required_materials`、`references`、`topic_information`。
- 封面题目交给模板按实际字宽自动排为一行或两行，并将两行分别在横线上居中。按原文填写，可用 `runs` 表达上下标。正文、进度、资料和参考文献可以续页。

**2027 届及以后**使用以下三项单选，完整示例见 `templates/task-book/fixtures/normal.json`。

- `nature` 选 `graduation_design`（毕业设计）或 `graduation_thesis`（毕业论文）。
- `source` 按下表填写一个主要来源对象。
- `proposal_method` 独立选 `teacher`（教师自拟）、`student`（学生自拟）或 `teacher_student_joint`（师生共拟）。

| `source.type` | 新版表单选项 | 附加字段 |
| --- | --- | --- |
| `vertical_research` | 纵向科研项目 | `level` 选 `national`、`provincial_ministerial` 或 `other`。选择 `other` 时填 `other_level`，最多 5 字，表单已印「级」 |
| `horizontal_research` | 横向科研项目 | `organization` 填合作单位，最多 18 字 |
| `industry_project` | 企业或行业真实项目 | `organization` 填企业或行业，最多 8 字 |
| `student_practice` | 学生创新训练、学科竞赛或实习实践 | 无 |
| `other` | 其他来源 | `description` 填说明，最多 13 字 |

附填栏居中。中英文、数字和标点均按字符计，渲染器还会校验实际宽度。超长时请用户确认简称，也可以把附填字段传为 `""`，保留选框和横线供打印后手写。

**2026 届及以前**沿用旧版 `topic_information`，完整示例见 `templates/task-book/fixtures/minimal.json`。

| 字段 | 取值 | 说明 |
| --- | --- | --- |
| `nature` | `graduation_design` / `graduation_thesis` | 毕业设计 / 毕业论文 |
| `source.type` | `research_project` | 科研项目：`source.research_project.level` 为 `national`、`provincial_ministerial` 或 `other`；`other` 时还要 `other_level`；均需 `project_number` |
| `source.type` | `practice_project` | 实践项目；`source` 只需 `type` |
| `source.type` | `self_proposed` | 自拟课题；还需 `self_proposed_by`：`teacher`、`student` 或 `teacher_student_joint` |

已用旧结构填写的 2027 届 JSON，应先保留原稿，再请用户确认新版的主要来源和拟定方式。旧分类无法同时确定这两项。

### 中期检查 `midterm`

- `metadata`：`student_name`、`college`、`major`、`class_name`、`advisor`、`check_date`、`title`；
- `sections`：`directory`（`{level, title, number?}` 数组，`number` 可为 `null` 让渲染器自动编号）、`main_research_content`、`progress`。

完整示例见 `templates/midterm/fixtures/normal.json`。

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

把用户文字转成 JSON，写到 `work/<doc>.json`。`work/*.json` 是源数据，会进版本控制；`work/<doc>/` 和 PDF 是生成物，已被忽略。保留用户明确给出的姓名、学号、题目、学院、专业、日期；用户没给的信息留空（空字符串或空数组），不要编造。“待确认”“待定”“暂无”只触发软提示，但交付版仍应尽量留空；硬占位（`填写姓名`、示例姓名/学号等）会直接失败。

在项目根目录：

```powershell
# 先校验 JSON 结构（不编译）
python tools/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite --no-compile

# 再编译
python tools/render.py --doc <doc> --data work\<doc>.json --out work\<doc> --overwrite

# 交付门禁（用你自己的 JSON，不要用 normal.json）
python tools/check_delivery.py --doc <doc> --pdf work\<doc>\main.pdf --json work\<doc>.json
```

输出：`work/<doc>/main.pdf`。

任务书需要可编辑的 Word 时，从同一份 JSON 生成 `work/task-book/task-book.docx`。Word 路径需要 `python-docx` 和系统字体 Wingdings 2，还需要常规任务书字体及 Times New Roman 的粗体、斜体、粗斜体。

```powershell
python -m pip install python-docx
python tools/render.py --doc task-book --format word --data work\task-book.json --out work\task-book --overwrite
```

打开 DOCX 检查封面、分区续页和选题勾选。已有旧工作区时，可用更新后的 Skill 将任务书初始化到一个新目录，在新目录中用 `--data` 指向原稿 JSON。图片路径仍相对原 JSON 解析。若需改选题字段，先复制原稿及相对路径引用的图片，再在副本中修改。

多份文档共用同一人/题目时，可选跑 `check_profile.py` 查 `title`/`student_name`/`student_id`/`college`/`major`/`advisor` 是否一致；它只报告冲突，不合并 JSON，也不要求存在 `work/profile.json`。

不传 `--data` 时会用 `templates/<doc>/fixtures/normal.json`，那是**示例数据**，只能用于试跑，不能当用户内容交付；它含示例姓名/学号，交付门禁会按占位词拒绝。

## 单页规则

四张评审/记录/成绩表必须单页。溢出时：

- 删减或压缩文字；
- 调整表格内换行；
- 不缩字号；
- 不改 `templates/<doc>/spec/layout.json`、`templates/common/` 或渲染器。

渲染器会在写 TeX 之前用真实字体宽度做预检，以 `SINGLE_PAGE_OVERFLOW` 失败。应以该错误为准；本机在默认字体、字号和列宽下实测含学院栏的三张表“学院 + 专业”合计 18 个汉字可通过、19 个触发溢出，换字体或改版式后这个数字不保证成立。超长时先缩短字段，不要缩字号。缺少 `pdfinfo` 时会直接报错，不会把未验证的 PDF 当成功。

有意的空白表（`comments` 留空、打印后手写）不算错误；交付门禁会给出一条“comments 为空”的提示。加 `--allow-blank-form` 只跳过这条提示，其他错误照常失败；答辩记录没有 `comments` 栏，不会出现这条提示。

## 不要做的事

- 不把示例姓名/学号/成绩当成用户数据；
- 不改 `templates/<doc>/latex/render.py` 或 `templates/common/`；
- 不在未检查 PDF 的情况下说“已完成”。


