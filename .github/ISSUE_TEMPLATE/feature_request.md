---
name: 功能 / 内容新增
about: 新增章节、附件、图件、工作台视图或脚本能力
title: "[Feat] "
labels: ["type/feat"]
assignees: []
---

## 想加什么

<!-- 一句话说清。例如「附件4 增加一张资源需求直方图」 -->

## 为什么需要

<!-- 对应哪条作业要求 / 哪条规范条文 / 哪个评审意见。没有依据的新增不要提 -->

- 依据：
- 对应章节或附件：

## 落点

| 类型 | 计划改哪里 |
| --- | --- |
| 正文 | `chapters/ch0X.md` |
| 图件 | `tools/figs/fig_*.py` → `attachments/annexN/` |
| 数据 | `docs/写作规范与事实基线.md` → `tools/build_data.py` |
| 工作台 | `apps/harness/web/index.html` / `backend/server.py` |
| 文档 | `README.md` / `docs/` |

## 验收标准

- [ ] `python tools\qa_check.py` 通过（0 错误 0 警告）
- [ ] 若新增事实，已写进基线并重跑 `build_data.py`
- [ ] 若新增图件，PNG 与 SVG 都由脚本生成，无手改
- [ ] 若影响成品，已重出 docx / pdf
- [ ] 已在 `README.md` 的交付物清单里补一行

## 规模预估

<!-- 大致字数、图件数量、预计耗时。用来判断是否拆成多个 Issue -->
