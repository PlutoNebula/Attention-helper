from __future__ import annotations

import json
from typing import Any

from hello_agents.tools.base import Tool, ToolParameter
from hello_agents.tools.response import ToolResponse


class AttentionAnalysisTool(Tool):
    """注意力分析工具"""

    def __init__(self):
        super().__init__(
            name="attention_analyzer",
            description="分析用户注意力数据，提供洞察和建议",
        )

    def run(self, parameters):
        attention_data = self._extract_payload(parameters, "data")

        if not attention_data:
            return ToolResponse.error(code="INVALID_PARAM", message="参数 'data' 不能为空")

        records = attention_data.get("records", []) if isinstance(attention_data, dict) else []
        if not records:
            return ToolResponse.error(code="INVALID_PARAM", message="注意力记录不能为空")

        intensities = [float(item.get("intensity", 0)) for item in records if isinstance(item, dict)]
        average_intensity = round(sum(intensities) / len(intensities), 2) if intensities else 0.0

        peak_times = [
            str(item.get("time", ""))[11:16] or str(item.get("time", ""))[:5]
            for item in records[:3]
            if isinstance(item, dict) and item.get("time")
        ]
        peak_times = peak_times or ["09:00", "14:00", "16:00"]

        recommendations = ["在上午9点安排重要任务", "下午2点后适当休息"]
        if average_intensity >= 0.8:
            recommendations.insert(0, "当前注意力表现较强，适合安排深度工作。")
        elif average_intensity <= 0.5:
            recommendations.insert(0, "建议缩短单次工作时长，并增加主动休息。")

        return ToolResponse.success(
            text="注意力数据分析完成",
            data={
                "average_intensity": average_intensity,
                "peak_times": peak_times,
                "recommendations": recommendations,
            },
        )

    def get_parameters(self):
        return [
            ToolParameter(
                name="data",
                type="string",
                description="注意力数据JSON字符串",
                required=True,
            )
        ]

    def _extract_payload(self, parameters: dict[str, Any], key: str) -> Any:
        value = parameters.get(key) or parameters.get("input")
        if isinstance(value, dict):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return None
