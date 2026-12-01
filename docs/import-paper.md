# 添加一套四级或六级试卷

在仓库根目录运行 `import_paper.py`。导入器维护 `instance/cet4_v2.db`、试卷 PDF、答案 PDF 和听力 MP3。共享听力卷还会自动登记到 `data/shared_listening.json`。试卷名使用 `YYYY-MM-CET4-N` 或 `YYYY-MM-CET6-N`，单套的 N 为 1、2、3，合卷资料可使用 `2-3`。

首次使用时，在项目的 Python 环境中安装导入依赖。

```bash
python -m pip install -r requirements.txt lxml "PyMuPDF>=1.24,<2" "mutagen>=1.47,<2"
```

## 已有懒笔记格式的试卷

在 `papers/` 下添加以试卷名命名的 JSON。导入器从文件名生成对应考期、等级和套号的来源地址。以下两份配置分别演示独立听力和共享听力。

- [独立听力配置](../papers/2026-06-CET6-2.json) 的 `audio_url` 指向本套 MP3。`audio_starts` 将每组第一题的题号映射到该录音的起始秒数。若整卷页面已有与这份录音对应的播放起点，可省略该字段。
- [共享听力配置](../papers/2026-06-CET6-3.json) 的 `shared_from` 指向同场次已入库的来源卷，`omission_pages` 列出本卷 PDF 说明共用听力的页码，从 1 开始。导入器核对网页的共享链接、来源卷的 25 道听力题及选项，并复用来源录音。
- `notes` 可选。键是本卷独立题目的题号，值会出现在该题解析开头，适合记录参考答案分歧。

```bash
python import_paper.py papers/2026-06-CET6-2.json --fetch-source
python import_paper.py papers/2026-06-CET6-2.json --apply
```

第一条命令把缺少的来源文件下载到 `.cache/paper-imports/`，然后预览待新增的题数及文件。第二条从同一缓存完成导入。也可合用 `--fetch-source --apply`。修改配置后，再用 `--fetch-source` 为新配置准备缓存。

已有本地资料时，可直接传入试卷目录。目录中放置 `test.pdf`、`answers.pdf`、独立卷的 `audio.mp3`、整卷 `source.html` 和 `sections/`。分项页面命名为 `cloze.html`、`matching.html`、`reading1.html`、`reading2.html`，独立卷另放 `listening.html`。播放时间、共享来源及校对备注可放入目录内的 `paper.json`。传入目录时，下载的文件也保存在这个目录中。

## 其他来源的本地资料

每套卷放入单独目录。独立听力卷包含以下四个文件。

```text
inbox/2025-12-CET4-1/
  test.pdf
  answers.pdf
  audio.mp3
  questions.json
```

`questions.json` 是题组数组，题组按卷面顺序排列。现行客观题格式包括听力 1–25、选词填空 26–35、段落匹配 36–45 和两篇仔细阅读 46–50、51–55。听力分组按本卷实际题号划分；共享卷的数组从 26 题开始，另在 `paper.json` 中填写共享来源和页码。写作和翻译随原卷 PDF 提供。

| 题组字段 | 填写方式 |
| --- | --- |
| `group_type` | `listening`、`cloze`、`matching` 或 `reading` |
| `passage` | 阅读材料全文。选词填空用 `__26__` 到 `__35__` 标空；匹配段落各起一行，使用 `A) `、`B) ` 等连续标记。听力组可省略。 |
| `audio_start` 和 `transcript` | 独立听力组的播放起点（秒）和原文。 |
| `word_bank` | 选词填空组共用的 A–O 词库，如 `{"A": "adapt", ...}`。 |
| `questions` | 数组。每题需提供整数 `q_number`、题干 `content`、字母答案 `correct_answer` 和解析 `explanation`。听力和仔细阅读另填本题的 `options`，用 A–D 映射到选项原文。 |

下面是一道仔细阅读题在 `questions` 数组中的写法。

```json
{
  "q_number": 46,
  "content": "Why did the team repeat the measurements?",
  "options": {
    "A": "To test a new instrument.",
    "B": "To confirm the initial result.",
    "C": "To compare two sites.",
    "D": "To reduce the sample size."
  },
  "correct_answer": "B",
  "explanation": "第二段说明研究人员为确认初次结果而重复测量，因此选 B。"
}
```

```bash
python import_paper.py inbox/2025-12-CET4-1
python import_paper.py inbox/2025-12-CET4-1 --apply
```

本地来源以提供的题目与答案为准。导入器检查题号覆盖、选项与答案、匹配段落、录音时长和 PDF 可读性。目录名不便更改时，可在 `paper.json` 中用 `source_file` 指定完整的试卷 PDF 名。

## 重复导入与发布

相同内容重复导入会返回 `already_present`。缺失的配套文件会按输入补回。已有题目、同名文件或共享配置与输入冲突时，命令会报告冲突并保留原内容。新增题目时会在题库文件旁生成 SQLite 备份，已有练习记录和错题会保留。

导入后重启正在运行的源码版，首页会按年份、等级和套号列出试卷。要把题库更新给其他人，可将配置、数据库和新增的 `data/` 文件一起提交。Windows 发布包在下一次打包时纳入这些资料。
