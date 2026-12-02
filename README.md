<div align="center">
  <img src="static/favicon.svg" width="80" alt="CET Practice 图标">
  <h1>英语四六级真题练习 · CET Practice</h1>
  <p>在自己的电脑上做四六级真题，听力可以反复听，做错的题下次接着练。</p>
  <p>历年真题 · 专项练习 · 听力分组播放 · 错题复习</p>
  <p>
    <a href="https://github.com/ShepiTT/CET_practice_questions/releases/latest">下载最新版</a> ·
    <a href="#界面展示">看界面</a> ·
    <a href="#快速开始">本地开发</a> ·
    <a href="#验证与维护">开发说明</a>
  </p>
  <p><a href="README.en.md">🌐 English</a></p>
</div>

![CET Practice 首页，可从这里选择真题试卷或按题型练习](docs/images/home.jpg)

## 下载与使用

**想练 2026 年 6 月的全部六套真题，可以下载主分支源码。** 主分支共收录 99 套、5,289 道题。2026 年 6 月四级和六级各有三套，每套可练 55 道客观题。两个等级的第 3 套均按卷面说明使用同等级第 1 套的听力。

**双击即可使用的 Windows 版为 v1.2.1**，内含 94 套、5,064 道题，其中 2026 年 6 月收录了六级第 1 套。两个下载包均适用于 Windows 10/11 x64，解压后即可运行。

