# GitHub 使用说明（仓库运维手册）

> 面向本仓库的**可执行**运维手册：从首次推送到日常协作、从大文件策略到 Actions、从版本号到排错。每条命令都在 Windows PowerShell 下实测过；需要 bash 的地方单独标注。

仓库地址：<https://github.com/chouyuhan/Construction-Organization-Design>
默认分支：`main`　　License：MIT　　所有者：周宇瀚（Zhou Yuhan）

---

## 一、仓库定位与信息架构

这个仓库不是「一个项目一份文档」，而是「一份文档的完整生产链」。目录按**数据的流向**分层，而不是按文件类型堆在一起：

```text
原始资料（不入库） → data/sources/    （留痕层预留，当前只有 .gitkeep）
       ↓ 人工提取 + 冲突裁定
唯一权威 → docs/写作规范与事实基线.md
       ↓ tools/build_data.py 解析
结构化事实 → data/project/*.json、data/standards/standards.json
       ↓ 章节 Agent 撰写（引用 F-xxx / C-xxx / S-xx）
正文源 → chapters/*.md
       ↓ tools/qa_check.py 校验
校验结果 → qa/qa_report.json
       ↓ tools/build_docx.py + tools/build_pdf.py
成品 → deliverables/*.docx、*.pdf

旁支：tools/figs/*.py → attachments/annexN/*.png|.svg|.dxf（图件源）
旁支：apps/harness/ + data/ + chapters/ + qa/ → dist/ConstructionHarness.exe（工作台）
```

为什么这样分：

| 目录 | 角色 | 为什么不能合并到别处 |
| --- | --- | --- |
| `chapters/` | 正文**源** | 它是 Markdown，是唯一可编辑的正文形态；docx/pdf 都是派生物，改正文必须改这里 |
| `attachments/` | 图件**源** | 图由脚本生成，PNG/SVG 是产物；放在这里是为了让正文的相对路径 `../attachments/annexN/figX-Y.png` 在 GitHub 上能直接预览 |
| `data/` | 结构化事实 | 工作台靠 JSON 渲染表格；它由 `docs/写作规范与事实基线.md` 解析而来，是「同一份事实的机器可读副本」，不是第二份真相 |
| `qa/` | 校验结果 | 需要入库，因为「QA 通过」是可复核的证据，不能只存在于某人的终端输出里 |
| `deliverables/` | 成品 | 交作业要的是 docx/pdf，评审不装 Python 也能打开 |
| `apps/` | 工作台 | 独立于内容生产链，删掉它不影响正文与图件 |
| `tools/` | 可复现脚本 | 图件与文档的「源代码」；没有它，`attachments/` 与 `deliverables/` 就成了不可复现的黑盒 |
| `runs/`、`contracts/` | 留痕层**预留** | 计划放 RunRecord 与数据契约，当前为空，只有 `.gitkeep` 占位 |

一条判断准则：**能由脚本重新生成的，永远不入库当唯一副本**。所以 `_tmp/`、`apps/harness/build/`、`*.spec`、`__pycache__/`、`tools/bin/` 全部在 `.gitignore` 里。

---

## 二、首次推送

### 2.1 本地已有仓库的情况

本仓库**已完成首次推送**：`main` 上有 4 个提交、3 个 tag（`v1.0.0`、`v1.0.1`、`v1.0.2`），`origin` 指向 <https://github.com/chouyuhan/Construction-Organization-Design.git>。下面这段是**从零重建**时的做法（换机器、重新初始化时用），日常改动用第三节的流程。

```powershell
cd "E:\1_softwafe body\7_AI and LLM Agent\DataBank\workspace\Construction-Organization-Design"

# 1) 确认身份（只影响本仓库，不改全局）
git config user.name  "Zhou Yuhan"
git config user.email "202219110323@stu.cdut.edu.cn"

# 2) 看看到底会提交什么——这一步不要跳过
git add -A
git status --short

# 3) 首次提交
git commit -m "chore: 初始化仓库，导入施工组织设计与 Agent 工作流交付物"

# 4) 推送并建立上游跟踪
git push -u origin main
```

### 2.2 没有 gh CLI 时怎么认证

本机**没有**安装 `gh`，用 HTTPS + Windows 凭据管理器即可。先确认凭据助手已启用：

```powershell
git config --get credential.helper    # 期望输出 manager
```

若不是 `manager`，设置一次：

```powershell
git config --global credential.helper manager
```

首次 `git push` 会弹窗要求登录。推荐用 **Personal Access Token（fine-grained）** 代替密码：

1. 打开 <https://github.com/settings/personal-access-tokens/new>；
2. Repository access 选 `Only select repositories` → 勾选本仓库；
3. Permissions 里 `Contents` 给 **Read and write**，`Metadata` 自动只读；
4. 生成后立刻复制（只显示一次），在弹窗里当密码粘贴，用户名填 GitHub 用户名。

成功后 Windows 凭据管理器会记住它，后续不用再输。凭据失效时按第十节 Q2 处理。

### 2.3 建议的 git config

```powershell
# 换行：Windows 上 true = 提交时 LF、检出时 CRLF；本仓库以 Markdown 为主，保持默认即可
git config core.autocrlf true

# 中文文件名不要转义，git status 里直接显示中文
git config core.quotepath false

# 让 diff 更好读（可选）
git config diff.algorithm histogram
git config merge.conflictstyle zdiff3
```

`core.quotepath false` 这条对本仓库几乎是必需的——`chapters/ch06_1_基坑支护.md` 这类文件名不设它就会显示成 `\346` 转义串。

### 2.4 首次推送前的自检

```powershell
# 确认没有被误加的大文件或密钥
git ls-files | Select-String -Pattern 'tools/bin|\.env|\.key|secrets' 
git count-objects -vH
```

`git ls-files` 那两条**必须为空**。若命中，先 `git rm --cached <路径>` 再提交。

---

## 三、日常协作流

