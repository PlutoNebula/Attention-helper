from __future__ import annotations

from hello_agents.tools import Tool, ToolParameter
from hello_agents.tools.response import ToolResponse


class TaskSuggestionTool(Tool):
    """任务建议工具"""

    def __init__(self):
        super().__init__(
            name="task_suggester",
            description="基于任务和上下文提供工作流建议",
        )

    def run(self, parameters):
        task = parameters.get("task") or parameters.get("input")
        context = parameters.get("context")

        if not task:
            return ToolResponse.error(code="INVALID_PARAM", message="参数 'task' 不能为空")

        suggestions = ["分解任务为小步骤", "优先处理核心功能"]
        if context:
            suggestions.append("结合上下文先处理影响最大的部分")

        return ToolResponse.success(
            text="任务建议生成完成",
            data={
                "suggestions": suggestions,
                "estimated_time": 60,
                "optimal_time": "2023-07-01T14:00:00",
            },
        )

    def get_parameters(self):
        return [
            ToolParameter(
                name="task",
                type="string",
                description="任务描述",
                required=True,
            ),
            ToolParameter(
                name="context",
                type="string",
                description="任务上下文",
                required=False,
            ),
        ]
