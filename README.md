# 注意力管理助手

一个以前后端分离架构实现的注意力管理系统，围绕任务拆分、专注记录、番茄钟、统计分析和智能建议提供完整工作流。项目当前已经完成 MySQL 化改造，并验证了前后端联调链路可用。

## 项目简介

这个项目的目标是把“任务规划 + 专注执行 + 数据复盘”串成一个连续闭环，帮助用户更清晰地管理工作内容与时间投入。系统支持基础账号体系、任务与子任务管理、注意力记录、番茄钟记录、统计报表，以及建议能力的整合。

当前已确认的运行链路：

- 前端运行在 `http://localhost:5173`
- 后端运行在 `http://localhost:8001`
- 前端通过 Vite 代理把 `/api` 请求转发到后端
- 后端默认使用 MySQL
- 旧的 `backend/test.db` 数据已经成功迁移到 MySQL

## 主要功能

- 用户注册、登录与鉴权
- 任务创建、更新、状态管理
- 子任务拆分与执行跟踪
- 注意力记录与专注行为采集
- 番茄钟记录与设置
- 统计分析与趋势展示
- 智能建议能力接入

## 技术栈

### 前端

- Vue 3
- Vite
- Vue Router
- Pinia
- Element Plus
- Axios
- ECharts

### 后端

- FastAPI
- SQLAlchemy
- Pydantic
- PyMySQL
- Uvicorn

### 数据库

- MySQL 8.x

## 项目结构

```text
1111/
├─ frontend/            Vue 3 前端工程
│  ├─ src/
│  ├─ package.json
│  └─ vite.config.js
├─ backend/             FastAPI 后端工程
│  ├─ app/
│  │  ├─ api/
│  │  ├─ core/
│  │  ├─ models/
│  │  ├─ schemas/
│  │  └─ services/
│  ├─ scripts/
│  ├─ tests/
│  ├─ db_init.sql
│  └─ README_MySQL.md
├─ ai_workflow/         AI 工作流相关能力
├─ docs/                业务与技术文档
├─ venv/                本地 Python 虚拟环境
└─ README.md
```

## 后端接口模块

当前后端已挂载以下 API 路由：

- `/api/auth`：注册、登录、认证相关
- `/api/attention`：注意力记录与分析
- `/api/pomodoro`：番茄钟记录与配置
- `/api/statistics`：统计分析与报表
- `/api/tasks`：任务与子任务管理
- `/api/suggestions`：建议相关能力

## 环境要求

- Node.js
- Python 3.14
- MySQL 8.x

## 快速开始

### 1. 准备后端环境

项目中已经存在本地虚拟环境，当前命令默认使用：

```powershell
.\venv\Scripts\python.exe
```

### 2. 配置数据库

后端从 `backend/.env` 读取数据库连接。当前格式如下：

```env
DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/trae
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

请将用户名、密码、库名改为你本机可用的 MySQL 配置。

### 3. 初始化 MySQL 表结构

在项目根目录执行：

```powershell
.\venv\Scripts\python.exe backend\scripts\init_mysql.py
```

这个脚本会：

- 检查 MySQL 连接是否可用
- 根据 SQLAlchemy 模型自动建表

### 4. 启动后端

```powershell
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

启动后可访问：

- 首页：`http://127.0.0.1:8001/`
- Swagger：`http://127.0.0.1:8001/docs`

### 5. 启动前端

如果已经安装前端依赖，可直接启动：

```powershell
cd frontend
node .\node_modules\vite\bin\vite.js --host 0.0.0.0 --port 5173
```

也可以使用 `package.json` 中的脚本：

```powershell
cd frontend
npm run dev
```

前端访问地址：

- `http://127.0.0.1:5173`

## 前后端联调说明

前端的代理配置位于 [frontend/vite.config.js](./frontend/vite.config.js)，当前规则是：

- 前端端口：`5173`
- `/api` 代理到：`http://127.0.0.1:8001`

这意味着前端开发环境下不需要手动修改接口前缀，只要后端运行在 `8001` 即可联调。

## MySQL 重构与数据迁移