### 3.1 主干模型

单人 + 多 Agent 协作，采用「短分支 + Squash merge」：

```text
Issue（描述要改什么、为什么）
   ↓
分支 feat/xxx 或 fix/xxx（从最新 main 切出）
   ↓
本地改 + 跑 python tools/qa_check.py（必须 PASS）
   ↓
Pull Request（套用 .github/PULL_REQUEST_TEMPLATE.md 检查清单）
   ↓
Review（技术复核用 chapter_review.md 模板）
   ↓
Squash and merge → 删除分支
```

### 3.2 分支命名

| 前缀 | 用途 | 示例 |
| --- | --- | --- |
| `feat/` | 新增内容或功能 | `feat/ch06-4-悬挑架验算` |
| `fix/` | 修错（数字、口径、渲染） | `fix/基坑深度误写` |
| `docs/` | 只改文档，不动正文数字 | `docs/README-目录树` |
| `chore/` | 构建、依赖、打包 | `chore/升级-pyinstaller` |
| `fig/` | 只改图件脚本 | `fig/fig6-5-连墙件` |

分支名用**小写英文 + 连字符**，需要中文时用短横线分隔的英文描述，避免 `git` 在 URL 与 Shell 里的转义问题。

### 3.3 提交信息（Conventional Commits 中文版）

```text
<type>(<scope>): <中文简述，不超过 50 字>

<可选正文：为什么改，改了什么口径，影响了哪些章节/图>

<可选脚注：Refs #12>
```

`type` 取值：`feat` / `fix` / `docs` / `chore` / `refactor` / `fig` / `qa`。
`scope` 用章节号、目录名或模块名：`ch06.4`、`qa`、`figs`、`harness`、`readme`。

好例子：

```text
fix(ch06.4): 悬挑架工字钢锚固长度由 1.2 m 改为 2.1 m

C-006 裁定后钢管改为 Φ48.3×3.6，原锚固长度按 Φ51 计算已失效。
同步更新附件3 的 fig6-6 剖面标注与表 6-6。

Refs #18
```

坏例子（不要这样）：

```text
update
改了一些东西
最终版最终版2
```

### 3.4 一个完整示例

假设要修第 6.1 节里「基坑深 5.45 m」的笔误：

```powershell
# 1) 先开 Issue（在网页上），记下编号，假设是 #23

# 2) 同步主干并切分支
git switch main
git pull --ff-only
git switch -c fix/基坑深度-5.45

# 3) 改文件（改完必须重跑校验）
python tools\qa_check.py
# 期望：章节 11/11  汉字 76057  错误 0  警告 0  结论：PASS

# 4) 提交
git add chapters/ch06_1_基坑支护.md
git commit -m "fix(ch06.1): 基坑深度统一为 5.00 m（-0.450 → -5.450）" -m "C-002 裁定：5.45 是标高误写，挖深为 5.00 m。Refs #23"

# 5) 推送并开 PR
git push -u origin fix/基坑深度-5.45
```

推送后 GitHub 会给出开 PR 的链接。PR 描述直接套模板检查清单。合并时选 **Squash and merge**，合并提交信息就用 PR 标题。

```powershell
# 6) 合并后清理本地分支
git switch main
git pull --ff-only
git branch -d fix/基坑深度-5.45
```

### 3.5 没有 gh CLI 时的分支直推

本机未安装 `gh`，`Issue` 与 `PR` 只能在网页上补开。若一次改动较大、希望先在远端留档再进主干，可先推分支、再把主干快进到该分支：

```powershell
git switch -c feat/harness-agent-workbench
git add -A
git commit -m "feat(harness): 新增 model+harness 工作台后端代理与 SSE 事件流"
git push -u origin feat/harness-agent-workbench
# 远端分支已留档，PR 可随后在网页补开

git switch main
git merge --ff-only feat/harness-agent-workbench
git push origin main
```

这条路径绕过了 3.1 的「PR 后合并」环节，属于 3.1 规则的例外，仅在单人仓库、无人协作评审时使用；多人协作时仍应走 PR。

---

## 四、大文件与 Git LFS

### 4.1 本仓库的大文件盘点

| 文件 | 体积 | 处理方式 |
| --- | --- | --- |
| `deliverables/施工组织设计.docx` | 2,373,353 B（约 2.26 MB） | **直接入库** |
| `deliverables/施工组织设计.pdf` | 2,604,100 B（约 2.48 MB） | **直接入库** |
| `deliverables/Agent工作流使用报告.docx` | 63,514 B | 直接入库 |
| `deliverables/Agent工作流使用报告.pdf` | 573,223 B | 直接入库 |
| `dist/ConstructionHarness.exe` | 42,578,253 B（约 40.6 MiB） | **直接入库**，同时作为 Release 资产 |
| `attachments/**/*.png` | 12 张共 2,427,865 B | 直接入库（正文要引用，必须能预览） |
| `tools/bin/`（D2、PlantUML） | 40 MB 以上 | **不入库**，`.gitignore` 已忽略 |

结论：**本仓库不需要 Git LFS**。除 `dist/ConstructionHarness.exe`（约 40.6 MiB）外，其余入库文件都在 12 MB 以内，全部远低于 GitHub 单文件 100 MB 硬上限与 50 MB 警告线；普通 clone 即可。exe 体积偏大是因为打进了 PyMuPDF（约 30 MiB，用于解析上传的 PDF）与 `deliverables/`（约 5 MiB，用于「导出设计文本」按钮），用 `build_exe.py --no-pdf` 可打出不含 PyMuPDF 的更小版本（PDF 仅登记不解析）。

### 4.2 什么情况下才启用 LFS

只有满足下面任一条件才值得引入 LFS（它会带来额外配额与 clone 门槛）：

- 单文件超过 50 MB（例如把 12 张图换成 600 dpi 的 TIFF）；
- 二进制文件历史版本很多，且每个版本都要留（例如 exe 每次打包都提交一次）；
- 仓库总体积超过 1 GB。

