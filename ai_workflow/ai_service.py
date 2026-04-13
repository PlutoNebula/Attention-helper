from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from hello_agents import HelloAgentsLLM


class AIService:
    """Workflow-side AI service that returns validated structured JSON."""

    def __init__(self) -> None:
        self._ensure_utf8_stdio()
        self._load_env()
        self.llm = HelloAgentsLLM()

    def analyze_attention(self, data: dict[str, Any]) -> dict[str, Any]:
        schema = {
            "average_intensity": "number between 0 and 1, keep 2 decimals",
            "peak_times": ["string, like HH:MM or HH:MM-HH:MM"],
            "recommendations": ["string"],
        }
        prompt = self._build_attention_prompt(data, schema)
        result = self._invoke_json(prompt)
        normalized = self._normalize_attention_result(result)
        return {"status": "success", "text": "attention analyzed", "data": normalized}

    def generate_task_suggestions(self, task: str, context: str | None = None) -> dict[str, Any]:
        schema = {
            "suggestions": ["string"],
            "estimated_time": "integer, minutes",
            "optimal_time": "string, like 14:00 or 2026-04-11T14:00:00",
        }
        prompt = self._build_task_suggestion_prompt(task, context, schema)
        result = self._invoke_json(prompt)
        normalized = self._normalize_task_suggestions_result(result)
        return {"status": "success", "text": "task suggestions generated", "data": normalized}

    def generate_suggestions(self, data: dict[str, Any]) -> dict[str, Any]:
        schema = {
            "workflow": ["string"],
            "breaks": ["string"],
            "priorities": ["string"],
        }
        prompt = self._build_suggestions_prompt(data, schema)
        result = self._invoke_json(prompt)
        normalized = self._normalize_suggestions_result(result)
        return {"status": "success", "text": "suggestions generated", "data": normalized}

    def split_task(self, description: str) -> dict[str, Any]:
        schema = {
            "subtasks": [
                {
                    "title": "string",
                    "description": "string",
                    "estimated_time": "integer, minutes",
                }
            ]
        }
        prompt = self._build_task_split_prompt(description, schema)
        result = self._invoke_json(prompt)
        normalized = self._normalize_task_split_result(result)
        return {"status": "success", "text": "task split generated", "data": normalized}

    def _build_attention_prompt(self, data: dict[str, Any], schema: dict[str, Any]) -> str:
        payload = json.dumps(data, ensure_ascii=False)
        schema_text = json.dumps(schema, ensure_ascii=False, indent=2)
        return (
            "你是一名注意力分析助手。\n"
            "只返回 JSON。\n"
            "除 JSON 结构字段名外，所有文本内容必须尽量使用简体中文。\n"
            "请根据输入记录分析专注质量，并给出可执行的中文建议。\n"
            f"Schema:\n{schema_text}\n"
            f"Input:\n{payload}"
        )

    def _build_task_suggestion_prompt(
        self, task: str, context: str | None, schema: dict[str, Any]
    ) -> str:
        payload = json.dumps({"task": task, "context": context or ""}, ensure_ascii=False)
        schema_text = json.dumps(schema, ensure_ascii=False, indent=2)
        return (
            "你是一名任务规划助手。\n"
            "只返回 JSON。\n"
            "除 JSON 结构字段名外，所有文本内容必须尽量使用简体中文。\n"
            "请生成 2-5 条具体的中文建议，并给出预估时长（分钟）与建议开始时间。\n"
            f"Schema:\n{schema_text}\n"
            f"Input:\n{payload}"
        )

    def _build_suggestions_prompt(self, data: dict[str, Any], schema: dict[str, Any]) -> str:
        payload = json.dumps(data, ensure_ascii=False)
        schema_text = json.dumps(schema, ensure_ascii=False, indent=2)
        return (
            "你是一名效率助手。\n"
            "只返回 JSON。\n"
            "除 JSON 结构字段名外，所有文本内容必须尽量使用简体中文。\n"
            "请基于用户的待办任务和最近的建议历史，生成：\n"
            "- workflow: 2-4 条具体的工作流建议\n"
            "- breaks: 2-4 条休息或节奏建议\n"
            "- priorities: 1-3 条简洁的优先关注点\n"
            "建议要务实、具体，避免空泛表达。\n"
            f"Schema:\n{schema_text}\n"
            f"Input:\n{payload}"
        )

    def _build_task_split_prompt(self, description: str, schema: dict[str, Any]) -> str:
        payload = json.dumps({"description": description}, ensure_ascii=False)
        schema_text = json.dumps(schema, ensure_ascii=False, indent=2)
        return (
            "你是一名任务拆解助手。\n"
            "只返回 JSON。\n"
            "除 JSON 结构字段名外，所有文本内容必须尽量使用简体中文。\n"
            "请按执行顺序将任务拆成 3-6 个具体子任务。\n"
            f"Schema:\n{schema_text}\n"
            f"Input:\n{payload}"
        )

    def _invoke_json(self, prompt: str) -> dict[str, Any]:
        messages = [
            {
                "role": "system",
                "content": "你是后端 AI 服务。只返回 JSON。除 JSON 结构字段名外，所有内容必须尽量使用简体中文，不要输出任何额外说明。",
            },
            {"role": "user", "content": prompt},
        ]
        response = self.llm.invoke(messages, temperature=0.2)
        content = getattr(response, "content", response)
        return self._parse_json_object(str(content))

    def _parse_json_object(self, content: str) -> dict[str, Any]:
        text = (content or "").strip()
        if text.startswith("```"):
            lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
            text = "\n".join(lines).strip()

        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}")
            if start == -1 or end == -1 or end <= start:
                raise ValueError(f"LLM did not return valid JSON: {content}")
            parsed = json.loads(text[start : end + 1])

        if not isinstance(parsed, dict):
            raise ValueError("LLM JSON result must be an object")
        return parsed

    def _normalize_attention_result(self, result: dict[str, Any]) -> dict[str, Any]:
        average = result.get("average_intensity", 0)
        try:
            average_value = round(min(max(float(average), 0.0), 1.0), 2)
        except (TypeError, ValueError):
            average_value = 0.0

        peak_times = [str(item).strip() for item in result.get("peak_times", []) if str(item).strip()]
        recommendations = [
            str(item).strip() for item in result.get("recommendations", []) if str(item).strip()
        ]
        if not recommendations:
            recommendations = ["建议先补充更多注意力记录，以便获得更准确的分析结果。"]

        return {
            "average_intensity": average_value,
            "peak_times": peak_times[:5],
            "recommendations": recommendations[:5],
        }

    def _normalize_task_suggestions_result(self, result: dict[str, Any]) -> dict[str, Any]:
        suggestions = [str(item).strip() for item in result.get("suggestions", []) if str(item).strip()]
        if not suggestions:
            raise ValueError("LLM did not return valid task suggestions")

        estimated_time = result.get("estimated_time", 60)
        try:
            estimated_time_value = max(int(estimated_time), 1)
        except (TypeError, ValueError):
            estimated_time_value = 60

        optimal_time = str(result.get("optimal_time") or "14:00").strip() or "14:00"
        return {
            "suggestions": suggestions[:5],
            "estimated_time": estimated_time_value,
            "optimal_time": optimal_time,
        }

    def _normalize_suggestions_result(self, result: dict[str, Any]) -> dict[str, Any]:
        workflow = [str(item).strip() for item in result.get("workflow", []) if str(item).strip()]
        breaks = [str(item).strip() for item in result.get("breaks", []) if str(item).strip()]
        priorities = [str(item).strip() for item in result.get("priorities", []) if str(item).strip()]

        if not workflow and not breaks and not priorities:
            raise ValueError("LLM did not return valid suggestions")

        return {
            "workflow": workflow[:4],
            "breaks": breaks[:4],
            "priorities": priorities[:3],
        }

    def _normalize_task_split_result(self, result: dict[str, Any]) -> dict[str, Any]:
        subtasks_raw = result.get("subtasks", [])
        subtasks: list[dict[str, Any]] = []

        for item in subtasks_raw:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            description = str(item.get("description") or "").strip()
            estimated_time = item.get("estimated_time", 30)
            if not title:
                continue

            try:
                estimated_time_value = max(int(estimated_time), 1)
            except (TypeError, ValueError):
                estimated_time_value = 30

            subtasks.append(
                {
                    "title": title,
                    "description": description or f"完成与{title}相关的工作",
                    "estimated_time": estimated_time_value,
                }
            )

        if not subtasks:
            raise ValueError("LLM did not return valid subtasks")

        return {"subtasks": subtasks[:6]}

    def _load_env(self) -> None:
        env_path = Path(__file__).resolve().parent / ".env"
        if not env_path.exists():
            return

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'").strip('"')
            if key and value and key not in os.environ:
                os.environ[key] = value

    def _ensure_utf8_stdio(self) -> None:
        for stream_name in ("stdout", "stderr"):
            stream = getattr(sys, stream_name, None)
            reconfigure = getattr(stream, "reconfigure", None)
            if callable(reconfigure):
                try:
                    reconfigure(encoding="utf-8")
                except Exception:
                    pass
