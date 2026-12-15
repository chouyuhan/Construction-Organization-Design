# ConstructionHarness · 施工组织设计文本生成 DSHA（model+harness 工作台）

> 同济大学新建综合楼区工程《施工组织设计》的 **model + harness** 工作台。
> 双击一个 exe → 自动起本地服务 → 自动打开默认浏览器 → 在网页里用模型生成施工组织设计文本，并实时看到思考链、步骤与工具调用。

- 本地单用户：只监听 `127.0.0.1`，仓库数据只读
- 零第三方依赖（PDF 解析用可选的 PyMuPDF，缺失时降级为「仅登记不解析」）
- 单文件 exe，约 40.6 MiB，免安装

---

## 一、快速使用

### 1. 双击运行

直接双击 `dist\ConstructionHarness.exe`：

1. 自动在 `127.0.0.1:8765` 起服务（端口被占用则顺延 8766、8767 …，最多试 20 个）
2. 自动用默认浏览器打开页面
3. 关闭方式：任务管理器结束 `ConstructionHarness.exe`，或命令行 `taskkill /IM ConstructionHarness.exe /F`

> 重复双击不会开第二个服务：程序检测到已有实例，会直接把浏览器指过去然后自己退出。

### 2. 命令行参数

| 参数 | 说明 |
| --- | --- |
| `--port 8765` | 起始端口，默认 8765；被占用时自动 +1 顺延 |
| `--no-browser` | 不自动打开浏览器（服务器/脚本里用） |
| `--data-dir PATH` | 指定项目数据目录（含 `data/ chapters/ qa/`） |
| `--host 127.0.0.1` | 监听地址，默认仅本机可访问 |
| `--new-instance` | 忽略已运行实例，强制再开一个（一般不需要） |

示例：

```bat
ConstructionHarness.exe --no-browser --port 8801
ConstructionHarness.exe --data-dir "D:\备份\Construction-Organization-Design"
```

### 3. 源码方式运行（不打包）

```bat
python apps\harness\backend\server.py --no-browser --port 8799
```

---

## 二、页面布局（四区工作台）

```
┌─ 顶栏：标题 + 状态机进度条 + [模型 ⚙] [资料库 📚] [主题 ◐] ──────────┐
├─ 工程数据 ─┬─ 卡片式组合 ────────────────┬─ 施工组织设计文本 ─────────┤
│ 输入工程    │  [工作流 | 思考链] 单选        │  [本次输出|编制依据|      │
│  ☑工程事实  │  当前状态 / 步骤 / 调用工具   │   工程概况|图表用于附录]   │
│  ☑冲突裁定  │  LAYER 1-6 工作流 / 评估观测  │  ────────────────────    │
│  ☑规范清单  │  ────────────────────        │  [导出设计文本][附件1..5] │
│  ☐进度计划  │  对话区（气泡 + 工具 chip）   │  ────────────────────    │
│  ☐章节正文  │                              │  项目概览指标卡           │
│  ☐附件图件  │                              │                          │
│ 文件上传    │  ────────────────────        │                          │
│  pdf/dwg/img│  [输入设计条件…]      [发送]  │                          │
│ 运行留痕    │                              │                          │
└────────────┴──────────────────────────────┴──────────────────────────┘
```

| 区域 | 内容 |
| --- | --- |
| **左栏 · 工程数据** | 勾选要喂给模型的工程数据域；上传 pdf / dwg / png / jpg / txt；查看运行留痕 |
| **中栏 · 卡片式组合** | 「当前状态 / 步骤 / 调用工具 / LAYER 1-6 工作流 / 评估与观测」五张卡随执行实时刷新；单选切换「工作流 / 思考链」；下方是对话区与输入框 |
| **右栏 · 输出** | 「本次输出 / 编制依据 / 工程概况 / 图表用于附录」四个页签；导出设计文本与附件 1~5 的 ZIP |
| **资料库抽屉** | 六个只读视图：工程事实 / 冲突裁定 / 规范清单 / 章节正文 / 质量报告 / 运行留痕 |

**LAYER 1-6 工作流**对应后端的分层实现：

| 层 | 职责 | 落地位置 |
| --- | --- | --- |
| L1 上下文管理 | 按勾选与预算打包工程事实、冲突裁定、规范清单、进度计划、章节与附件 | `agent.py: build_context()` |
| L2 工具系统 | 五个确定性工具：`lookup_fact` / `lookup_standard` / `lookup_conflict` / `read_chapter` / `list_attachments` | `agent.py: TOOLS` / `run_tool()` |
| L3 执行编排 | 模型 → 工具 → 回填 → 再模型，直到产出答案 | `agent.py: agent_loop()` |
| L4 状态与记忆 | 对话历史与 RunRecord 留痕 | `config_store.py: write_run_record()` |
| L5 评估与观测 | Token 用量、轮次与耗时汇总成指标卡 | `agent.py` 回传 `usage` |
| L6 约束与恢复 | 轮次 / 时长 / Token 上限与异常降级 | `agent.py` 的 `MAX_ROUNDS` / `MAX_ELAPSED_MS` |