### 4.3 需要时的 LFS 命令

本机已装 `git-lfs 3.8.1`。启用方式：

```powershell
git lfs install

# 只跟踪大二进制，不跟踪 Markdown / JSON
git lfs track "*.exe"
git lfs track "deliverables/*.docx"
git lfs track "deliverables/*.pdf"
git lfs track "attachments/**/*.png"

# 会把跟踪规则写进 .gitattributes，必须一起提交
git add .gitattributes
git commit -m "chore: 启用 Git LFS 跟踪 exe / docx / pdf / png"
```

对应的 `.gitattributes` 内容形如：

```gitattributes
*.exe               filter=lfs diff=lfs merge=lfs -text
deliverables/*.docx filter=lfs diff=lfs merge=lfs -text
deliverables/*.pdf  filter=lfs diff=lfs merge=lfs -text
attachments/**/*.png filter=lfs diff=lfs merge=lfs -text
```

> 注意：LFS 一旦对某类文件生效，**已有的历史提交不会被自动迁移**。要么从启用点开始，要么用 `git lfs migrate import --include="*.exe"` 重写历史（会改写所有 commit hash，必须提前通知协作者）。

### 4.4 更推荐的做法：Release 附件

exe 与 PDF 这类「每次发布都要换一份」的产物，比 LFS 更合适的归宿是 **GitHub Release**：

- 仓库里只保留**当前版本**一份（便于 clone 后直接用）；
- 历史版本全部作为 Release 资产挂在 tag 上，不占仓库体积；
- 评审只需下载 Release，不用装 Git LFS。

`release.yml`（见第五节）已经实现了「打 tag 即自动上传 exe 与两份 PDF」。

---

## 五、GitHub Actions

两个工作流都放在 `.github/workflows/`，已随仓库提供：

| 文件 | 触发 | 做什么 |
| --- | --- | --- |
| `qa.yml` | push 到任意分支、所有 PR、手动 | Ubuntu + Python 3.12，装依赖，跑 `tools/qa_check.py`；有 error 就红叉 |
| `release.yml` | 推送 `v*` tag、手动 | 打包 exe，跑 QA，创建 Release 并上传 exe 与两份 PDF |

### 5.1 qa.yml 的关键设计

`qa.yml` 的骨架（与仓库里的文件一致，为节省篇幅省略了注释）：

```yaml
name: QA

on:
  push:
    branches: ["**"]
  pull_request:
  workflow_dispatch:

concurrency:
  group: qa-${{ github.ref }}
  cancel-in-progress: true

permissions:
  contents: read

jobs:
  qa:
    name: 文本质量校验
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: 检出代码
        uses: actions/checkout@v4
      - name: 安装 Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: 安装依赖
        run: |
          python -m pip install --upgrade pip
          pip install ezdxf matplotlib python-docx pymupdf
      - name: 依赖可导入
        run: python -c "import ezdxf, matplotlib, docx, pymupdf; print('deps ok')"
      - name: 脚本语法检查
        run: python -m compileall -q tools apps
      - name: 文本质量校验
        run: python tools/qa_check.py
      - name: 上传校验报告
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: qa-report
          path: qa/qa_report.json
          if-no-files-found: warn
      - name: 校验摘要
        if: always()
        run: |
          python - <<'PY'
          ...（读 qa_report.json 打印逐章问题，见仓库文件）
          PY
```

要点说明：

- `qa_check.py` 只用标准库，**不需要装任何依赖就能跑**；装 `ezdxf`/`matplotlib` 是为了让下一步 `compileall` 之后能真正 import 一遍绘图脚本，提前暴露依赖层面的问题。
- `python -m compileall -q tools apps` 是廉价的第一道闸：语法错误在 2 秒内暴露，不用等 QA 跑完。
- `tools/qa_check.py` 退出码即结论：`PASS` 返回 0，有 error 返回 1。所以不需要额外写判断逻辑，CI 自然红/绿。
- `if: always()` 保证即使校验失败也能拿到 `qa_report.json` 定位问题；`校验摘要` 步骤把逐章问题直接打进日志，省得下载 artifact。
- `concurrency` 让同一分支连续推送时取消上一次运行，避免旧提交的红色状态盖住新结果。

### 5.2 release.yml 的关键设计

`release.yml` 的骨架（与仓库里的文件一致，省略了注释）：

```yaml
name: Release

on:
  push:
    tags: ["v*"]
  workflow_dispatch:
    inputs:
      tag:
        description: "已存在的 tag（如 v1.0.1）；留空则使用当前 ref"
        required: false
        default: ""

permissions:
  contents: write

jobs:
  build:
    name: 打包并发布
    runs-on: windows-latest
    timeout-minutes: 30
    steps:
      - name: 检出代码
        uses: actions/checkout@v4
      - name: 安装 Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: 安装打包依赖
        run: |
          python -m pip install --upgrade pip
          pip install pyinstaller
      - name: 发布前质量校验
        env:
          PYTHONIOENCODING: utf-8
          PYTHONUTF8: "1"
        run: python tools/qa_check.py
      - name: 打包单文件 exe
        env:
          PYTHONIOENCODING: utf-8
        run: python apps/harness/backend/build_exe.py
      - name: 校验产物存在
        shell: pwsh
        run: |
          if (-not (Test-Path dist/ConstructionHarness.exe)) { exit 1 }
      - name: 计算 SHA256
        shell: pwsh
        run: |
          $h = (Get-FileHash dist/ConstructionHarness.exe -Algorithm SHA256).Hash
          $h | Out-File -Encoding ascii dist/ConstructionHarness.exe.sha256
      - name: 准备发布资产（中文名转 ASCII）
        shell: pwsh
        run: |
          $map = @{
            'deliverables/施工组织设计.pdf'        = 'dist/Construction-Organization-Design.pdf'
            'deliverables/Agent工作流使用报告.pdf' = 'dist/Agent-Workflow-Report.pdf'
          }
          foreach ($k in $map.Keys) {
            if (-not (Test-Path $k)) { Write-Error "缺少交付物: $k"; exit 1 }
            Copy-Item $k $map[$k] -Force
          }
      - name: 创建 Release 并上传资产
        uses: softprops/action-gh-release@v2
        with:
          tag_name: ${{ inputs.tag || github.ref_name }}
          files: |
            dist/ConstructionHarness.exe
            dist/ConstructionHarness.exe.sha256
            dist/Construction-Organization-Design.pdf
            dist/Agent-Workflow-Report.pdf
          generate_release_notes: true
          fail_on_unmatched_files: false
```

