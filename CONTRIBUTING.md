# 贡献指南

本仓库是课程作业仓库，但按真实工程仓库的方式协作。提交前请读完这一页——尤其是「不许手改」和「数字只有一处权威」两条。

---

## 一、动手前

1. 装好环境，跑通校验：见 [`docs/环境与依赖.md`](docs/环境与依赖.md)。验收标准是 `python tools\qa_check.py` 输出 `结论：PASS`、退出码 0。
2. 先开 Issue 再动手。Issue 模板有三类：Bug（数字/渲染错）、Feature（新增内容）、Chapter Review（章节技术复核）。
3. 从最新 `main` 切分支，不要直接在 `main` 上改。

```powershell
git switch main
git pull --ff-only
git switch -c fix/基坑深度-5.45
```

分支前缀：`feat/` 新增内容、`fix/` 修错、`docs/` 只改文档、`chore/` 构建依赖、`fig/` 只改图件脚本。

---

## 二、三条硬规则

### 1. 数字只有一处权威

全部工程事实、冲突裁定、规范清单都写在 [`docs/写作规范与事实基线.md`](docs/写作规范与事实基线.md)。`data/` 下的三个 JSON 由 `tools/build_data.py` 从它解析生成，**不要手改 JSON**。

要改某个数字（例如基坑深度），改基线里的 F-0xx 条目，再重跑 `build_data.py`，然后重跑 `qa_check.py`。改了正文却没改基线，下次重建就会被打回。

### 2. 不许手改派生物

| 派生物 | 由谁生成 | 正确做法 |
| --- | --- | --- |
| `attachments/**/*.png`、`*.svg`、`*.dxf` | `tools/figs/*.py` | 改脚本，重跑脚本 |
| `deliverables/*.docx` | `tools/build_docx.py` | 改 `chapters/`，重组稿 |
| `deliverables/*.pdf` | `tools/build_pdf.py` | 改 docx 源，重导出 |
| `data/**/*.json` | `tools/build_data.py` | 改基线，重解析 |
| `qa/qa_report.json` | `tools/qa_check.py` | 改正文，重校验 |
| `dist/*.exe` | `apps/harness/backend/build_exe.py` | 改源码，重打包 |

在 Word 里直接改 docx、用 Photoshop 修 PNG、手工编辑 JSON，都会在下次重建时被覆盖，并且让「可复现」这条承诺失效。

### 3. 提交必须过 QA

```powershell
python tools\qa_check.py
if ($LASTEXITCODE -ne 0) { Write-Error 'QA 未通过，不要提交' }
```

QA 会拦下这些（error 级）：占位符（`TODO`/`TBD`/`待补`/`此处略`）、四级及以上标题（`####`）、已废止规范（GB 50204-2002、JGJ 130-2001 等）、Φ51×3.5、基坑深 5.45 m、「现场宿舍」；warn 级：正文含 HTML 标签、章节字数低于下限、`##` 节缺少贡献标注、外脚手架「仅落地式」。只有「引用已废止规范」这条带否定语境白名单——同一行出现「废止/替代/作废/不再执行」时放行，因为那是在说明旧版已废止，不是执行旧版。

---

## 三、提交信息

Conventional Commits 中文版：`<type>(<scope>): <不超过 50 字的中文简述>`。

```text
fix(ch06.4): 悬挑架工字钢锚固长度由 1.2 m 改为 2.1 m

C-006 裁定后钢管改为 Φ48.3×3.6，原锚固长度按 Φ51 计算已失效。
同步更新附件3 的 fig6-6 剖面标注与表 6-6。

Refs #18
```

`type` 取 `feat`/`fix`/`docs`/`chore`/`refactor`/`fig`/`qa`；`scope` 用章节号（`ch06.4`）、目录名（`figs`、`qa`）或模块名（`harness`、`readme`）。

不要写「update」「改了一些东西」「最终版2」这类信息量为零的提交。

---

## 四、PR 检查清单

开 PR 时套用 [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)，逐条勾选：

- [ ] `python tools\qa_check.py` 通过（0 错误 0 警告）
- [ ] 若改了数字，已同步 `docs/写作规范与事实基线.md` 并重跑 `build_data.py`
- [ ] 若改了图，图件由脚本重出，没有手改 PNG/SVG
- [ ] 若改了 docx/pdf，已重跑 `build_docx.py` 与 `build_pdf.py`
- [ ] 提交信息符合规范，关联了 Issue
- [ ] 没有把 `tools/bin/`、`_tmp/`、`.env`、密钥、字体文件加进暂存区

合并用 **Squash and merge**，合并后删分支。

---

## 五、代码与图件风格

- Python：3.12 语法，4 空格缩进，文件头 `# -*- coding: utf-8 -*-`，中文注释；脚本必须能用 `python 路径\脚本.py` 从仓库根直接跑，不依赖 `cd`。
- 图件：只用 matplotlib / ezdxf 出图，图内中文用 SimHei，负号用 `axes.unicode_minus = False`；每张图同时输出 `.png`（`dpi=200`，与现有 6 个绘图脚本一致）与 `.svg`。
- 正文：UTF-8 无 BOM；标题最多三级；每节开头带 `> 贡献标注：[H+A] 人机协同 —— …`；图表必须有编号与图注。
- 禁止：在正文里粘贴规范全文（只引用标准号与条文号）、提交商业字体文件、提交任何密钥。

---

## 六、遇到问题

环境问题看 [`docs/环境与依赖.md`](docs/环境与依赖.md) 第八节；Git 与 Actions 问题看 [`docs/GitHub使用说明.md`](docs/GitHub使用说明.md) 第十节。两边都没有的，开 Issue 并附上完整报错与 `python --version`。