其他：右上角 `◐ 主题` 按钮在 深色 / 浅色 / 跟随系统 之间切换（记在 localStorage）；Esc 关闭图片灯箱与抽屉。

---

## 三、模型配置

点顶栏 **「⚙ 模型」** 打开配置面板：

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 模型名称 | `DeepSeek-V4.1-Flash` | 上游 `/v1/models` 里可用的模型 ID |
| API Key | 空（首次使用需填） | 保存到 `%APPDATA%\ConstructionHarness\model.json`，**仓库之外，永不入 Git** |
| 接口地址 | `https://agi.tongji.edu.cn/v1` | OpenAI 兼容 base url，后端自动追加 `/chat/completions` |
| 思考模式 | `medium` | 对应上游 `reasoning_effort`：`none`（关闭）/ `low` / `medium` / `high` |
| 上下文长度 | `120000` | 打包进提示词的工程数据字符预算 |
| 输出长度 | `8192` | 对应上游 `max_tokens` |
| 图片识别 / 文字识别 | 均开 | 关掉后不向模型发送图片部件 / 不注册工具 |

另有「测试连接」按钮：保存配置后发一次最小请求，报告是否连通。

**密钥安全**：源码里 `key` 字段恒为空，默认值不含任何密钥；可用环境变量 `DSHA_MODEL_KEY` 覆盖。配置文件路径为 `%APPDATA%\ConstructionHarness\model.json`。

---

## 四、HTTP 接口

| 路由 | 方法 | 说明 |
| --- | --- | --- |
| `GET /` | GET | 单页应用 HTML |
| `GET /api/meta` | GET | `{project, generated_at, python, version, data_dir, data_source, has_data, counts}` |
| `GET /api/facts` | GET | `data/project/project_facts.json` 原文 |
| `GET /api/conflicts` | GET | `data/project/conflicts.json` 原文 |
| `GET /api/standards` | GET | `data/standards/standards.json` 原文 |
| `GET /api/schedule` | GET | `data/project/schedule.json` 原文 |
| `GET /api/chapters` | GET | `{chapters:[{id,title,words,sections,contribution,agents,skills,run_id,issues}]}` |
| `GET /api/chapter/<id>` | GET | 单章 `{markdown, frontmatter, words, agents, skills, run_id}` |
| `GET /api/qa` | GET | `{report, live, stale}`（report=qa_report.json，live=实时统计，stale=报告是否过期） |
| `GET /api/runs` | GET | 运行留痕：仓库 `runs/*.json` + `%APPDATA%\ConstructionHarness\runs\*.json` |
| `GET /api/attachments` | GET | `{attachments:[{name,path,title,group,group_title,size}]}` |
| `GET /api/state` | GET | 状态机当前阶段与各阶段时间（`runs/state.json`，缺失时用内置基线） |
| `GET /api/summary` | GET | 汇总计数 |
| `GET /api/model` | GET | 模型配置（key 打码，含 `has_key` 与 `key_masked`） |
| `POST /api/model` | POST | 保存模型配置到 `%APPDATA%`；空值或打码 key 不覆盖已保存的 key |
| `GET /api/layers` | GET | LAYER 1-6 定义、上下文域清单、工具清单 |
| `POST /api/chat` | POST | **SSE 事件流**：模型 + 工具循环，边跑边回传事件 |
| `POST /api/upload` | POST | 上传文件（base64 JSON）→ 解析 → 返回结构化描述 |
| `GET /api/export/design` | GET | 交付物 ZIP（施工组织设计 docx+pdf、报告 docx+pdf） |
| `GET /api/export/annex/<group>` | GET | 附件 ZIP（annex1..annex5） |
| `GET /files/<相对路径>` | GET | 工作区内的静态文件；`realpath` 校验，越界一律 403 |

### `POST /api/chat` 的请求与事件

请求体：

```json
{"text": "编写第 6.1 节基坑支护施工方案", "history": [], "selection": ["facts","conflicts","standards"], "uploads": []}
```

响应为 `text/event-stream`，每行 `data: {json}`。事件类型：