要点说明：

- 用 `windows-latest` 而不是 `ubuntu-latest`：`build_exe.py` 用 PyInstaller 打的是 **Windows** 可执行文件，Linux 上打不出来；而且脚本里处理了 Windows 特有的「Low 完整性标签」问题（见 `build_exe.py` 的 `stage_and_install()` 注释：在带 Low 标签的目录里生成的 exe 一启动就以低完整性运行，无权在 `%TEMP%` 建目录，表现为「双击没反应」）。
- **发布前先跑 QA**：`发布前质量校验` 步骤排在打包之前，宁可不出包，也不出带已知错误的包。
- `permissions: contents: write` 是 `softprops/action-gh-release` 创建 Release 的必要条件，缺了会 403。
- `fail_on_unmatched_files: false`：PDF 是本地生成后提交的，若某次提交漏了某份 PDF，不希望整条发布流水线因为「文件不存在」而失败——先出包，再人工补 PDF。
- PDF 不在 CI 里生成——`build_pdf.py` 依赖本机 Microsoft Word 的 COM 接口，GitHub 托管 runner 上没有 Word。所以 PDF 是本地生成后提交进仓库，Release 直接上传现成文件。
- 中文字体：CI 上不跑绘图脚本，就不存在「豆腐块」问题；若将来要在 CI 出图，必须先在 runner 上装 `fonts-wqy-zenhei` 或把 `SimHei` 提交进仓库（见第十节 Q5）。
- `workflow_dispatch` 带 `tag` 输入：tag 推上去之后若发现工作流本身有问题，**不用删 tag**（`git tag -d` 会改写远端历史观感，也容易被误当成篡改），直接在 Actions 页面手动 Run workflow 填已有 tag 即可重跑。

### 5.3 两次真实的 CI 失败（都已修复，留作教训）

**第一次：`v1.0.0` → 第 5 步「发布前质量校验」failure，后续步骤全 skipped。**

报错在 GitHub 侧看不到（job logs API 对无 token 的匿名请求返回 403），只能本地复现：

```powershell
$env:PYTHONIOENCODING = 'cp1252'   # windows-latest 的 Python stdout 默认编码
python tools\qa_check.py
# UnicodeEncodeError: 'charmap' codec can't encode characters in position 0-1:
# character maps to <undefined>
```

原因：`qa_check.py` 的摘要行是中文（`print('章节 %d/%d  汉字 %d …')`），Windows runner 的控制台代码页不是 UTF-8，`print` 直接抛异常，脚本以非 0 退出——**不是 QA 不通过，是打印不出来**。

修法（两层保险）：

1. 17 个脚本统一在 `import sys` 之后加：

   ```python
   try:
       sys.stdout.reconfigure(encoding="utf-8", errors="replace")
       sys.stderr.reconfigure(encoding="utf-8", errors="replace")
   except Exception:
       pass
   ```

2. 工作流里再显式设 `PYTHONIOENCODING: utf-8`、`PYTHONUTF8: "1"`。

**判断准则**：脚本要跨平台跑，就不要指望「终端是 UTF-8」。凡是 `print` 中文的脚本，第一件事是 reconfigure。

**第二次：`v1.0.1` 打包成功、Release 也建出来了，但资产名变成 `default.pdf` / `Agent.pdf`。**

原因：`softprops/action-gh-release` 的 `files` 是**按 glob 展开**的，中文文件名在展开/上传环节被截断成默认名。修法是先复制成 ASCII 别名再上传（见 5.2 的 `准备发布资产` 步骤）。

**判断准则**：凡是跨工具链传递的文件名（Release 资产、artifact 名、Docker tag），一律用 ASCII。中文留给正文与提交信息。

### 5.4 本地模拟 CI

推之前先自己跑一遍，比等 Actions 快得多：

```powershell
python tools\qa_check.py
if ($LASTEXITCODE -ne 0) { Write-Error 'QA 未通过，不要推送' }
```

---

## 六、Releases 与版本号

### 6.1 语义化版本

`vMAJOR.MINOR.PATCH`：

| 位 | 什么时候加 | 本仓库的例子 |
| --- | --- | --- |
| MAJOR | 交付形态不兼容（目录结构大改、脚本参数不兼容） | 暂未发生 |
| MINOR | 新增章节、新增附件、新增工作台视图 | `v1.1.0`：新增附件5 平面布置图 |
| PATCH | 修错、改口径、重出图、重新打包 | `v1.0.1`：修正基坑深度笔误 |

### 6.2 一个 Release 应包含的资产

Release 里的**资产名必须是 ASCII**：`action-gh-release` 内部按 glob 展开 `files`，中文名会被截断（`施工组织设计.pdf` 变成 `default.pdf`、`Agent工作流使用报告.pdf` 变成 `Agent.pdf`，v1.0.1 就是这样）。所以工作流里先把两份 PDF 复制成 ASCII 别名再上传：