| 版本 | 下载 | 使用方式 |
| --- | --- | --- |
| Windows 桌面程序 | [桌面版 ZIP](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/cet-practice-1.2.1-windows-desktop-x64.zip)（834.9 MB） | 解压完整目录，双击 `CETPractice.exe`，在独立窗口中刷题；需要系统 Edge WebView2 和 .NET 运行环境。 |
| Windows 网页启动器 | [网页启动器 ZIP](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/cet-practice-1.2.1-windows-web-launcher-x64.zip)（834.9 MB） | 解压完整目录，双击 `CETPractice-Web.exe`，使用默认浏览器刷题；附带控制窗，可重新打开页面或退出服务。 |
| 主分支源码与试卷 | [下载主分支 ZIP](https://github.com/ShepiTT/CET_practice_questions/archive/refs/heads/main.zip) | 按下方「快速开始」安装 Python 依赖并启动。 |

两个程序包都包含题库、94 个 MP3 及对应试卷、答案 PDF，页面样式和脚本也随包提供，可以离线练习。请保留解压后的完整目录，**不要只拷贝 EXE**。

两版本共用 `%LOCALAPPDATA%\CETPractice` 中的个人数据库，练习记录仅保存在本机。更新前先退出旧程序，将新版解压到新文件夹后启动；程序会自动备份个人数据库并追加新增试卷。1.2.1 只在题目、答案、词库及旧解析精确匹配已知缺行记录时，为 2020 年 12 月六级第 1 套 Q26（id3253）补回原 PDF 的解析末句，并清理该解析的 OCR 标题；已自行修改的解析保留，答案 A 和词库不变，练习记录与错题保留。下载包不包含发布者的个人练习记录。

关闭网页浏览器不会停止本地服务，用完请在网页启动器控制窗中点击“关闭服务”。桌面版缺少 WebView2 时，可从[微软官网下载运行环境](https://developer.microsoft.com/microsoft-edge/webview2/)，或使用网页启动器版。

两个 Windows 包均为未签名便携版，可用发布页的校验文件核对下载。配套源码也可按版本单独下载。[v1.2.1 发布说明](https://github.com/ShepiTT/CET_practice_questions/releases/tag/v1.2.1) · [SHA-256 校验文件](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/SHA256SUMS.txt) · [v1.2.1 源码](https://github.com/ShepiTT/CET_practice_questions/archive/refs/tags/v1.2.1.zip)

打包与启动检查见 [Windows 版验证记录](reports/windows-release-validation-1.2.1.json)，公开附件大小、SHA-256 和匿名访问核验见 [下载校验记录](https://github.com/ShepiTT/CET_practice_questions/blob/main/reports/windows-release-publication-1.2.1.json)。本次单题解析更正的原 PDF 页码、哈希与改动范围见 [Q26 解析复核记录](reports/q3253-explanation-correction-20261110.json)。

## 界面展示

首页可按四级、六级和考试场次选卷。进入练习后，可用答题卡跳到指定题目，或展开听力原文与答案解析。

### 专项刷题 · 按题型集中练习

选择听力、选词填空、段落匹配或仔细阅读，筛选等级与题组数量；同一篇材料的题目会一起呈现。

![专项刷题的题型、等级与题组数量选择](docs/images/special-practice.jpg)

### 听力练习 · 播放、原文与题目同页

从题组起点播放录音，按需展开听力原文和解析。共享听力会明确标注实际来源，选项与判分始终对应同一套题。

![听力练习的播放控件、题号与选项](docs/images/listening-practice.jpg)

### 2026 年 6 月六级第 1 套

新增 55 道客观题，包含同卷选项、答案、解析及 7 组听力原文与播放定位。

![2026 年 6 月六级新卷的真实问句、选项与播放起点](docs/images/cet2026-practice.jpg)

以上为本地运行截图；GitHub 仓库提供代码与资料，不等同于已部署的公网网站。

## 主要功能

| 功能 | 使用方式 |
| --- | --- |
| 按卷练习 | 选择考试场次，按题组浏览现有听力和阅读题目。 |
| 专项刷题 | 按四级、六级或全部等级筛选，每次抽取 1–10 个题组，默认 3 组；换一批保留筛选条件。 |
| 随机练习 | 从可用题组中抽取练习，保留原文、词库、音频与解析。 |
| 听力播放 | 每组有播放按钮和起点定位，支持显示、隐藏听力原文。 |
| 作答与解析 | 提交后即时判分，可展开答案和详细解析；“显示所有答案”只查看答案，不写入练习记录。 |
| 进度与题号定位 | 查看本次已答数量和对错统计，通过答题卡跳到指定题目。 |
| 错题复习 | 按完整题组回看错题，并支持再次作答。 |
| 题库维护 | 从 PDF 导入题目，在后台手动校对或批量导入答案、解析。 |

### 省略卷如何练听力

11 份省略听力的第三套或合卷使用同场次、同等级且录音 SHA256 一致的完整来源卷。听力部分整套使用来源卷的题目、选项、答案、解析和练习记录，页面展示来源；其他题型仍使用所选试卷。

AB 卷的选项顺序可能不同，判分必须对应页面实际显示的选项。本项目的共享练习保持这两者一致，不将另一卷的答案字母套到当前选项上。该功能提供完整的听力练习，不宣称复刻省略卷未印出的独立选项顺序。

## 快速开始

主分支题库覆盖 2019 年 6 月至 2026 年 6 月，共有 99 份试卷及配套的答案 PDF 和听力 MP3，克隆后即可安装依赖启动，无需先重新下载或解析全部资料。分发数据库不包含个人练习历史与错题记录。

准备 Python（建议 3.10 或更新版本）和 Git，在终端执行：

```bash
git clone https://github.com/ShepiTT/CET_practice_questions.git
cd CET_practice_questions
python -m venv .venv
```

激活虚拟环境：

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

安装依赖并启动：

```bash
python -m pip install -r requirements.txt
python app.py
```

在浏览器打开 [http://127.0.0.1:5000](http://127.0.0.1:5000)。启动时会初始化 SQLite，并尝试导入尚未入库的 PDF；已有题目不会重新解析。解析扫描版 PDF 还需要相应 OCR 缓存或维护工具，不保证仅重新解析 PDF 就能重建全部人工校对结果。

### 添加新试卷

四级、六级共用一个导入命令。对于懒笔记格式，按试卷名称新建一份 JSON 配置，指定独立录音或共享来源。加上 `--fetch-source` 即可获取整卷 PDF、答案 PDF 和题型页面。下面的配置对应已收录的试卷，可用于验证本地环境。

```bash
python -m pip install -r requirements.txt lxml "PyMuPDF>=1.24,<2" "mutagen>=1.47,<2"
python import_paper.py papers/2026-06-CET6-2.json --fetch-source
python import_paper.py papers/2026-06-CET6-2.json --apply
```

第一条导入命令预览新增题数和文件，带 `--apply` 的命令写入题库。其他来源也可以用本地 PDF、MP3 和结构化题目 JSON 导入。[导入说明与数据格式](docs/import-paper.md)

### 补充或同步资料

需要补充四级、六级试卷、答案 PDF 和音频时运行：

```bash
python fetch_library.py --level all
```

2026 年 6 月六级第 1 套来自[懒笔记整卷及配套资源](https://english-exam.lazynote.cn/cet6/paper/2026-06-1/)，新增 55 题的选项、答案和解析已做同卷来源核对，见[内容核验](reports/cet-202606-import-content-review.json)及[正式导入记录](reports/cet-202606-import-applied.json)。写作和翻译保留在整卷 PDF 中，不提供自动判分。

此前资料来源为 [CET通](https://www.cettong.cn) 的公开仓库 [whoamiARC/cet-website](https://github.com/whoamiARC/cet-website)。工具保留已有文件，可重复运行。也可手动放入文件，并保持同名对应：

```text
data/2025-06-CET4-1.pdf
data/answers/2025-06-CET4-1.pdf
data/audio/2025-06-CET4-1.mp3
```

## 项目结构

```text
CET_practice_questions/
├── data/                 # 真题 PDF、共享听力映射
│   ├── audio/            # 听力 MP3
│   └── answers/          # 答案解析 PDF
├── docs/images/          # README 界面截图
├── instance/             # SQLite 数据库与本地运行记录
├── templates/            # 页面模板
├── scripts/              # 有证据和备份保护的数据修复工具
├── reports/              # 数据核对与验证记录
├── tests/                # 自动化测试
├── app.py                # Flask 程序与路由
├── models.py             # 数据库模型
├── parser.py             # PDF 题目提取
├── shared_listening.py   # 共享听力来源与完整性检查
├── fetch_library.py      # 同步真题、答案和音频
└── requirements.txt      # 运行依赖
```

技术栈：Flask、SQLAlchemy、SQLite、pdfplumber、Jinja2、Bootstrap 5。

## 数据状态与使用范围

2026 年 6 月四级三套卷共新增 140 道独立客观题。第 3 套第 1–25 题与第 1 套共享，第 26–55 题使用本卷材料。三套共 165 个可作答题位，答案均与南京大学自测页一致。[四级资料来源与核对记录](reports/cet4-2026-06.json)

2026-12-01 主分支新增 85 道独立客观题。2026 年 6 月六级第 2、3 套均可练习 55 题，其中第 3 套含 25 道共享听力题。第 3 套第 50 题按随卷 PDF 判 D，南京大学自测页给 B，题目解析已标出分歧。[本次资料来源与核对记录](reports/cet6-2026-06-sets-2-3.json)

截至 2026-11-10 的本地复核记录：5064 道题、703 个听力组；94 个 MP3 文件按音频哈希去重为 59 份独立录音。听力原文和播放起点均已填入，9 份省略卷可练完整 25 道共享听力题。本轮 378 项自动化测试通过，打包程序的启动与升级检查详见上方 Windows 版验证记录。

仍有部分听力逐词分歧，以及其他题型的历史缺题、排版或解析问题需要继续核对。题目数量完整、页面能打开或自动化测试通过，都不代表全库每一题已人工确认正确。

本仓库程序采用 [PolyForm Noncommercial 1.0.0](LICENSE) 许可证。试卷、答案和音频为第三方学习资料，权利归相应权利人；来源声明为免费、仅供个人学习使用，请遵守原始来源的使用范围。

## 导入答案

后台“一键导入”支持以下文本格式：

- `题号：第 1 题 答案：D 详解：...`
- `26 Blank 26... 答案：N (unique) ...`
- `Q1 - 第1页 ... 正确答案: B ...`

导入后应核对题号、选项与解析是否对应，特别注意不同卷的选项顺序。

## 验证与维护

运行自动化测试：

```bash
python -m pip install pytest lxml numpy beautifulsoup4 PyMuPDF mutagen
python -m pytest tests -q
```

文本排版的 JavaScript 测试还会使用本机 Node.js；未安装时对应测试会跳过。

启动本地网站后，可只读验证当前共享映射中每套卷的 25 个听力题位、选项、答案来源和音频分段请求：

```bash
python scripts/validate_shared_listening.py
```

共享映射在 [data/shared_listening.json](data/shared_listening.json)，来源核对见 [共享听力来源复核](reports/shared-listening-source-review-final-20261109.json)，本次分发数据库、媒体与运行检查见 [发布验收记录](reports/github-publication-validation-20261109.json)。共享页面会检查同场次同等级、录音哈希、来源 1–25 题、四个选项及题目指纹；检查失败时显示提示并停用该共享来源。

历史答案冲突和题库修订保留在 [id4912 复核](reports/listening-4912-review.json) 与 [前期题库修订记录](reports/review-completion-applied.json)。这些是对应阶段的证据，不代表后续全库逐词、逐题验收结论。日常使用直接运行仓库中的题库即可。
