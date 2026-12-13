## 这个 PR 做了什么

<!-- 一句话说清。关联的 Issue 用 Refs #12 写在下面 -->

Refs #

## 改动类型

- [ ] `fix` 修错（数字、口径、渲染）
- [ ] `feat` 新增内容（章节、附件、图件、视图）
- [ ] `docs` 只改说明文档
- [ ] `chore` 构建、依赖、打包、CI
- [ ] `fig` 只改图件脚本
- [ ] `qa` 只改校验规则

## 改动的文件

<!-- 列出主要文件。派生物请注明「由脚本重出」 -->

| 文件 | 改动 |
| --- | --- |
| | |

## 检查清单

### 必须

- [ ] `python tools\qa_check.py` 通过（0 错误 0 警告，退出码 0）
- [ ] 提交信息符合 Conventional Commits（`type(scope): 中文简述`）
- [ ] 没有直接改 `main`，本分支从最新 `main` 切出
- [ ] 暂存区里没有 `tools/bin/`、`_tmp/`、`.env`、密钥、商业字体文件

### 改了数字时

- [ ] 已同步 `docs/写作规范与事实基线.md` 里对应的事实 / 冲突 / 规范条目
- [ ] 已重跑 `python tools\build_data.py`，`data/` 下 JSON 由脚本生成而非手改
- [ ] 已检查该数字是否扩散到其它章节、图件、docx、pdf、exe

### 改了图件时

- [ ] 图由 `tools/figs/*.py` 重出，PNG/SVG/DXF 都不是手工编辑的
- [ ] 图内中文正常（无豆腐块），负号正常（无方框）
- [ ] 图号、图注、正文引用三处一致

### 改了成品时

- [ ] 已重跑 `python tools\build_docx.py`（正文）与 `--report`（报告）
- [ ] 已重跑 `python tools\build_pdf.py`，PDF 页数仍为 125 页 / 18 页
- [ ] 已抽页目视校核（`tools\verify\render_pdf.py` + `contact_sheet.py`）

### 改了工作台或脚本时

- [ ] 源码能跑：`python apps\harness\backend\server.py --no-browser --port 8799`
- [ ] 接口未破坏：`/api/meta`、`/api/chapters`、`/api/qa` 仍返回正常 JSON
- [ ] 若影响打包，已重跑 `python apps\harness\backend\build_exe.py` 并试运行 exe

## 验收证据

<!-- 贴关键输出，例如 QA 末行、PDF 页数、exe 体积与 SHA256 -->

```text
（粘贴 python tools\qa_check.py 的末几行）
```

## 备注

<!-- 已知遗留问题、需要 reviewer 特别看的地方 -->