| 资产（Release 上的名字） | 来源 | 说明 |
| --- | --- | --- |
| `ConstructionHarness.exe` | `dist/` | 单文件工作台，含 PyMuPDF（本地打包 42,578,253 B，见下） |
| `ConstructionHarness.exe.sha256` | 打包后计算 | 校验值，防止下载损坏或被篡改 |
| `Construction-Organization-Design.pdf` | `deliverables/施工组织设计.pdf` | 125 页，2,604,100 B |
| `Agent-Workflow-Report.pdf` | `deliverables/Agent工作流使用报告.pdf` | 18 页，568,133 B |
| 源码 zip / tar.gz | GitHub 自动 | 点 tag 即可下载 |

> **为什么 CI 的 exe 比本地小 242 KB？** 本地打包用的是本机 Python 3.12.14（带全套已装依赖），CI 是干净的 3.12 + 仅 `pyinstaller`，被 PyInstaller 判定为「需要」的模块集合略有差异。两者功能一致——已实测 CI 产物：`/api/meta` 返回 `chapters=12 words=76770 facts=32 conflicts=9 standards=40 errors=0 warnings=0 attachments=24`，`/api/chapters` 12 章 issue 合计 0。**分发用哪个都行**；要逐字节一致就固定用 Release 里的那个（带 `.sha256` 可校验）。

### 6.3 打 tag 与生成校验值

```powershell
# 1) 确认工作区干净、QA 通过
git status --short          # 应为空
python tools\qa_check.py  # 应为 PASS

# 2) 打附注 tag（附注 tag 会记录打 tag 的人与时间，比轻量 tag 更适合发布）
git tag -a v1.0.0 -m "v1.0.0 首次提交：8 章正文 + 5 附件 + 12 张图 + 工作台"

# 3) 推送 tag（注意是 push tag，不是 push 分支）
git push origin v1.0.0

# 4) 生成 exe 的 SHA256
$h = (Get-FileHash dist\ConstructionHarness.exe -Algorithm SHA256).Hash
Write-Output $h
# 同时写进文件，便于随 Release 一起上传
$h | Out-File -Encoding ascii dist\ConstructionHarness.exe.sha256
```

### 6.4 把校验值写进 Release notes

在 GitHub 的 Release 编辑页，正文末尾加：

````markdown
## 校验值

```text
ConstructionHarness.exe
SHA256: <粘贴上一步输出的 64 位十六进制>
```
````

验证方法（下载后本地执行）：

```powershell
Get-FileHash .\ConstructionHarness.exe -Algorithm SHA256 | Format-List
# 与 Release notes 里的值逐字符比对
```

```bash
# bash / macOS
shasum -a 256 ConstructionHarness.exe
```

---

## 七、Issues 与 Projects

### 7.1 标签体系

按「类型 / 领域 / 优先级」三个维度打标签，一个 Issue 至少带一个类型 + 一个领域：

| 维度 | 标签 | 用途 |
| --- | --- | --- |
| 类型 | `type/feat` | 新增章节、附件、视图 |
| 类型 | `type/fix` | 数字错、口径冲突、渲染错 |
| 类型 | `type/docs` | 只改说明文档 |
| 类型 | `type/chore` | 依赖、打包、CI |
| 领域 | `area/chapter` | `chapters/` 正文 |
| 领域 | `area/drawing` | `attachments/` 与 `tools/figs/` |
| 领域 | `area/harness` | `apps/harness/` 工作台 |
| 领域 | `area/qa` | `tools/qa_check.py` 与 `qa/` |
| 优先级 | `priority/P0` | 阻塞交作业，当天修 |
| 优先级 | `priority/P1` | 本周内修 |
| 优先级 | `priority/P2` | 有空再修 |

批量创建标签（需 `gh`，本机未装，可在网页 Settings → Labels 手工建）：

```bash
gh label create "type/feat"      --color 1f77b4 --description "新增内容或功能"
gh label create "type/fix"       --color d62728 --description "修复错误"
gh label create "area/chapter"   --color 2ca02c --description "章节正文"
gh label create "area/drawing"   --color ff7f0e --description "图件与绘图脚本"
gh label create "area/harness"   --color 9467bd --description "本地工作台"
gh label create "priority/P0"    --color b60205 --description "阻塞交付"
```

### 7.2 里程碑

| 里程碑 | 日期 | 应完成 |
| --- | --- | --- |
| M4 中期答辩 | 12.18 | 第 1~5 章定稿、附件 4 出图、工作台可运行 |
| M7 结题答辩 | 12.29 | 全部 8 章 + 5 附件定稿、docx/pdf 成品、报告定稿、Release v1.0.0 |

### 7.3 四人分工与 CODEOWNERS

| 角色 | 负责范围 | 目录 |
| --- | --- | --- |
| 组长（周宇瀚） | 事实基线、冲突裁定、最终定稿、发布 | `docs/`、`README.md`、`.github/` |
| 章节负责人 | 第 1~5 章、第 8 章 | `chapters/ch01~ch05.md`、`chapters/ch08.md` |
| 施工技术负责人 | 第 6 章四节、附件 1~3 | `chapters/ch06_*.md`、`attachments/annex1~3/` |
| 进度与平面负责人 | 第 4、7 章、附件 4~5、工作台 | `chapters/ch07.md`、`attachments/annex4~5/`、`apps/` |

`.github/CODEOWNERS` 建议内容（按最后匹配生效，所以具体路径写在后面）：

```text
# 默认：组长兜底
*                       @chouyuhan

# 正文
/chapters/              @chouyuhan
/docs/                  @chouyuhan

# 图件与工作台
/attachments/           @chouyuhan
/tools/figs/            @chouyuhan
/apps/harness/          @chouyuhan
```

> 单人仓库里 CODEOWNERS 的实际作用是「改这些目录会自动请求你 review」，起提醒作用。多人协作时把对应人的 GitHub 用户名换进去即可。

---

## 八、Pages 与文档发布

三种方案，按成本从低到高：

