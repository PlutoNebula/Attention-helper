# SandboxReview 固定用例与配置

本目录保存 Attention-helper 的 SandboxReview 受测项目配置和固定浏览器用例，用于回归对照。2026-12-22 的首轮试点结果与已知缺口见 [SandboxReview 试点测试](../docs/sandboxreview-pilot.md)。

## 文件

- [`project.json`](project.json)：镜像、安装、服务启动、固定套件入口和超时预算。
- [`tests/browser.json`](tests/browser.json)：5 个固定用例，共 106 步。

## 当前如何运行

截至 2026-12-22，SandboxReview 的本地 CLI 尚未直接读取目标仓库中的 `.sandboxreview/` 目录。需要将本目录复制为 SandboxReview 工作区的 `projects/attention-helper/`，并把 Attention-helper 检出到该项目的 `repository/`：

```powershell
git clone https://github.com/PlutoNebula/SandboxReview.git
Set-Location SandboxReview
git clone https://github.com/PlutoNebula/Attention-helper.git projects/attention-helper/repository
# 将本目录复制为 projects/attention-helper/ 后，项目的 tests/ 与 project.json 即就位
uv run --locked compare_projects.py compare attention-helper `
  395280f4fcf7ff0a000dade0d13901b9aa97f1a3 395280f4fcf7ff0a000dade0d13901b9aa97f1a3 --no-ai
```

`project.json` 的 `repository` 字段是 SandboxReview 工作区相对路径，因此保持 `projects/attention-helper/repository`；不要把它改成仓库内相对路径。`setup` 中的依赖版本、镜像和启动命令与试点运行一致。

## 用例覆盖

| 用例 | 主要断言 |
| --- | --- |
| `login_flow` | 注册 → 登录 → 登录接口返回当前账号 → 用户栏 → 受保护任务页与空任务列表 |
| `task_flow` | 创建任务 → 刷新后保留 → 完成后显示已完成 → 再刷新仍为已完成 |
| `stats_empty` | 新账号的 `/api/statistics`、`/api/statistics/detailed` 与两处已完成卡片均为 0 |
| `stats_after` | 同一账号完成任务后，两个接口与两处卡片均变为 1 |
| `timer_flow` | 初始 25:00 → 开始递减 → 暂停按钮变“开始” → 恢复按钮变“暂停” → 停止恢复 25:00 |

## 注意

- 本配置使用临时 SQLite（`/tmp/attention.db`），未覆盖项目默认的 MySQL 启动路径。
- `stats_after` 依赖 `stats_empty` 先创建的同账号，复用同一侧数据库；重跑需使用全新数据库。这不符合后续“每用例独立合成账号”的目标。
- `timer_flow` 只检查按钮和开始/停止时的文本，**不检查暂停后计时值是否保持**。试点中“暂停后继续倒计时”的回归因此被漏报；需要补限时重复采样后再把该用例视为完整。
- 本轮为 `compare --no-ai` 固定套件试点，未运行 AI 静态审查、AI 视觉探索、GitHub Action 或回写。v2.1 计划尚未实现，见 [SandboxReview 实施计划](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/plans/01-github-action-plan.md)。