项目已从默认 SQLite 运行方式调整为默认使用 MySQL。为了保留已有开发数据，同时避免手工迁移，项目新增了本地迁移脚本。

### 从 SQLite 导入数据到 MySQL

执行：

```powershell
.\venv\Scripts\python.exe backend\scripts\migrate_sqlite_to_mysql.py --mysql-url "mysql+pymysql://root:你的密码@127.0.0.1:3306/trae"
```

可选参数：

- `--sqlite-path`：指定 SQLite 数据库路径，默认是 `backend/test.db`
- `--skip-reset`：导入前不清空 MySQL 目标表

### 已迁移数据

本项目当前已经完成一次从 `backend/test.db` 到 MySQL 的迁移，迁移结果如下：

- `users`: 26
- `attention_records`: 45
- `tasks`: 22
- `subtasks`: 84
- `suggestions`: 57
- `pomodoro_records`: 16
- `pomodoro_settings`: 0
- `notifications`: 0

## 当前验证结果

当前已经完成并验证以下内容：

- MySQL 数据库连接成功
- 表结构初始化成功
- SQLite 历史数据迁移成功
- 后端已按 MySQL 配置启动
- 前端代理可正常访问后端
- 通过前端代理完成注册、登录和受保护接口请求

这说明当前仓库已经具备本地开发和联调的基础条件。

## 测试

后端当前包含统计接口相关测试，可通过以下方式运行：

```powershell
.\venv\Scripts\python.exe -m unittest backend.tests.test_statistics_api
```

## 常用命令

### 启动后端

```powershell
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### 启动前端

```powershell
cd frontend
npm run dev
```

### 初始化 MySQL

```powershell
.\venv\Scripts\python.exe backend\scripts\init_mysql.py
```

### 迁移 SQLite 数据到 MySQL

```powershell
.\venv\Scripts\python.exe backend\scripts\migrate_sqlite_to_mysql.py --mysql-url "mysql+pymysql://root:你的密码@127.0.0.1:3306/trae"
```

## SandboxReview 验收

仓库通过 [SandboxReview 可复用 GitHub Action](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/github-action.md) 检查非草稿同仓 PR 与 `main` 推送的回归。默认 `review-mode: push`：**DeepSeek 静态审查 + Base/Head 双沙箱固定套件**；需要仓库 secret `DEEPSEEK_API_KEY`，首次缺失会快速失败并提示配置。运行说明与当前运行记录见 [SandboxReview 配置说明](./.sandboxreview/README.md)。

工作流先运行 prepare job：Base 已有 `.sandboxreview` 时直接沿用；没有时由 DeepSeek 读取 Base README/文档生成候选配置与固定用例，再交给 review job 执行。当前包含静态审查与固定双路动态验收，不做 AI 浏览器自主探索、PR 评论、独立 Check 发布或审批流。工作流见 [`.github/workflows/sandboxreview.yml`](./.github/workflows/sandboxreview.yml)。

## 文档索引

项目中还保留了较完整的文档资料，建议按需要阅读：

- [MySQL 重构说明](./backend/README_MySQL.md)
- [产品需求文档](./docs/产品需求文档.md)
- [前端架构文档](./docs/前端架构文档.md)
- [后端架构文档](./docs/后端架构文档.md)
- [技术架构文档](./docs/技术架构文档.md)
- [测试用例文档](./docs/测试用例文档.md)
- [SandboxReview 配置与固定用例](./.sandboxreview/README.md)
- [SandboxReview GitHub Actions 工作流](./.github/workflows/sandboxreview.yml)

## 仓库清理说明

为了避免把本地运行产物和敏感信息提交到仓库，当前已经在 [`.gitignore`](./.gitignore) 中排除了以下内容：

- `venv/`
- `frontend/node_modules/`
- `frontend/dist/`
- 各目录下的 `__pycache__/`
- `.env` 文件
- `.db` 数据库文件
- `.log` 日志文件
- 本地缓存与运行产物目录

## 后续建议

- 修复 `bcrypt` 版本读取警告
- 清理部分 SQLAlchemy warning
- 补充根目录统一的依赖安装说明
- 增加部署说明和截图示例
- 补充更多接口测试与前端页面说明
