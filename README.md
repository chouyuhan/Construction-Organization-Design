# 施工组织设计 · Agent 工作流交付仓库

> 用 Agent 工作流（DeepSeek Harness · Agent Teams）从零生成一份完整的《施工组织设计》：8 章正文、5 个附件、12 张工程图、1 份 Agent 工作流使用报告、1 个 model+harness 网页工作台、1 个单文件 exe。

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PyInstaller](https://img.shields.io/badge/PyInstaller-6.22-FF6B35)
![exe](https://img.shields.io/badge/exe-单文件%20%7C%20免安装%20%7C%20本地运行-2ea44f)
![GB/T 50502-2009](https://img.shields.io/badge/GB%2FT%2050502--2009-建筑施工组织设计规范-1f4e79)
![QA](https://img.shields.io/badge/QA-0%20error%20%7C%200%20warn-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 这是什么

课程作业「智能建造解决方案Ⅰ · 作业一」的完整交付仓库。工程对象是**同济大学新建综合楼区工程**（6 栋地上 12 层现浇钢筋混凝土框架 + 中心地下一层车库，基坑深 5.00 m，总工期 430 日历天）。

文本依据 GB/T 50502-2009《建筑施工组织设计规范》第 4 章编排。全部内容由 DeepSeek Harness 的 **Agent Teams** 模式产出：1 个主控 Agent（A00）负责编排、事实基线维护、冲突裁定执行与失败接管，12 个子 Agent 分头承担章节撰写、绘图、工作台构建与报告撰写；人工负责资料提供、口径裁定、逐页校核与最终定稿。

仓库里同时放了三样东西，它们互相可追溯：

| 层次 | 内容 | 在哪里 |
| --- | --- | --- |
| 正文源 | 11 份 Markdown（8 章，第 6 章拆 4 个子文件）+ 1 份报告 | [`chapters/`](chapters) |
| 图件源 | 12 张图的 PNG/SVG，附件 1 另附可编辑 DXF | [`attachments/`](attachments) |
| 结构化事实 | 32 条工程事实、9 条冲突裁定、40 条现行规范 | [`data/`](data) |
| 成品 | 施工组织设计 docx/pdf、报告 docx/pdf | [`deliverables/`](deliverables) |
| 工作台 | model+harness 工作台（可生成、可浏览）+ 单文件 exe | [`apps/harness/`](apps/harness)、[`dist/`](dist) |
| 可复现脚本 | 校验、绘图、组稿、打包 | [`tools/`](tools) |

一句话概括设计取舍：**正文、图件、数据、成品全部由脚本或 Markdown 生成，任何一张图都不许手改**；数字只有一处权威来源（[`docs/写作规范与事实基线.md`](docs/写作规范与事实基线.md)），其余全部由它派生。

---

## 30 秒上手

1. 取 exe（二选一）：仓库内直接下 [`dist/ConstructionHarness.exe`](dist/ConstructionHarness.exe)（42,578,253 B，约 40.6 MiB）；或从 [Releases](https://github.com/chouyuhan/Construction-Organization-Design/releases/latest) 下 CI 打包版（附 `.sha256` 可校验）。两者功能一致，单文件、免安装。
2. 双击运行。程序自动在 `127.0.0.1:8765` 起本地服务，并用默认浏览器打开页面（端口被占用则自动顺延 8766、8767 …，最多试 20 个）。
3. 点右上角 **「⚙ 模型」** 配置模型端点（默认 `DeepSeek-V4.1-Flash` + `https://agi.tongji.edu.cn/v1`，可改思考模式、上下文长度、输出长度、图片/文字识别开关）。**API Key 存在 `%APPDATA%\ConstructionHarness\model.json`，位于仓库之外，不入 Git。**
4. 页面是四区工作台：

| 区域 | 内容 |
| --- | --- |
| **左栏 · 工程数据** | 勾选要喂给模型的工程数据域（事实 / 冲突 / 规范 / 进度 / 章节 / 附件）；上传 pdf、dwg、png、jpg；查看运行留痕 |
| **中栏 · 卡片式组合** | 「当前状态 / 步骤 / 调用工具 / LAYER 1-6 工作流 / 评估与观测」五张卡实时刷新；顶部单选切换「工作流 / 思考链」；下方是对话区与输入框 |
| **右栏 · 输出** | 「本次输出 / 编制依据 / 工程概况 / 图表用于附录」四个页签；导出设计文本与附件 1~5 的 ZIP |
| **顶栏** | 状态机进度条（INTAKE → FACTBASE → CONFLICT → STANDARDS → OUTLINE → DRAFT → QA → ASSEMBLE → EXPORTED）+ 资料库抽屉（六个只读视图） |

关闭方式：任务管理器结束 `ConstructionHarness.exe`，或 `taskkill /IM ConstructionHarness.exe /F`。重复双击不会开第二个服务——程序检测到已有实例会把浏览器指过去然后自己退出。

想让它读**最新**的章节（而不是打包时的快照），把 exe 复制到仓库根目录再运行即可；也可以指定数据目录：

```powershell
.\dist\ConstructionHarness.exe --data-dir "E:\path\to\Construction-Organization-Design"
```

不打包直接跑源码：

```powershell
python apps\harness\backend\server.py --no-browser --port 8799
```

> 工作台**只向模型端点发起请求**，不上传任何仓库文件；工程事实、规范等数据是本地读取后拼进提示词的。

---

## 目录结构

```text
Construction-Organization-Design/
├── README.md                     本文件
├── LICENSE                       MIT
├── CONTRIBUTING.md               协作约定（分支、提交、PR 检查清单）
├── .gitignore                    忽略 __pycache__ / tools/bin / _tmp / .env 等
├── .github/                      Issue 模板、PR 模板、两个 Actions 工作流
│
├── chapters/                     正文源（Markdown，UTF-8，带 front-matter）
│   ├── ch01.md … ch05.md         第 1~5 章
│   ├── ch06_1_基坑支护.md         第 6 章拆成 4 个子文件
│   ├── ch06_2_主体框架.md
│   ├── ch06_3_砌体.md
│   ├── ch06_4_垂直运输与脚手架.md
│   ├── ch07.md, ch08.md          第 7~8 章
│   └── report_agent.md           Agent 工作流使用报告（无 front-matter）
│
├── attachments/                  12 张图，每张含 .png 与 .svg
│   ├── annex1/                   附件1 基坑支护结构设计方案图（fig6-1 平面 / fig6-2 剖面，另附 .dxf）
│   ├── annex2/                   附件2 楼面模板支架剖面图与梁柱节点图（fig6-3 / fig6-4）
│   ├── annex3/                   附件3 外脚手架布置图（fig6-5 平面 / fig6-6 剖面）
│   ├── annex4/                   附件4 进度计划横道图与劳动力曲线（fig4-1 / fig4-2）+ 图 3-1~3-3 + 进度计划表.csv
│   └── annex5/                   附件5 施工现场平面布置图（fig7-1）
│
├── data/                         结构化事实（由 docs/写作规范与事实基线.md 解析生成）
│   ├── project/project_facts.json    32 条工程事实 F-001~F-032
│   ├── project/conflicts.json        9 条冲突裁定 C-001~C-009
│   ├── project/schedule.json         61 项工作包，430 日历天 / 61 周
│   ├── standards/standards.json      40 条现行规范 S-01~S-40
│   ├── sources/                      【留痕层预留】仅有 .gitkeep，尚未落盘原始资料
│   └── evidence/                     【留痕层预留】仅有 .gitkeep，尚未落盘证据索引
│
├── docs/
│   ├── 写作规范与事实基线.md          唯一权威：事实、冲突裁定、规范清单、写作规范
│   ├── 章节大纲.md                   各章节结构与字数下限
│   ├── 模板支架计算书.md             附件2 的计算过程
│   ├── 环境与依赖.md                 依赖版本、字体、Word COM、验证脚本用法
│   └── GitHub使用说明.md             仓库运维手册（推送、分支、Actions、Release、排错）
│
├── qa/qa_report.json             质量校验结果（0 错误 0 警告 PASS）
│
├── deliverables/
│   ├── 施工组织设计.docx / .pdf        2.26 MB / 2.48 MB（PDF 125 页）
│   └── Agent工作流使用报告.docx / .pdf  62.0 KB / 560 KB（PDF 19 页）
│
├── apps/harness/
│   ├── backend/server.py         本地服务：路由、数据读取、POST 代理、SSE 事件流、路径安全、单实例、日志
│   ├── backend/agent.py          model+harness 运行时：工具系统、上下文管理、执行编排（Agent 循环）
│   ├── backend/config_store.py   模型配置（%APPDATA%，不入库）与 RunRecord 留痕读写
│   ├── backend/build_exe.py      PyInstaller 打包脚本（含 PyMuPDF）
│   ├── web/index.html            单页应用：四区工作台（CSS/JS 全内联，零 CDN）
│   └── README.md                 工作台说明（参数、接口、打包、常见问题）
│
├── tools/
│   ├── qa_check.py               文本质量校验（L1 结构 + L2 一致性），输出 qa/qa_report.json
│   ├── build_data.py             从写作基线解析出 data/ 下三个 JSON
│   ├── build_docx.py             Markdown → Word（封面、目录域、正文、附件）
│   ├── build_pdf.py              docx → PDF（Word COM，失败回退 LibreOffice）
│   ├── figs/                     5 个 matplotlib 脚本 + 1 个 ezdxf 脚本 + D2 备选渲染器
│   └── verify/                   5 个校验小工具（PDF 拆页、联系表、数汉字、裁图）
│
├── dist/ConstructionHarness.exe  单文件工作台（PyInstaller --onefile --noconsole，约 40.6 MiB）
│
├── agents/prompts/               【留痕层预留】仅有 .gitkeep
├── contracts/                    【留痕层预留】仅有 .gitkeep
├── runs/                         【留痕层预留】仅有 .gitkeep，无任何 RunRecord
└── reports/                      【留痕层预留】仅有 .gitkeep（报告正文在 chapters/report_agent.md）
```

> 标【留痕层预留】的目录（`runs/`、`contracts/`、`reports/`、`agents/prompts/`、`data/sources/`、`data/evidence/`）目前只有 `.gitkeep` 占位，**没有任何数据**。它们是为后续「运行留痕 / 数据契约 / 证据索引」预留的位置，README 与报告里都不把它们算作已完成的交付物。
>
> 工作台 v1.1 起会把**本次会话的 RunRecord** 落盘到自己的运行留痕目录（`%APPDATA%\ConstructionHarness\runs\`），字段为模型 ID、提示词哈希、上下文来源、步骤、工具调用、Token、耗时与错误，与报告 6.2 节的约定对齐。该目录位于仓库之外，不影响 `runs/` 的留痕层状态，也不入库。

---

## 交付物清单

| 文件 | 说明 | 规模 |
| --- | --- | --- |
| `chapters/ch01.md` | 第 1 章 编制依据 | 4,474 汉字 |
| `chapters/ch02.md` | 第 2 章 工程概况 | 4,925 汉字 |
| `chapters/ch03.md` | 第 3 章 施工部署 | 9,513 汉字 |
| `chapters/ch04.md` | 第 4 章 施工进度计划 | 6,070 汉字 |
| `chapters/ch05.md` | 第 5 章 施工准备与资源配置计划 | 6,314 汉字 |
| `chapters/ch06_1_基坑支护.md` | 6.1 基坑支护施工 | 7,121 汉字 |
| `chapters/ch06_2_主体框架.md` | 6.2 主体结构框架施工 | 6,364 汉字 |
| `chapters/ch06_3_砌体.md` | 6.3 砌体框架分隔墙施工 | 3,588 汉字 |
| `chapters/ch06_4_垂直运输与脚手架.md` | 6.4 垂直运输机械与脚手架 | 5,429 汉字 |
| `chapters/ch07.md` | 第 7 章 施工现场平面布置 | 6,095 汉字 |
| `chapters/ch08.md` | 第 8 章 主要施工管理计划 | 8,172 汉字 |
| `chapters/report_agent.md` | Agent 工作流使用报告 | 8,705 汉字 |
| `attachments/annex1/fig6-1.*` | 附件1 基坑支护结构平面布置图（PNG/SVG/DXF） | 175 KB / 153 KB / 78 KB |
| `attachments/annex1/fig6-2.*` | 附件1 基坑支护结构剖面图 1-1（PNG/SVG/DXF） | 130 KB / 38 KB / 86 KB |
| `attachments/annex2/fig6-3.*` | 附件2 楼面模板支架剖面图 | 137 KB |
| `attachments/annex2/fig6-4.*` | 图 6-4 梁柱节点模板构造图 | 109 KB |
| `attachments/annex3/fig6-5.*` | 附件3 外脚手架平面布置图 | 133 KB |
| `attachments/annex3/fig6-6.*` | 附件3 悬挑脚手架剖面图 | 189 KB |
| `attachments/annex4/fig4-1.*` | 附件4 施工总进度计划横道图（61 项工作包） | 402 KB |
| `attachments/annex4/fig4-2.*` | 图 4-2 劳动力动态曲线（峰值 386 人，第 24 周） | 175 KB |
| `attachments/annex4/fig3-1.*` ~ `fig3-3.*` | 图 3-1 施工总体流程图 / 图 3-2 施工段划分图 / 图 3-3 项目管理组织机构图 | 188 / 242 / 134 KB |
| `attachments/annex5/fig7-1.*` | 附件5 施工现场平面布置图 | 414 KB |
| `docs/模板支架计算书.md` | 附件2 的支架验算过程（立杆稳定、次楞、主楞、扣件抗滑） | 6,138 B |
| `deliverables/施工组织设计.docx` | 成品 Word（封面 + 目录域 + 8 章 + 5 附件） | 2,373,353 B |
| `deliverables/施工组织设计.pdf` | 成品 PDF，逐页目视校核过 | 2,604,100 B / 125 页 |
| `deliverables/Agent工作流使用报告.docx` | 报告成品 Word | 62,322 B |
| `deliverables/Agent工作流使用报告.pdf` | 报告成品 PDF | 573,223 B / 19 页 |
| `dist/ConstructionHarness.exe` | model+harness 工作台单文件 exe | 42,578,253 B（约 40.6 MiB） |
| `qa/qa_report.json` | 质量校验结果（每章问题清单 + 全局一致性） | 21,417 B |

12 张 PNG 合计 2,427,865 B（约 2.3 MB），每张另有同尺寸 SVG 便于无损缩放；附件 1 的 `.dxf` 可在 AutoCAD / QCAD / LibreCAD 中打开并增量修改。

---

## 工程质量数据

| 指标 | 数值 | 口径 |
| --- | --- | --- |
| 汉字总数（全文口径） | **77,053** | 12 份文件（11 章 + 报告）含 front-matter、表格、图注 |
| 汉字总数（正文口径） | **76,770** | 同上，剥离 front-matter |
| QA 统计字数 | **68,065** | `qa_check.py` 只统计 11 份章节文件，不含 `report_agent.md`（8,705 字） |
| 章节文件 | 11 份 | `chapters/ch01.md` … `ch08.md`（第 6 章 4 个子文件） |
| 工程图 | 12 张 | PNG + SVG 各 12，附件 1 另有 2 个 DXF |
| 工程事实 | 32 条 | `data/project/project_facts.json` |
| 冲突裁定 | 9 条 | `data/project/conflicts.json` |
| 规范核验 | 40 条 | `data/standards/standards.json`（S-01~S-40，全部现行有效） |
| 进度计划工作包 | 61 项 | `data/project/schedule.json`，430 日历天 / 61 周 |
| QA 结论 | **0 错误 / 0 警告 / PASS** | `qa/qa_report.json` |

三个数字的关系：`76,770 − 8,705 = 68,065`（QA 只扫 11 章），`77,053 − 76,770 = 283`（11 份 front-matter 的标题、技能名与 Agent 编号）。引用时请注明口径，不要混用。复核命令见下方「可复现」一节的 `count_words.py`。

QA 脚本查的是「能被机器判定的错误」，不是「写得好不好」：

- **L1 结构校验（error）**：章节文件存在、front-matter 六个字段齐全（`chapter`/`title`/`contribution`/`agents`/`skills`/`run_id`）、无占位符（`TODO`/`TBD`/`待补`/`此处略`）、无四级标题 `####`；**warn 级**：汉字数低于该章下限、`##` 节后 400 字符内没有 `> 贡献标注`、正文含 HTML 标签。
- **L1 引用完整性（error）**：正文里每个 `![](相对路径)` 指向的图必须真实存在（本仓库 12 张图全部命中）。
- **L2 一致性校验（error）**：不得出现已废止规范（GB 50204-2002、JGJ 130-2001、GB 50202-2002、GB 50007-2002）、脚手架钢管必须是 Φ48.3×3.6（不得 Φ51×3.5）、基坑深度必须是 5.00 m（不得 5.45 m）、不得出现「现场宿舍」（与 C-004 裁定冲突）；**warn 级**：外脚手架不得写成「仅落地式」（与 C-003 裁定冲突）。
- **L2 全局口径（warn）**：全篇必须出现 430 日历天 / 90.7 m / Φ48.3×3.6 / ST70/27 四个关键口径，缺一个报一条警告。

「引用已废止规范」这条规则带否定语境白名单：命中后脚本会看**同一行**有没有「废止 / 替代 / 作废 / 不再执行」，有则跳过——因为那是在**说明旧版已废止**，不是在**执行旧版**。这条白名单是踩过坑之后加的：没有它，第 1 章「编制依据」里每一句「GB 50204-2002 已废止」都会变成误报。其余规则（Φ51×3.5、基坑 5.45 m、现场宿舍、占位符）没有白名单，命中即报。

---

## 人机贡献如何标注

每份章节文件的 front-matter 有一个 `contribution` 字段：

```yaml
---
chapter: 3
title: 施工部署
contribution: H+A        # H=人工主导 / A=Agent 主导 / H+A=人机协同
agents: [A05]
skills: [施工部署编排, 施工段划分]
run_id: RUN-20261213-003
words: 8076
---
```

正文里有两级标注，粒度不同、用途不同：

| 标注 | 位置 | 含义 |
| --- | --- | --- |
| `> 贡献标注：[H+A] 人机协同 —— …` | 每个 `##` 节标题之后、首段之前，单独一行 | 这一**节**整体由谁完成，附带 RUN 编号、Agent 编号、所用 Skill |
| `[H]` / `[A]` / `[H+A]` | 段首，每节 1~3 处 | 这一**段**的归属：`[H]` 人工独立完成、`[A]` Agent 独立生成且人工未改、`[H+A]` 人工修改了 Agent 草稿 |

约定是「节级标注必填、段级标注克制」：节级标注让读者知道这一节的产出主体，段级标注只在真正需要区分的地方出现，避免满篇 `[A]` 变成噪声。11 份章节的 `contribution` 全部为 `H+A`——人工提供了全部原始资料、9 条冲突裁定与逐页校核意见，Agent 承担了段落撰写、规范比对与图件绘制。

报告的实测比例、失败模式与留痕缺口见 [`chapters/report_agent.md`](chapters/report_agent.md)。

---

## 可复现

全部图件与文档都能从源文件重新生成。依赖安装见 [`docs/环境与依赖.md`](docs/环境与依赖.md)，在仓库根执行：

```powershell
# 1) 结构化事实：从写作基线解析出 data/ 下三个 JSON
python tools\build_data.py

# 2) 12 张图：5 个 matplotlib 脚本 + 1 个 ezdxf 脚本（附件1 出 DXF）
#    顺序有讲究：draw_annex1.py 会用 dxf_lib 重画并覆盖 fig6-1/fig6-2 的 PNG，
#    所以它必须放在 fig_civil.py 之前；fig_civil.py 再跑一次，交付的才是最终版 PNG。
python tools\figs\fig_flow.py        # 图 3-1 / 3-2 / 3-3
python tools\figs\fig_scaffold.py    # 图 6-5 / 6-6（附件3）
python tools\figs\fig_schedule.py    # 图 4-1 / 4-2（附件4，读 schedule.json）
python tools\figs\fig_site.py        # 图 7-1（附件5）
python tools\figs\draw_annex1.py     # 附件1 的 fig6-1/fig6-2，ezdxf 出 DXF + PNG
python tools\figs\fig_civil.py       # 图 6-1~6-4（附件1/2）—— 必须最后跑，覆盖上面那版 PNG

# 3) 质量校验：0 错误 0 警告才算通过
python tools\qa_check.py

# 4) 组稿：Markdown → Word（正文 + 附件），报告单独一份
python tools\build_docx.py
python tools\build_docx.py --report

# 5) Word → PDF（需要本机装 Microsoft Word）
python tools\build_pdf.py

# 6) 打包工作台 exe
python apps\harness\backend\build_exe.py
```

一条命令重出全部图件（PowerShell）：

```powershell
# 注意 draw_annex1.py 要排在 fig_civil.py 之前（原因见上面第 2 步的注释）
$order = 'fig_flow.py','fig_scaffold.py','fig_schedule.py','fig_site.py','draw_annex1.py','fig_civil.py'
$order | ForEach-Object { python (Join-Path 'tools\figs' $_) }
python tools\figs\make_social_preview.py   # 顺带重出仓库社交预览图（可选）
```

bash 版本：

```bash
for f in fig_flow fig_scaffold fig_schedule fig_site draw_annex1 fig_civil; do python "tools/figs/$f.py"; done
python tools/qa_check.py && python tools/build_docx.py && python tools/build_docx.py --report && python tools/build_pdf.py
```

计数复核：

```powershell
python tools\verify\count_words.py      # 逐章全文/正文两个口径 + 合计
```

---

## 已知问题

诚实列在下面，不藏：

1. **exe 端的 QA 规则与脚本端曾不一致**。`tools/qa_check.py` 早已加上「废止/替代/作废/不再执行」否定语境白名单，但打包进 exe 的 `server.py` 一度只查字数与贡献标注，导致 exe 页面显示 3 条脚本端并不存在的误报；同时行号按剥离 front-matter 后的正文计算，ch01 报「第 95 行」而实际在文件第 104 行（差 9 行 = front-matter 行数）。两处缺陷已定位并修复（规则表对齐 + 行号偏移补偿），`/api/chapters` 复测 ch01 问题数为 0、行号等于文件真实行号。
2. ~~**`runs/` 只有 `.gitkeep`，没有 RunRecord**。`run_id` 只是字符串标识，无法反查模型版本、提示词、耗时或 Token 消耗。~~ —— 部分修复：工作台 v1.1 已实现 model+harness 运行时，每次对话都会落盘 RunRecord（模型 ID、提示词哈希、上下文来源、步骤、工具调用、Token、耗时、错误）到 `%APPDATA%\ConstructionHarness\runs\`。**仍存缺口的是历史章节**：11 份正文的 front-matter 里 `run_id` 仍只是标签（`RUN-20261213-003` 等），当次运行的模型版本、提示词与 Token 无从反查。
3. **`contracts/`、`agents/prompts/`、`data/sources/`、`data/evidence/` 同样只有 `.gitkeep`（占位，无内容）**。数据契约与证据索引目前以 `docs/写作规范与事实基线.md` 的表格形式存在，没有落成独立的契约文件。
4. **报告第 5 章的两项「改进方向」是方案，不是已执行的实验**：严格对照实验（同任务下 Agent 独立完成 vs 人机协同的质量/耗时对比）没有做；独立红队评审没有做，只落地了规则化的 QA 脚本。文中已逐处标注「方案」。
5. ~~`tools/verify/` 下 5 个脚本把仓库根写死成作者本机绝对路径~~ —— 已修：5 个脚本改为从自身位置推导仓库根（`tools/verify/` 上两级），可用环境变量 `COD_ROOT` 覆盖。换机器直接能跑。
6. **`tools/bin/` 的 D2 与 PlantUML 未入库**（体积 40 MB 以上，已在 `.gitignore` 中忽略）。它们是流程图渲染的备选方案，最终 12 张图全部由 matplotlib / ezdxf 出图，不依赖它们。
7. **PDF 依赖本机 Microsoft Word**（`build_pdf.py` 走 Word COM，失败才回退 LibreOffice）。在 Linux CI 上只能做 QA 校验，无法复现 PDF。

---

## 免责声明

**本仓库是课程作业，不是可施工文件。**

- 全部工程数据来自课堂提供的图纸与参考文本，未经现场踏勘核实；
- 全部方案、计算与验算未经注册结构工程师 / 注册建造师审核；
- 基坑支护、模板支架、外脚手架等危大工程内容仅用于教学演示，**不得**直接用于实际工程的施工组织、报价、报审或安全交底；
- 如需用于真实工程，必须由具备相应资质的单位与注册执业人员重新计算、复核并签章。

---

## 许可与致谢

代码与文档以 [MIT License](LICENSE) 发布，版权归 周宇瀚（Zhou Yuhan）所有。

致谢：

- 课程「智能建造解决方案Ⅰ」提供的工程图纸与参考文本；
- DeepSeek Harness 提供的 Agent Teams 运行时；
- [ezdxf](https://github.com/mozman/ezdxf)（DXF 生成与 matplotlib 后端）、[matplotlib](https://matplotlib.org/)、[python-docx](https://github.com/python-openxml/python-docx)、[PyMuPDF](https://github.com/pymupdf/PyMuPDF)、[PyInstaller](https://pyinstaller.org/)；
- 全部规范条文引自住房和城乡建设部及国家标准化管理委员会发布的现行标准，标准文本版权归各发布机构所有。

---

## 相关文档

| 文档 | 内容 |
| --- | --- |
| [`docs/写作规范与事实基线.md`](docs/写作规范与事实基线.md) | 唯一权威：32 条事实、9 条裁定、40 条规范、写作与图表规范 |
| [`docs/章节大纲.md`](docs/章节大纲.md) | 各章节结构与字数下限 |
| [`docs/环境与依赖.md`](docs/环境与依赖.md) | Python 依赖版本、中文字体、Word COM、验证脚本用法 |
| [`docs/GitHub使用说明.md`](docs/GitHub使用说明.md) | 推送、分支、Actions、Release、LFS、排错、**仓库优化清单（About / topics / 社交预览 / 合并策略 / 分支保护）** |
| [`apps/harness/README.md`](apps/harness/README.md) | 工作台参数、HTTP 接口、打包、常见问题 |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | 分支、提交、PR 检查清单、代码与图件规范 |
| [`chapters/report_agent.md`](chapters/report_agent.md) | Agent 工作流使用报告（架构、性能边界、贡献比例、不足） |
