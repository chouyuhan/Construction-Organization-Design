# ConstructionHarness · 施工组织设计 Agent 工作台

同济大学新建综合楼区工程《施工组织设计》的**离线只读浏览工作台**。
双击一个 exe → 自动起本地服务 → 自动打开浏览器 → 在网页里看完全部 Agent 工作流产物。

- 纯 Python 3 标准库 + 单文件内嵌 HTML，**零第三方依赖、零 CDN、不联网、不需要数据库**
- 只监听 `127.0.0.1`，数据全部只读
- 单文件 exe，体积约 10~15 MB，免安装

---

## 一、快速使用

### 1. 双击运行

直接双击 `dist\\ConstructionHarness.exe`：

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
ConstructionHarness.exe --data-dir "D:\\备份\\Construction-Organization-Design"
```

### 3. 源码方式运行（不打包）

```bat
python apps\\harness\\backend\\server.py --no-browser --port 8799
```

---

## 二、数据目录解析顺序

程序按下列顺序找数据，**找到第一个像项目根的目录就用它**（判断标准：含 `data/`、`chapters/`、`qa/`、`attachments/`、`runs/` 中任意一个）：

1. `--data-dir` 指定的目录
2. 环境变量 `CODHOME`
3. **exe 所在目录**（把 exe 丢进仓库根即可直接读最新数据，改章节不用重新打包）
4. 打包进 exe 的资源（`sys._MEIPASS`，即打包时的数据快照）
5. 开发态：`apps/harness/backend` 往上三级的仓库根

都找不到时页面顶部会提示「未找到项目数据，请用 --data-dir 指定」。

> 想让工作台永远显示**最新**的章节，把 exe 复制到仓库根目录运行即可（第 3 条优先于内置快照）。

---

## 三、页面功能

顶部：工程名 + 版本 + 状态机进度条（INTAKE → FACTBASE → CONFLICT → STANDARDS → OUTLINE → DRAFT → QA → ASSEMBLE → EXPORTED），已完成阶段绿色、当前阶段蓝色高亮。

左侧 6 个页签：

| 页签 | 内容 |
| --- | --- |
| **概览** | 统计卡片（章节数/总汉字数/事实数/冲突数/规范数/QA 错误与警告/附件数）、进度计划摘要、章节完成度表、附件缩略图墙（点击放大） |
| **工程事实** | 可搜索表格：编号 / 参数 / 取值 / 单位 / 证据 / 状态 |
| **冲突裁定** | 卡片式：来源 A vs 来源 B → 裁定结论，严重度用色块（高红/中黄/低绿） |
| **规范清单** | 表格：编号 / 标准号 / 名称 / 用途 / 有效性 |
| **章节正文** | 左列表 + 右渲染（标题/段落/表格/列表/引用/图片），显示 front-matter 的贡献类型与 Agent 编号 |
| **质量报告** | QA 汇总卡片 + 全局一致性问题 + 每章问题清单（红=错误，黄=警告） |

其他：右上角 `◐ 主题` 按钮在 深色 / 浅色 / 跟随系统 之间切换（记在 localStorage）；Esc 关闭图片灯箱；页签状态记在 URL `#hash` 里。

---

## 四、HTTP 接口（全部 JSON，UTF-8）

| 路由 | 说明 |
| --- | --- |
| `GET /` | 单页应用 HTML |
| `GET /api/meta` | `{project, generated_at, python, version, data_dir, data_source, has_data, counts}` |
| `GET /api/facts` | `data/project/project_facts.json` 原文 |
| `GET /api/conflicts` | `data/project/conflicts.json` 原文 |
| `GET /api/standards` | `data/standards/standards.json` 原文 |
| `GET /api/schedule` | `data/project/schedule.json` 原文 |
| `GET /api/chapters` | `{chapters:[{id,title,words,sections,contribution,agents,skills,run_id,issues}]}` |
| `GET /api/chapter/<id>` | 单章 `{markdown, frontmatter, words, agents, skills, run_id}` |
| `GET /api/qa` | `{report, live, stale}`（report=qa_report.json，live=实时统计，stale=报告是否过期） |
| `GET /api/runs` | `{runs:[...]}`，`runs/*.json` 合并；无目录返回空数组 |
| `GET /api/attachments` | `{attachments:[{name,path,title,group,group_title,size}]}` |
| `GET /api/state` | 状态机当前阶段与各阶段时间（`runs/state.json`，缺失时用内置基线） |
| `GET /files/<相对路径>` | 工作区内的静态文件；`realpath` 校验，越界一律 403 |

