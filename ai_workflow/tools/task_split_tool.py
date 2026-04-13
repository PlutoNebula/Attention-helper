from __future__ import annotations

from hello_agents.tools import Tool, ToolParameter
from hello_agents.tools.response import ToolResponse


class TaskSplitTool(Tool):
    """任务拆分工具"""

    def __init__(self):
        super().__init__(
            name="task_splitter",
            description="将模糊任务拆分为可启动的具体动作",
        )

    def run(self, parameters):
        task_description = parameters.get("description") or parameters.get("input")

        if not task_description:
            return ToolResponse.error(code="INVALID_PARAM", message="参数 'description' 不能为空")

        result = {
            "subtasks": [
                {
                    "title": "查看学习资料",
                    "description": "浏览相关文档和教程",
                    "estimated_time": 30,
                },
                {
                    "title": "制定学习计划",
                    "description": "根据学习目标制定详细计划",
                    "estimated_time": 15,
                },
                {
                    "title": "开始学习第一个主题",
                    "description": "专注学习第一个核心概念",
                    "estimated_time": 45,
                },
                {
                    "title": "练习和巩固",
                    "description": "通过练习加深理解",
                    "estimated_time": 30,
                },
            ]
        }

        return ToolResponse.success(text="任务拆分完成", data=result)

    def get_parameters(self):
        return [
            ToolParameter(
                name="description",
                type="string",
                description="模糊任务描述，如'我要学习'、'我要写报告'",
                required=True,
            )
        ]
