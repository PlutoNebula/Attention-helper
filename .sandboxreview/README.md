# SandboxReview 配置与固定用例

本目录是 Attention-helper 的 SandboxReview 受测项目配置与固定浏览器用例，由 [`.github/workflows/sandboxreview.yml`](../.github/workflows/sandboxreview.yml) 调用 [SandboxReview 可复用 Action](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/github-action.md) 使用。

- [`project.json`](project.json)：镜像、依赖安装、服务启动、套件入口和超时预算。
- [`tests/browser.json`](tests/browser.json)：5 个固定用例，共 106 步。

## 工作流行为

- 非草稿、同仓库分支的 `pull_request` 自动触发；`push` 到 `main` 也会运行；fork PR 和草稿不执行。支持 `workflow_dispatch` 手动指定 Base/Head。
- 调用固定到 `PlutoNebula/SandboxReview@5649293cebda3add70a6bc574d3a15cc9eae0875` 的复合 Action；在 `ubuntu-24.04` 上启动 OpenSandbox Server 1.3.0，并预拉取镜像与 execd。
- 先运行 `SandboxReview prepare` job：检查 **Base** 提交的 `.sandboxreview/project.json` 与 `suite`。如果已有完整配置，跳过生成、按原配置验收（本仓库当前走这一路径）；如果 Base 没有配置，则由 DeepSeek 读取 Base 的 README 与其他文档，生成 `project.json` 与固定用例，上传为 `sandboxreview-generated-config-<run_id>-<attempt>`，再由 review job 下载使用。**不覆盖现有 `.sandboxreview`；已有但不完整的配置会直接失败**。
- 默认 `review-mode: push`：**DeepSeek 静态审查 + Base/Head 双沙箱固定套件**。需要仓库 secret `DEEPSEEK_API_KEY`；缺失时 preflight 在 15 秒内失败并给出设置指引，不启动沙箱、不调用模型。`review-mode: fixed` 可只运行固定套件且不需要密钥。
- 配置仍以 Base 为信任边界：已有 `.sandboxreview` 时从 Base 读取；缺失时生成 job 读取 Base 文档与源码并产出候选配置。PR 不会使用自己的 `.sandboxreview`。生成的配置由 AI 基于 Base 文档产生、未经人工审核，生成说明与 unknowns 写在 `GENERATED.md` 并随 artifact 保存；模板要求需要账号的流程在用例内生成合成账号并完成注册。
- 运行结束后上传 `reports/attention-helper/` 产物（含 `review.html`、两侧证据与截图），保留 14 天，并把摘要写入 Actions 运行摘要。任何一步失败或回归门禁阻断都会使 job 失败。
- 不会写回 PR 评论或独立 Check；v2.1 的 AI 浏览器自主探索、审批、`sandboxreview:skip` 和维护者命令尚未实现。

手动触发示例：

```powershell
gh workflow run sandboxreview.yml -R PlutoNebula/Attention-helper `
  -f base_sha=<BASE_SHA> -f head_sha=<HEAD_SHA>
```

本地复现时，将本目录复制为 SandboxReview 工作区的 `projects/attention-helper/`，并把仓库放到 `projects/attention-helper/repository/`，再从 SandboxReview 根目录执行：

```powershell
uv run --locked compare_projects.py compare attention-helper <BASE_SHA> <HEAD_SHA> --no-ai
```

## 首次部署 / 轮换密钥

1. 在仓库 **Settings → Secrets and variables → Actions** 新建 Repository secret，名称为 `DEEPSEEK_API_KEY`，值为 DeepSeek API Key；或在已授权终端执行：

   ```powershell
   gh secret set DEEPSEEK_API_KEY --repo PlutoNebula/Attention-helper
   ```

2. 保存后重跑工作流。默认 `review-mode: push` 的 preflight 发现密钥缺失时会在启动沙箱和调用模型之前失败，并在运行摘要与错误注释中给出设置链接。
3. 不要把密钥写进 `workflow_dispatch` 输入或 workflow 文件：input 会进入运行元数据。若只需固定套件，可将调用步骤的 `review-mode` 改为 `fixed`，不需要密钥。

## 当前 GitHub Actions 运行记录

- **缺密钥预检**（`push`，`ba873bf` → `d51fc0b`）：按预期失败，12 秒退出；在启动沙箱和调用模型之前给出 `DEEPSEEK_API_KEY` 设置指引。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51041314958)。
- **prepare 跳过生成 + review 通过**（`push`，`8e179d7` → `86b65db`）：Base 已有 `.sandboxreview`，prepare 输出 `Base ... already has .sandboxreview/project.json; auto-generation skipped.`，review 静态 `success`、动态 `passed`。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51068519449)。
- **静态审查 + 双路动态**（`push`，`d51fc0b` → `ac43b29`，配置好密钥后）：**成功**；静态 `success`、双版本 `passed`；5 用例 / 46 断言；2m27s；两个沙箱均已销毁。[运行记录](https://github.com/PlutoNebula/Attention-helper/actions/runs/51042774503) · [产物](https://github.com/PlutoNebula/Attention-helper/actions/runs/51042774503/artifacts/17538963994)。
- 早前固定套件基线、停止回归和 `main` push 记录及回放证据见 [SandboxReview 试点记录](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/README.md)。首次云端运行曾遇到浏览器镜像首次拉取超过 30 秒创建超时，现已在 `compare` 前预拉取镜像。

## 现状与已知缺口

- 2026-12-22 的本地试点中，固定套件基线 5 用例 / 46 断言通过，并能检出“停止番茄钟后不恢复时长”的回归；但未能检出“暂停后计时值继续下降”的回归，因为 `timer_flow` 没有限时重复采样，当前探针也缺少该动作。详见 [SandboxReview 试点记录](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/README.md)。
- `stats_after` 依赖 `stats_empty` 先创建的同账号，复用同一侧数据库；重跑需使用全新数据库。尚未实现每用例独立合成账号。
- 当前使用临时 SQLite（`/tmp/attention.db`），未覆盖项目默认的 MySQL 启动路径。
- 默认 AI 模式当前只做静态审查与双路固定动态验收，不做 AI 视觉探索；尚未实现 v2.1 的完整机器人能力。