| 方案 | 成本 | 适合 |
| --- | --- | --- |
| **A. PDF 放 Release** | 零配置 | 本仓库当前采用；评审下载即看，格式 100% 保真 |
| B. docs/ 发布到 Pages | 一个 workflow | 想让 `docs/*.md` 有可点击的网页版 |
| C. 工作台静态化后上 Pages | 需改造 | 不推荐：工作台依赖本地 HTTP 服务读 JSON，纯静态化要重写数据加载 |

### 8.1 方案 A（已采用）

无需任何配置。`release.yml` 已把两份 PDF 挂到 Release 资产上。

### 8.2 方案 B：把 docs/ 发到 Pages

新建 `.github/workflows/pages.yml`：

```yaml
name: Pages

on:
  push:
    branches: [main]
    paths: ["docs/**"]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
    steps:
      - uses: actions/checkout@v4
      - uses: actions/configure-pages@v5
      - name: Markdown 转静态页
        run: |
          pip install mkdocs-material
          mkdocs build --site-dir _site
      - uses: actions/upload-pages-artifact@v3
        with:
          path: _site
      - uses: actions/deploy-pages@v4
```

还需要在仓库根加一个最小 `mkdocs.yml`：

```yaml
site_name: 施工组织设计 · 文档
docs_dir: docs
nav:
  - 写作规范与事实基线: 写作规范与事实基线.md
  - 章节大纲: 章节大纲.md
  - 模板支架计算书: 模板支架计算书.md
  - 环境与依赖: 环境与依赖.md
  - GitHub 使用说明: GitHub使用说明.md
theme:
  name: material
  language: zh
```

然后在 Settings → Pages → Source 选 **GitHub Actions**。

> 注意：中文文件名在 mkdocs 里能正常工作，但生成的 URL 会被百分号编码（`%E5%86%99%E4%BD%9C...`）。想避免就在 `mkdocs.yml` 里用 `nav` 显式指定英文别名，或给每个 md 加 front-matter 的 `title`。

---

## 九、安全与合规

### 9.1 绝对不能提交的东西

| 类别 | 例子 | 已在 .gitignore |
| --- | --- | --- |
| API Key / Token | `sk-...`、GitHub PAT、DeepSeek API Key | 部分（`.env`、`*.key`、`*.pem`、`secrets.json`） |
| 凭据文件 | `~/.git-credentials` | 否——它本来就不在仓库里，别复制进来 |
| 个人隐私 | 学号+姓名的完整组合、身份证、手机号 | 否，靠自觉 |
| 大体积二进制 | `tools/bin/`、`_tmp/` | 是 |
| 中间产物 | `__pycache__/`、`*.spec`、`apps/harness/build/` | 是 |

提交前自检（建议加进习惯动作）：

```powershell
# 扫一遍即将提交的内容里有没有密钥样式字符串
git diff --cached | Select-String -Pattern 'sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|password\s*='
```

### 9.2 建议开启的仓库设置

Settings → Code security：

- **Secret scanning**：开启。GitHub 会自动扫描已推送内容里的已知 Token 格式，命中会告警；
- **Push protection**：开启。在 `git push` 阶段就拦截含密钥的提交，比事后删除干净得多；
- **Dependabot alerts**：本仓库无运行时依赖（`server.py` 纯标准库），可不开；
- **Private vulnerability reporting**：课程作业无需开启。

### 9.3 万一密钥已经推上去了

顺序不能错：

1. **先吊销密钥**（GitHub / 云厂商控制台），再处理仓库——历史里的密钥即使删掉提交也仍在 reflog 与 fork 里；
2. 用 `git filter-repo` 或 BFG 清理历史；
3. 强推：`git push --force-with-lease`；
4. 通知所有协作者重新 clone（旧的本地副本仍带着密钥）。

### 9.4 合规边界

本仓库是课程作业。`chapters/` 里引用的规范条文属于各标准发布机构，引用时注明标准号与条文号属于合理使用；**不得**把标准全文复制进仓库。工程图纸来自课程提供，不得对外分发原图。

---

## 十、常见问题排查

### Q1 push 被拒：non-fast-forward

```text
! [rejected]        main -> main (non-fast-forward)
```

原因：远端有你本地没有的提交。**不要**直接 `--force`。

```powershell
git fetch origin
git log --oneline HEAD..origin/main    # 看远端多了什么
git rebase origin/main                 # 把你的提交挪到远端之后
# 若 rebase 有冲突：解决后 git add <文件> && git rebase --continue
git push
```

只有确认远端那些提交应当被丢弃时，才用 `git push --force-with-lease`（比 `--force` 安全，会先检查远端是否被人改过）。

### Q2 凭据失效（反复弹窗 / 403）

```powershell
# 清掉旧凭据
cmdkey /list | Select-String -Pattern 'git:https://github.com'
cmdkey /delete:git:https://github.com

# 清掉 git 自己缓存的
git config --global --unset credential.helper
git config --global credential.helper manager

# 再 push 一次，会重新弹窗
git push
```

若提示 `Support for password authentication was removed`：GitHub 早已禁用密码认证，必须用 Personal Access Token（见 2.2）。

### Q3 大文件超 100 MB 被拒

```text
remote: error: File xxx is 118.00 MB; this exceeds GitHub's file size limit of 100.00 MB
```

处理：

```powershell
# 1) 从索引里移除（保留本地文件）
git rm --cached "路径\大文件.exe"

# 2) 加进 .gitignore
Add-Content .gitignore "`n# 大文件`n路径/大文件.exe"

