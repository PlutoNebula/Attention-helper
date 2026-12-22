# SandboxReview 配置与固定用例

本目录是 Attention-helper 的 SandboxReview 受测项目配置与固定浏览器用例，由 [`.github/workflows/sandboxreview.yml`](../.github/workflows/sandboxreview.yml) 使用。

- [`project.json`](project.json)：镜像、依赖安装、服务启动、套件入口和超时预算。
- [`tests/browser.json`](tests/browser.json)：5 个固定用例，共 106 步。

## 工作流行为

- 非草稿、同仓库分支的 `pull_request` 自动触发；`push` 到 `main` 也会运行；fork PR 和草稿不执行。支持 `workflow_dispatch` 手动指定 Base/Head。
- PR 的检查名为 `SandboxReview / Fixed-suite double-sandbox check`，在 PR 的 Checks 或 Actions 页面查看；产物名为 `sandboxreview-<run_id>-<attempt>`。当前不会自动发表 PR 评论。
- 在 `ubuntu-24.04` GitHub 托管运行器上启动 OpenSandbox Server 1.3.0，然后运行 `compare --no-ai`。Base 与 Head 各创建一个独立沙箱，执行同一份固定用例。
- 为保证 PR 不能自行放宽验收条件，`project.json` 与 `tests/` 一律取自 **Base 提交**；Head 只作为被测应用。修改本目录的 PR 需要先合并或由维护者手动指定包含新配置的 Base 运行。
- 运行结束后上传 `reports/attention-helper/` 产物（含 `review.html`、两侧证据与截图），保留 14 天，并把摘要写入 Actions 运行摘要。
- 任何一步失败或回归门禁阻断都会使 job 失败；不会写回 PR 评论或独立 Check。当前未调用模型，也未实现 v2.1 中的 AI 探索、审批、`sandboxreview:skip` 和维护者命令。

手动触发示例（Base 必须包含本目录）：

```powershell
gh workflow run sandboxreview.yml -R PlutoNebula/Attention-helper `
  -f base_sha=<BASE_SHA> -f head_sha=<HEAD_SHA>
```

本地复现时，将本目录复制为 SandboxReview 工作区的 `projects/attention-helper/`，并把仓库放到 `projects/attention-helper/repository/`，再从 SandboxReview 根目录执行：

```powershell
uv run --locked compare_projects.py compare attention-helper <BASE_SHA> <HEAD_SHA> --no-ai
```

## GitHub Actions 运行记录

- 云端基线（2026-12-22，`workflow_dispatch`，`978ed97` → `978ed97`）：**成功**，5 用例 / 46 断言通过，退出码 0，耗时约 3m17s。两个沙箱 `69204614-4e34-4716-8359-9c6d3292c5af`、`ef347955-4388-4bc8-9dac-f60b9538179c` 均已销毁。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51023932469) · [产物](https://github.com/PlutoNebula/Attention-helper/actions/runs/51023932469/artifacts/17532123797)（约 9.5 MB）。
- 云端停止回归（Base `978ed97` → 临时分支提交 `3bebe2e`，分支已删除）：按预期**失败**，`timer_flow.timer_reset` 从 Base `25:00` 变为 Head `24:58`；门禁 `block`、`failure`、退出码 1，其余 45 条断言通过。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51024954055) · [产物](https://github.com/PlutoNebula/Attention-helper/actions/runs/51024954055/artifacts/17532517306)（约 11.4 MB）。
- 自动 `main` push 触发（`978ed97` → `ba873bf`）：**成功**，5 用例 / 46 断言，约 2m29s。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51025952699)。
- `workflow_dispatch` 与自动 `main` push 触发均已验证；`pull_request` 触发已接线，本 PR 用于首次真实验证。首次运行暴露了浏览器镜像首次拉取超过 SDK 30 秒创建超时的问题，现已在 `compare` 前预拉取 `project.json.image` 与 `opensandbox/execd:release-1.3.0`。

## 现状与已知缺口

- 2026-12-22 的本地试点中，固定套件基线 5 用例 / 46 断言通过，并能检出“停止番茄钟后不恢复时长”的回归；但未能检出“暂停后计时值继续下降”的回归，因为 `timer_flow` 没有限时重复采样，当前探针也缺少该动作。详见 [SandboxReview 试点记录](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/README.md)。
- `stats_after` 依赖 `stats_empty` 先创建的同账号，复用同一侧数据库；重跑需使用全新数据库。尚未实现每用例独立合成账号。
- 当前使用临时 SQLite（`/tmp/attention.db`），未覆盖项目默认的 MySQL 启动路径。
- 该工作流是 GitHub 托管运行器的固定套件试点，不是 v2.1 “通用 GitHub Action 与审查机器人”的完整实现。