自检：

```powershell
curl.exe -s http://127.0.0.1:8765/api/meta
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8765/files/../server.py   # 期望 403
```

---

## 五、打包

```bat
python apps\\harness\\backend\\build_exe.py
```

等价于：

```bat
python -m PyInstaller --onefile --noconsole --name ConstructionHarness ^
  --distpath dist --workpath apps\\harness\\build --specpath apps\\harness\\build --noconfirm --clean ^
  --add-data "apps\\harness\\web;web" ^
  --add-data "data;data" ^
  --add-data "chapters;chapters" ^
  --add-data "qa;qa" ^
  --add-data "attachments;attachments" ^
  --add-data "runs;runs" ^
  apps\\harness\\backend\\server.py
```

产物：`dist\\ConstructionHarness.exe`（单文件，无控制台）。
`--no-data` 只打包前端（exe 更小，运行时必须用 `--data-dir` 或放在仓库根）。

---

## 六、常见问题

**Q1 双击没反应 / 浏览器没弹出来**
看日志：`%APPDATA%\\ConstructionHarness\\server.log`（超过 1 MB 自动截断重写）。
若杀毒软件拦截了 PyInstaller 单文件 exe，把 `dist` 目录加白名单。

**Q2 页面提示「未找到项目数据」**
exe 不在仓库根、也没带 `--data-dir`。把 exe 放进仓库根，或：
`ConstructionHarness.exe --data-dir "E:\\...\\Construction-Organization-Design"`

**Q3 端口被占用**
默认会自动顺延。想固定端口用 `--port`；想确认实际端口看日志里的 `监听 http://127.0.0.1:xxxx/`。

**Q4 想同时开两个实例（对比两份数据）**
第二个加 `--new-instance --port 8900`。

**Q5 章节更新了但页面没变**
exe 内嵌的是打包时的数据快照。把 exe 放到仓库根运行（读实时文件），或重新打包。
浏览器强刷：`Ctrl+F5`。

**Q6 图片打不开**
`/files/` 只允许访问工作区内的文件；章节里的 `../attachments/...` 会被解析成 `/files/attachments/...`。确认附件目录里确有该文件。

**Q7 中文乱码**
所有响应都带 `charset=utf-8`，文件读写均为 `encoding='utf-8'`。若仍乱码，检查是否用了第三方代理改写了响应头。

**Q8 防火墙提示**
服务只绑定 `127.0.0.1`，不会对外网开放；允许或拒绝都不影响本机访问。

---

## 七、目录结构

```
apps/harness/
├── backend/
│   ├── server.py        # 本地服务（路由、数据读取、路径安全、单实例、日志）
│   └── build_exe.py     # PyInstaller 打包脚本
├── web/
│   └── index.html       # 单页应用（CSS/JS 全内联，无外链）
├── build/               # 打包中间产物（可删）
└── README.md
```

---

## 八、约束与边界

- **只读**：不会修改 chapters/、data/、qa/ 下任何文件
- **离线**：不发起任何外部网络请求，不加载 CDN、不引外链字体
- **单用户**：只监听本机回环地址，无登录、无鉴权（本地单人使用场景）
- **路径安全**：`/files/` 先 `os.path.realpath` 再校验前缀，越界返回 403
- **无控制台**：`--noconsole` 下 stdout 不可用，所有运行信息写 `%APPDATA%\\ConstructionHarness\\server.log`