# 3) 如果它已在历史提交里，需要改写历史
pip install git-filter-repo
git filter-repo --path "路径\大文件.exe" --invert-paths
```

`git filter-repo` 会改写全部 commit hash，之后必须 `git push --force-with-lease` 并让所有人重新 clone。

### Q4 中文文件名在 Windows 下乱码

现象：`git status` 显示 `\346\210\207\346\241\210` 之类的转义串。

```powershell
git config core.quotepath false
```

若终端本身乱码（`chcp` 不是 65001）：

```powershell
chcp 65001
# 或临时设置 Python 输出编码
$env:PYTHONIOENCODING = 'utf-8'
```

另外本仓库所有文本文件都是 **UTF-8 无 BOM**。用 PowerShell 5 的 `Out-File` 写文件默认是 UTF-16LE，会破坏 Markdown；改文件请用 `Set-Content -Encoding utf8`，或直接用编辑器。

### Q5 Actions 里中文字体缺失导致图件豆腐块

现象：CI 里跑 `tools/figs/fig_*.py`，图上的中文全变成方框。

原因：`ubuntu-latest` 没有 `SimHei`，matplotlib 找不到字体就退化成无中文字形的默认字体。

修法一（推荐，装开源中文字体）：

```yaml
      - name: 安装中文字体
        run: |
          sudo apt-get update
          sudo apt-get install -y fonts-wqy-zenhei
          fc-cache -fv
```

同时让脚本回退到可用字体（在 `plt.rcParams['font.sans-serif']` 里加备选）：

```python
plt.rcParams['font.sans-serif'] = ['SimHei', 'WenQuanYi Zen Hei', 'Noto Sans CJK SC', 'DejaVu Sans']
```

修法二（保真，把字体提交进仓库）：把 `simhei.ttf` 放到 `assets/fonts/`，脚本里用 `matplotlib.font_manager.fontManager.addfont()` 注册。注意 SimHei 是商业字体，**公开仓库不要提交**，仅限本地或私有仓库使用。

本仓库的 CI **不跑绘图脚本**，所以当前没有这个问题；一旦要在 CI 出图，按上面处理。

### Q6 Actions 报 `Permission denied` 创建 Release

检查 `release.yml` 里是否有：

```yaml
permissions:
  contents: write
```

以及在 Settings → Actions → General → Workflow permissions 里是否允许 read and write。

### Q7 推送后 GitHub 上图片不显示

章节里的图片路径是相对路径 `../attachments/annex1/fig6-1.png`。GitHub 的 Markdown 渲染器**支持**这种相对路径，前提是：

1. 图片文件确实已提交（`git ls-files attachments | Measure-Object` 应有 25 个左右的文件）；
2. 大小写完全一致（Windows 不区分大小写，GitHub 区分）；
3. 路径里没有空格未编码（本仓库路径无空格）。

```powershell
git ls-files attachments | Measure-Object -Line
# 期望 27 行：12 png + 12 svg + 2 dxf + 1 csv
```

### Q8 clone 下来 exe 被杀软删掉

PyInstaller 单文件 exe 常被误判。把 `dist/` 加白名单，或从 Release 下载并用 SHA256 校验完整性（见 6.4）。

---

## 十一、从零复现

完整命令清单，从 clone 到出 exe。依赖细节见 [`环境与依赖.md`](环境与依赖.md)。

### 11.1 环境准备（一次性）

```powershell
# 1) 克隆
git clone https://github.com/chouyuhan/Construction-Organization-Design.git
cd Construction-Organization-Design

# 2) 建虚拟环境（可选但推荐）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3) 装依赖
pip install numpy matplotlib python-docx openpyxl pypdf pymupdf ezdxf pillow pyinstaller pywin32

# 4) 验证字体（缺字体会出豆腐块）
Get-ChildItem C:\Windows\Fonts\simhei.ttf, C:\Windows\Fonts\simsun.ttc
```

bash 版本：

```bash
git clone https://github.com/chouyuhan/Construction-Organization-Design.git
cd Construction-Organization-Design
python3 -m venv .venv && source .venv/bin/activate
pip install numpy matplotlib python-docx openpyxl pypdf pymupdf ezdxf pillow pyinstaller pywin32
```

### 11.2 生成数据与图件

```powershell
python tools\build_data.py          # data/ 下三个 JSON
python tools\figs\fig_flow.py       # 图 3-1~3-3
python tools\figs\fig_scaffold.py   # 图 6-5、6-6
python tools\figs\fig_schedule.py   # 图 4-1、4-2
python tools\figs\fig_site.py       # 图 7-1
python tools\figs\draw_annex1.py    # 附件1 的 DXF + PNG
python tools\figs\fig_civil.py      # 图 6-1~6-4（必须最后跑，覆盖 draw_annex1 出的 PNG）
```

### 11.3 校验与组稿

```powershell
python tools\qa_check.py              # 必须 PASS（退出码 0）
python tools\build_docx.py            # deliverables\施工组织设计.docx
python tools\build_docx.py --report   # deliverables\Agent工作流使用报告.docx
python tools\build_pdf.py             # 两份 PDF（需要本机 Microsoft Word）
```

### 11.4 打包工作台

```powershell
python apps\harness\backend\build_exe.py
# 产物：dist\ConstructionHarness.exe

# 实测
.\dist\ConstructionHarness.exe --no-browser
curl.exe -s http://127.0.0.1:8765/api/meta
```

### 11.5 发布

```powershell
git add -A
git commit -m "chore(release): v1.0.0"
git tag -a v1.0.0 -m "v1.0.0"
git push origin main --tags
```

推送 tag 后 `release.yml` 自动开始打包并创建 Release。到 Actions 页面看进度，绿勾即发布完成。

---

## 十二、仓库优化清单（照着点一遍）

代码推上去只是「有仓库」，下面这些是把仓库从「能看」变成「好用」的动作。全部在网页上点，**一次性做完约 15 分钟**。

### 12.1 About 面板：description 与 topics

位置：仓库首页右上角 **⚙️ About**。

**Description**（一句话，会出现在搜索结果与社交预览里，上限 350 字符）——直接粘：

```text
用 Agent 工作流（DeepSeek Harness · Agent Teams）生成《施工组织设计》：8 章正文 + 5 个附件 + 12 张工程图 + 本地工作台单文件 exe。GB/T 50502-2009。
```

**Topics**（小写、连字符，最多 20 个，决定别人能不能搜到你）——逐个粘：

```text
construction-organization-design
agent-workflow
multi-agent
deepseek-harness
gb-t-50502
construction-management
civil-engineering
python
pyinstaller
markdown
docx
matplotlib
ezdxf
chinese
course-project
offline-first
single-file-exe
quality-assurance
reproducible-build
documentation
```

**Website**：留空，或填 `https://github.com/chouyuhan/Construction-Organization-Design/releases/latest`（让人直接落到 Release）。

