# SandboxReview 试点测试

2026-12-22，使用 SandboxReview 当前本地 CLI（`compare --no-ai`）对 Attention-helper 运行了一轮固定用例的双版本验收。本页给出摘要；完整测试材料、回放截图和可复现补丁在 [SandboxReview 试点记录](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/README.md)。

## 结果

| 运行 | Base → Head | 结果 |
| --- | --- | --- |
| 基线（同一提交两端） | `395280f` → `395280f` | 5 用例 / 46 条断言通过；allow · success · exit 0 |
| 停止番茄钟后不再重置时长 | `395280f` → `cd39fe5` | `timer_reset`：Base `25:00` → Head `24:58`；block · failure · exit 1 |
| 暂停后仍继续倒计时 | `395280f` → `f335158` | 5 用例 / 46 条断言通过（**漏报**）；allow · exit 0 |

基线覆盖注册/登录、任务创建/刷新/完成、统计从 0 变 1、番茄钟开始/暂停/恢复/停止。每轮两侧各自启动独立 OpenSandbox，共 6 个沙箱均成功回收。

## 关键发现

- 当前对比器和固定套件能检出真实的停止重置回归：`timer_flow.timer_reset` 断言被标为 `regression_candidate`，门禁阻断。
- “暂停后继续倒计时”未被检出：当按钮仍正确切换为“开始”，而计时值继续下降时，现有 `timer_flow` 没有在暂停后等待并重复读取 `.timer-display .time`；当前探针也没有限时多点采样。因此不能把当前 46/46 当成番茄钟行为完整通过。
- 固定用例和配置位于 [`.sandboxreview/`](../.sandboxreview/README.md)。运行前需按其中说明复制到 SandboxReview 工作区；当前 CLI 尚未直接读取目标仓库的此目录。
- 本轮未调用模型，未覆盖 AI 静态审查/视觉探索、MySQL、GitHub Action 或并发取消；`stats_after` 仍依赖跨用例账号状态。

## 相关链接

- [SandboxReview 完整试点报告](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/README.md)
- [基线回放截图](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/images/baseline-replay.png)
- [停止回归回放截图](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/pilots/attention-helper/images/stop-regression-replay.png)
- [v2.1 实施计划（尚未实现）](https://github.com/PlutoNebula/SandboxReview/blob/main/docs/plans/01-github-action-plan.md)