| 事件 | 字段 | 含义 |
| --- | --- | --- |
| `status` | `stage`（L1..L6）、`message` | 当前阶段与说明，前端据此点亮工作流层 |
| `thinking` | `text` | 模型思考增量（`reasoning_effort` 非 none 时才有） |
| `tool_call` | `name`、`args` | 模型请求调用工具 |
| `tool_result` | `name`、`summary`、`duration_ms` | 工具执行结果 |
| `delta` | `text` | 正文增量 |
| `done` | `run_id`、`usage`、`elapsed_ms`、`rounds`、`steps`、`tools` | 完成，带 Token 与耗时统计 |
| `error` | `message` | 上游异常（HTTP 错误、连接失败、超时） |

自检：

```powershell
curl.exe -s http://127.0.0.1:8765/api/meta
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8765/files/../server.py   # 期望 403
curl.exe -sN -X POST http://127.0.0.1:8765/api/chat -H "Content-Type: application/json" -d "{\"text\":\"查 F-004\"}"
```

---

## 五、上传与导出

**上传**（左栏「文件上传」）：单文件上限 40 MB，落 `%APPDATA%\ConstructionHarness\uploads\`，不入库。

| 类型 | 处理 | 说明 |
| --- | --- | --- |
| png / jpg / webp / gif | 转 base64 data URL，随消息作为多模态输入 | 上游只收图片，不收文件 |
| pdf | **本地用 PyMuPDF 提取每页文字**后送模型 | 上游直接收 PDF 会返回 400，故必须本地解析 |
| dwg | **仅登记**（文件名、大小） | DWG 是专有二进制，无解析器；不进模型上下文 |
| txt / md / csv | 直接读入 | 文本类资料 |

**导出**（右栏「导出」）：`导出设计文本` 打包 `deliverables/` 下四份成品；`附件1..5` 打包对应 `attachments/annexN/` 目录。文件名按 RFC 5987 编码，中文名在浏览器里正常显示。

---

## 六、数据目录解析顺序

程序按下列顺序找数据，**找到第一个像项目根的目录就用它**（判断标准：含 `data/`、`chapters/`、`qa/`、`attachments/`、`runs/`、`deliverables/` 中任意一个）：

1. `--data-dir` 指定的目录
2. 环境变量 `CODHOME`
3. **exe 所在目录**（把 exe 丢进仓库根即可直接读最新数据，改章节不用重新打包）
4. 打包进 exe 的资源（`sys._MEIPASS`，即打包时的数据快照）
5. 开发态：`apps/harness/backend` 往上三级的仓库根

都找不到时页面顶部会提示「未找到项目数据，请用 --data-dir 指定」。

> 想让工作台永远显示**最新**的章节，把 exe 复制到仓库根目录运行即可（第 3 条优先于内置快照）。

---

## 七、打包

```bat
python apps\harness\backend\build_exe.py
python apps\harness\backend\build_exe.py --clean      # 先清掉 build/ dist/
python apps\harness\backend\build_exe.py --no-data    # 不打包数据目录（exe 更小）
python apps\harness\backend\build_exe.py --no-pdf     # 不打包 PyMuPDF（PDF 仅登记不解析）
```

等价于：

```bat
python -m PyInstaller --onefile --noconsole --name ConstructionHarness ^
  --distpath dist --workpath apps\harness\build --specpath apps\harness\build --noconfirm --clean ^
  --add-data "apps\harness\web;web" ^
  --add-data "data;data" ^
  --add-data "chapters;chapters" ^
  --add-data "qa;qa" ^
  --add-data "attachments;attachments" ^
  --add-data "runs;runs" ^
  --add-data "deliverables;deliverables" ^
  --hidden-import pymupdf --hidden-import pymupdf._mupdf ^
  --hidden-import pymupdf._extra --hidden-import pymupdf.mupdf ^
  --exclude-module pandas --exclude-module scipy --exclude-module numpy ^
  --exclude-module IPython --exclude-module matplotlib --exclude-module PIL ^
  --exclude-module PyQt5 --exclude-module PySide6 ^
  apps\harness\backend\server.py