> topics 的作用不是好看：GitHub 的搜索会按 topic 归类，`construction-organization-design` 与 `agent-workflow` 这两个词是本仓库唯二有区分度的入口。

### 12.2 社交预览图

位置：**Settings → General → Social preview**。默认是 GitHub 自动生成的灰底文字卡，分享到微信/群里很难看。

仓库里已经备好一张 1280×640 的成品：[`docs/assets/social-preview.png`](assets/social-preview.png)，由 [`tools/figs/make_social_preview.py`](../tools/figs/make_social_preview.py) 生成（改了数字要重出就重跑它）。上传即可。

### 12.3 Features 开关

位置：**Settings → General → Features**。

| 开关 | 建议 | 理由 |
| --- | --- | --- |
| Issues | **开** | 章节评审、口径纠错都靠它，`.github/ISSUE_TEMPLATE/` 三个模板已就位 |
| Projects | 按需 | 想用看板管「8 章 × 4 人」就开，单人可关 |
| Discussions | **关** | 课程作业没有社区讨论需求，开了只会分散入口 |
| Wiki | **关** | 文档已经全在 `docs/`，Wiki 会变成第二份真相 |
| Sponsorships | 关 | — |
| Preserve this repository | 关 | 那是给北极代码库用的 |

### 12.4 合并策略

位置：**Settings → General → Pull Requests**。

| 项 | 建议 | 理由 |
| --- | --- | --- |
| Allow merge commits | 关 | 历史里全是「Merge pull request #3」，`git log --oneline` 就没法看了 |
| Allow squash merging | **开**（设默认） | 一个 PR 压成一个提交，正文与图件改动的边界清楚 |
| Allow rebase merging | 开 | 单文件小改动用它更干净 |
| Automatically delete head branches | **开** | 免得攒一堆 `fix-xxx` 分支 |

### 12.5 分支保护（Rulesets）

位置：**Settings → Rules → Rulesets → New branch ruleset**。

单人仓库不必强求 PR 流程，但**必须挡住「QA 没过还推 main」**：

| 设置 | 值 |
| --- | --- |
| Target branches | `main`（Add target → Include default branch） |
| Enforcement status | Active |
| Require a pull request before merging | **不开**（单人会很烦）；四人协作时再开，Required approvals = 1 |
| Require status checks to pass | **开**，勾 `qa`（就是 `.github/workflows/qa.yml` 的 job 名） |
| Block force pushes | **开** |

> 注意：`qa` 这个 check 只有在**至少跑过一次**之后才会出现在候选列表里。所以顺序是「先推一次 → 等 Actions 绿 → 再回来勾」。

### 12.6 安全开关

位置：**Settings → Code security**。详细说明见 9.2，这里只列结论：**Secret scanning 开、Push protection 开**，其余按需。

### 12.7 做完之后怎么确认

四条都能在 30 秒内自查：

| 检查项 | 期望结果 |
| --- | --- |
| 仓库首页顶部 | 出现 description、topics 小标签、社交预览图（把链接粘到微信里看缩略图最直观） |
| Actions 页 | `QA` 与 `Release` 两个 workflow 都在，最近一次是绿勾 |
| Releases 页 | `v1.0.2` 有 4 个资产：2 份 PDF + exe + `.sha256` |
| 克隆体积 | 工作树 **20.67 MiB / 95 个文件**（实测：`git ls-tree` 全部 blob 字节数求和 21,678,075 B）；其中 `dist/` 11.1 MiB、`deliverables/` 5.3 MiB、`attachments/` 3.4 MiB |

```powershell
# 核对远端工作树体积（不需要先 clone）
$h = @{ 'User-Agent' = 'ps' }
$t = Invoke-RestMethod "https://api.github.com/repos/chouyuhan/Construction-Organization-Design/git/trees/main?recursive=1" -Headers $h
$b = $t.tree | Where-Object { $_.type -eq 'blob' }
'blobs={0}  bytes={1:N0}  ({2:N2} MiB)' -f $b.Count, ($b | Measure-Object size -Sum).Sum, (($b | Measure-Object size -Sum).Sum/1MB)
```

> 二进制占了 96% 的体积（exe 11.1 MiB + 4 份 docx/pdf 5.3 MiB + 27 个图件 3.4 MiB），Markdown 与脚本合计不到 1 MiB。这也是不需要 Git LFS 的原因：单文件最大 11.1 MiB，远低于 GitHub 的 100 MiB 硬限制，`git clone` 一次 20 MiB 在现代网络下几秒即可。
---

## 附录：常用命令速查

| 目的 | 命令 |
| --- | --- |
| 看当前状态 | `git status --short` |
| 看将提交的差异 | `git diff --cached` |
| 撤销暂存（保留改动） | `git restore --staged <文件>` |
| 丢弃某文件改动 | `git restore <文件>` |
| 看某文件的提交历史 | `git log --oneline -- chapters/ch06_1_基坑支护.md` |
| 看某行是谁改的 | `git blame -L 60,80 chapters/ch06_1_基坑支护.md` |
| 临时存一下手头的改动 | `git stash push -m "改到一半"` / `git stash pop` |
| 同步主干 | `git switch main; git pull --ff-only` |
| 清理已合并分支 | `git branch --merged main` 然后 `git branch -d <分支>` |
| 看仓库体积 | `git count-objects -vH` |
| 找大文件 | `git ls-files | ForEach-Object { [PSCustomObject]@{F=$_;B=(Get-Item $_).Length} } | Sort-Object B -Descending | Select-Object -First 10` |
