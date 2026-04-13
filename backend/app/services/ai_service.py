from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Literal, TypedDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_WORKFLOW_ENV = PROJECT_ROOT / "ai_workflow" / ".env"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class AIResponse(TypedDict):
    source: Literal["workflow", "fallback"]
    raw_output: str | None
    result: dict[str, Any]


class AIService:
    """Unified AI adapter. Prefer workflow output and fallback to local rules."""

    def __init__(self) -> None:
        self._load_ai_env()
        self._workflow_service = self._create_workflow_service()

    def analyze_attention(self, payload: dict[str, Any]) -> AIResponse:
        try:
            result = self._workflow_service.analyze_attention(payload) if self._workflow_service else None
        except Exception:
            result = None

        parsed = self._extract_data(result)
        if isinstance(parsed.get("recommendations"), list) and parsed["recommendations"]:
            normalized = {
                "average_intensity": self._to_float(parsed.get("average_intensity"), 0.0),
                "peak_times": self._to_str_list(parsed.get("peak_times")),
                "recommendations": self._to_str_list(parsed.get("recommendations")),
            }
            return self._workflow_response(normalized)

        fallback = {
            "average_intensity": None,
            "peak_times": [],
            "recommendations": self._fallback_attention_recommendations(payload),
        }
        return self._fallback_response(fallback)

    def split_task(self, payload: dict[str, Any]) -> AIResponse:
        description = str(payload.get("description") or "").strip()
        try:
            result = self._workflow_service.split_task(description) if self._workflow_service else None
        except Exception:
            result = None

        parsed = self._extract_data(result)
        subtasks_raw = parsed.get("subtasks")
        if isinstance(subtasks_raw, list):
            subtasks = []
            for item in subtasks_raw:
                if not isinstance(item, dict):
                    continue
                title = str(item.get("title") or "").strip()
                if not title:
                    continue
                subtasks.append(
                    {
                        "title": title,
                        "description": str(item.get("description") or "").strip() or None,
                        "estimated_time": self._to_int(item.get("estimated_time")),
                    }
                )
            if subtasks:
                return self._workflow_response({"subtasks": subtasks})

        return self._fallback_response({"subtasks": self._fallback_subtasks(payload)})

    def generate_task_suggestions(self, payload: dict[str, Any]) -> AIResponse:
        task = str(payload.get("task") or "").strip()
        context = str(payload.get("context") or "").strip()
        try:
            result = self._workflow_service.generate_task_suggestions(task, context) if self._workflow_service else None
        except Exception:
            result = None

        parsed = self._extract_data(result)
        suggestions = parsed.get("suggestions")
        if isinstance(suggestions, list) and suggestions:
            normalized = {
                "suggestions": self._to_str_list(suggestions),
                "estimated_time": self._to_int(parsed.get("estimated_time")) or 60,
                "optimal_time": str(parsed.get("optimal_time") or "14:00"),
            }
            return self._workflow_response(normalized)

        return self._fallback_response(self._fallback_task_suggestions(payload))

    def generate_suggestions(self, payload: dict[str, Any]) -> AIResponse:
        try:
            result = self._workflow_service.generate_suggestions(payload) if self._workflow_service else None
        except Exception:
            result = None

        parsed = self._extract_data(result)
        workflow = parsed.get("workflow")
        breaks = parsed.get("breaks")
        priorities = parsed.get("priorities")
        if any(isinstance(item, list) and item for item in (workflow, breaks, priorities)):
            normalized = {
                "workflow": self._to_str_list(workflow),
                "breaks": self._to_str_list(breaks),
                "priorities": self._to_str_list(priorities),
            }
            return self._workflow_response(normalized)

        return self._fallback_response(self._fallback_suggestions(payload))

    def _workflow_response(self, result: dict[str, Any]) -> AIResponse:
        return {
            "source": "workflow",
            "raw_output": json.dumps(result, ensure_ascii=False),
            "result": result,
        }

    def _fallback_response(self, result: dict[str, Any]) -> AIResponse:
        return {
            "source": "fallback",
            "raw_output": json.dumps(result, ensure_ascii=False),
            "result": result,
        }

    def _extract_data(self, result: Any) -> dict[str, Any]:
        if isinstance(result, dict):
            data = result.get("data")
            if isinstance(data, dict):
                return data
            return result
        return {}

    def _load_ai_env(self) -> None:
        if not AI_WORKFLOW_ENV.exists():
            return

        for raw_line in AI_WORKFLOW_ENV.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'").strip('"')
            if key and value and key not in os.environ:
                os.environ[key] = value

    def _create_workflow_service(self) -> Any | None:
        self._ensure_utf8_stdio()
        try:
            from ai_workflow.ai_service import AIService as WorkflowAIService
        except Exception:
            return None

        try:
            return WorkflowAIService()
        except Exception:
            return None

    def _ensure_utf8_stdio(self) -> None:
        for stream_name in ("stdout", "stderr"):
            stream = getattr(sys, stream_name, None)
            reconfigure = getattr(stream, "reconfigure", None)
            if callable(reconfigure):
                try:
                    reconfigure(encoding="utf-8")
                except Exception:
                    pass

    def _to_int(self, value: Any) -> int | None:
        if value is None:
            return None
        try:
            return max(int(value), 0)
        except (TypeError, ValueError):
            return None

    def _to_float(self, value: Any, default: float) -> float:
        try:
            return round(float(value), 2)
        except (TypeError, ValueError):
            return default

    def _to_str_list(self, value: Any) -> list[str]:
        if not isinstance(value, list):
            return []
        return [str(item).strip() for item in value if str(item).strip()]

    def _fallback_attention_recommendations(self, payload: dict[str, Any]) -> list[str]:
        records = payload.get("records", [])
        if not records:
            return ["暂无注意力数据，建议先记录 1-2 天数据后再分析。"]

        intensities = [item.get("intensity", 0) for item in records if isinstance(item, dict)]
        durations = [item.get("duration", 0) for item in records if isinstance(item, dict)]
        avg_intensity = sum(intensities) / len(intensities) if intensities else 0
        avg_duration = sum(durations) / len(durations) if durations else 0

        recommendations: list[str] = []
        if avg_intensity < 0.5:
            recommendations.append("建议缩短单次专注时长，先尝试 15-20 分钟的专注周期。")
        else:
            recommendations.append("当前专注状态较好，建议把核心任务安排在高专注时段。")

        if avg_duration > 45:
            recommendations.append("单次时长偏长，建议每 25-40 分钟主动休息一次。")
        else:
            recommendations.append("当前单次专注时长较合理，可以继续保持稳定节奏。")

        return recommendations

    def _fallback_subtasks(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        summary = str(payload.get("description") or "当前任务").strip()
        return [
            {
                "title": "明确目标与交付物",
                "description": f"梳理“{summary}”需要达成的结果和验收标准。",
                "estimated_time": 15,
            },
            {
                "title": "收集资料与前置条件",
                "description": "整理任务所需信息、资源和依赖事项，避免执行中反复中断。",
                "estimated_time": 20,
            },
            {
                "title": "执行核心工作",
                "description": "先完成最关键、最能推动结果的主要部分。",
                "estimated_time": 45,
            },
            {
                "title": "检查与收尾",
                "description": "复核结果，补充遗漏内容，并准备下一步动作。",
                "estimated_time": 15,
            },
        ]

    def _fallback_task_suggestions(self, payload: dict[str, Any]) -> dict[str, Any]:
        suggestions = [
            "将任务拆成 2-4 个可以直接开始的小步骤。",
            "优先处理对结果影响最大的核心部分。",
        ]
        context = str(payload.get("context") or "").strip()
        if context:
            suggestions.append("结合当前上下文，优先处理截止时间更近或依赖更多的部分。")

        return {
            "suggestions": suggestions,
            "estimated_time": 60,
            "optimal_time": "14:00",
        }

    def _fallback_suggestions(self, payload: dict[str, Any]) -> dict[str, Any]:
        tasks = payload.get("tasks", [])
        recent = payload.get("recent_suggestions", [])

        priorities = []
        for task in tasks:
            if not isinstance(task, dict):
                continue
            title = str(task.get("title") or "").strip()
            if title:
                priorities.append(title)

        workflow = [
            "先处理影响结果最大的任务，再推进次优先任务。",
            "把任务拆成更小的可执行步骤，降低启动阻力。",
            "预留固定专注时间处理核心工作。",
        ]
        breaks = [
            "每 25-40 分钟安排一次短休息，避免注意力持续下降。",
            "休息前记录下一步动作，回来后更容易继续。",
            "如果卡住，先切换到更具体的小动作再推进。",
        ]

        if isinstance(recent, list):
            for item in recent:
                text = str(item).strip()
                if text and text not in workflow:
                    workflow.append(text)
                    break

        return {
            "workflow": workflow[:4],
            "breaks": breaks[:4],
            "priorities": priorities[:3] or ["当前没有待处理任务，建议先创建一个明确目标。"],
        }