```

产物：`dist\ConstructionHarness.exe`（单文件，无控制台），约 40.6 MiB。

**为什么有一长串 `--exclude-module`**：`pymupdf/__init__.py` 里有 `from .table import find_tables`，而 `table.py` 里 `import pandas as pd`。这两句在运行时都是惰性的（只在调用对应函数时才 import），但 PyInstaller 做的是静态分析，会顺着它们把 pandas → scipy → numpy → IPython 整条链拖进 exe，体积从 12 MiB 涨到 150 MiB。本工作台只用 PyMuPDF 抽 PDF 的文字（`open` / `load_page` / `get_text` / `page_count`），这条链上的包一个都用不到。

**为什么必须加 `--hidden-import pymupdf._mupdf`**：PyMuPDF 的二进制扩展是动态加载的，不显式声明 PyInstaller 不会把它收进 exe。

---

## 八、常见问题

**Q1 双击没反应 / 浏览器没弹出来**
看日志：`%APPDATA%\ConstructionHarness\server.log`（超过 1 MB 自动截断重写）。
若杀毒软件拦截了 PyInstaller 单文件 exe，把 `dist` 目录加白名单。

**Q2 页面提示「未找到项目数据」**
exe 不在仓库根、也没带 `--data-dir`。把 exe 放进仓库根，或：
`ConstructionHarness.exe --data-dir "E:\...\Construction-Organization-Design"`

**Q3 端口被占用**
默认会自动顺延。想固定端口用 `--port`；想确认实际端口看日志里的 `监听 http://127.0.0.1:xxxx/`。

**Q4 想同时开两个实例（对比两份数据）**
第二个加 `--new-instance --port 8900`。

**Q5 章节更新了但页面没变**
exe 内嵌的是打包时的数据快照。把 exe 放到仓库根运行（读实时文件），或重新打包。浏览器强刷：`Ctrl+F5`。

**Q6 图片打不开**
`/files/` 只允许访问工作区内的文件；章节里的 `../attachments/...` 会被解析成 `/files/attachments/...`。确认附件目录里确有该文件。

**Q7 中文乱码**
所有响应都带 `charset=utf-8`，文件读写均为 `encoding='utf-8'`。若仍乱码，检查是否用了第三方代理改写了响应头。

**Q8 防火墙提示**
服务只绑定 `127.0.0.1`，不会对外网开放；允许或拒绝都不影响本机访问。

**Q9 对话报「未配置模型 API Key」**
点顶栏「⚙ 模型」填入 Key 并保存（保存后写入 `%APPDATA%\ConstructionHarness\model.json`），或设置环境变量 `DSHA_MODEL_KEY` 后重启。

**Q10 模型连不上**
先点「模型」面板的「测试连接」。上游是 OpenAI 兼容接口，需能访问 `https://agi.tongji.edu.cn/v1`。若模型名填错，`/v1/models` 会返回可用列表。

**Q11 思考链是空的**
思考链来自上游返回的 `reasoning` 字段。把「思考模式」从 `none` 改成 `low` / `medium` / `high` 即可；`none` 时上游不返回推理文本。

**Q12 PDF 上传提示「未解析文字」**
当前运行环境没有 PyMuPDF（源码模式未安装，或用了 `--no-pdf` 打包的 exe）。源码模式执行 `pip install pymupdf` 即可；或用 `--no-pdf` 之外的正常打包。

**Q13 exe 比以前大很多**
因为打进了 PyMuPDF（约 30 MiB）与 `deliverables/`（约 5 MiB）。要更小的 exe 用 `--no-pdf`（PDF 仅登记不解析）。

**Q14 保存模型配置后 Key 没了**
不应发生：保存时空值或打码的 key 都会保留原值。若确实丢了，说明配置文件被其他程序覆盖，检查 `%APPDATA%\ConstructionHarness\model.json` 是否可写。

---

## 九、目录结构

```
apps/harness/
├── backend/
│   ├── server.py        # 本地服务：路由、POST 代理、SSE 事件流、数据读取、路径安全、单实例、日志
│   ├── agent.py         # model+harness 运行时：工具系统、上下文管理、执行编排
│   ├── config_store.py  # 模型配置（%APPDATA%）与 RunRecord 留痕
│   └── build_exe.py     # PyInstaller 打包脚本
├── web/
│   └── index.html       # 单页应用（CSS/JS 全内联，无外链）
├── build/               # 打包中间产物（可删）
└── README.md
```

---

## 十、约束与边界

- **本地单用户**：只监听本机回环地址，无登录、无鉴权
- **仓库数据只读**：不会修改 `chapters/`、`data/`、`qa/`、`attachments/`、`deliverables/` 下任何文件
- **写入范围有限**：只写 `%APPDATA%\ConstructionHarness\`（模型配置、上传件、运行留痕）与日志
- **路径安全**：`/files/` 先 `os.path.realpath` 再校验前缀，越界返回 403；`/api/export/*` 只接受白名单目录名
- **密钥不入库**：源码不含任何 API Key；配置写在仓库之外
- **无控制台**：`--noconsole` 下 stdout 不可用，所有运行信息写 `%APPDATA%\ConstructionHarness\server.log`
- **外网请求只发往模型端点**：工作台不加载 CDN、不引外链字体、不上传任何仓库文件；工程数据是本地读取后拼进提示词的
