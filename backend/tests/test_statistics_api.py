from __future__ import annotations

import os
import sys
import unittest
from datetime import date, datetime, time, timedelta
from pathlib import Path
from uuid import uuid4


BACKEND_DIR = Path(__file__).resolve().parents[1]
TEMP_DB_PATH = BACKEND_DIR / "tests" / ".tmp_statistics_test.db"

if TEMP_DB_PATH.exists():
    TEMP_DB_PATH.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{TEMP_DB_PATH.resolve().as_posix()}"
os.environ["SECRET_KEY"] = "statistics-test-secret"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from app.core.database import engine, init_database
from app.main import app


class StatisticsApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_database()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()
        engine.dispose()
        if TEMP_DB_PATH.exists():
            TEMP_DB_PATH.unlink()

    def test_get_statistics_returns_aggregated_data(self) -> None:
        headers = self._register_and_login()
        today = date.today()
        yesterday = today - timedelta(days=1)

        self._create_task(headers, "Complete report", "high", status="completed")
        self._create_task(headers, "Plan next sprint", "medium")

        self._record_attention(headers, 30, 0.85, "coding", datetime.combine(today, time(9, 0)))
        self._record_attention(headers, 20, 0.65, "reading", datetime.combine(yesterday, time(9, 0)))

        self._record_pomodoro(headers, 25, "work", True)
        self._record_pomodoro(headers, 25, "work", True)
        self._record_pomodoro(headers, 5, "short_break", True)

        response = self.client.get("/api/statistics", headers=headers)

        self.assertEqual(response.status_code, 200)
        payload = response.json()

        self.assertEqual(payload["pomodoro_count"], 2)
        self.assertEqual(payload["completed_tasks"], 1)
        self.assertEqual(payload["average_focus_time"], 25.0)
        self.assertEqual(len(payload["weekly_trend"]), 7)

        trend_by_date = {item["date"]: item for item in payload["weekly_trend"]}
        self.assertEqual(trend_by_date[str(today)]["pomodoro_count"], 2)
        self.assertEqual(trend_by_date[str(today)]["completed_tasks"], 1)
        self.assertEqual(trend_by_date[str(today)]["total_focus_time"], 30)
        self.assertEqual(trend_by_date[str(yesterday)]["total_focus_time"], 20)

    def test_get_detailed_statistics_returns_date_range_report(self) -> None:
        headers = self._register_and_login()
        today = date.today()
        yesterday = today - timedelta(days=1)

        self._create_task(headers, "Ship release notes", "high", status="completed")
        self._create_task(headers, "Refine backlog", "medium")

        self._record_attention(headers, 30, 0.85, "coding", datetime.combine(today, time(9, 15)))
        self._record_attention(headers, 20, 0.65, "reading", datetime.combine(yesterday, time(9, 45)))

        self._record_pomodoro(headers, 25, "work", True)
        self._record_pomodoro(headers, 25, "work", True)

        response = self.client.get(
            f"/api/statistics/detailed?start_date={yesterday.isoformat()}&end_date={today.isoformat()}",
            headers=headers,
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()

        self.assertEqual(len(payload["daily_stats"]), 2)
        self.assertEqual(payload["task_completion"]["total_tasks"], 2)
        self.assertEqual(payload["task_completion"]["completed_tasks"], 1)
        self.assertEqual(payload["task_completion"]["pending_tasks"], 1)
        self.assertEqual(payload["task_completion"]["completion_rate"], 50.0)
        self.assertEqual(len(payload["focus_patterns"]), 1)
        self.assertEqual(payload["focus_patterns"][0]["hour"], 9)
        self.assertEqual(payload["focus_patterns"][0]["session_count"], 2)
        self.assertEqual(payload["focus_patterns"][0]["total_focus_time"], 50)

    def test_statistics_requires_authentication(self) -> None:
        response = self.client.get("/api/statistics")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Not authenticated")

    def test_detailed_statistics_rejects_invalid_date_range(self) -> None:
        headers = self._register_and_login()
        today = date.today()
        yesterday = today - timedelta(days=1)

        response = self.client.get(
            f"/api/statistics/detailed?start_date={today.isoformat()}&end_date={yesterday.isoformat()}",
            headers=headers,
        )

        self.assertEqual(response.status_code, 422)
        self.assertIn("end_date must be greater than or equal to start_date", response.text)

    def _register_and_login(self) -> dict[str, str]:
        email = f"stats_{uuid4().hex[:12]}@example.com"
        password = "Test123456"
        name = "Statistics Tester"

        register_response = self.client.post(
            "/api/auth/register",
            json={"email": email, "password": password, "name": name},
        )
        self.assertEqual(register_response.status_code, 200)

        login_response = self.client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        self.assertEqual(login_response.status_code, 200)

        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def _create_task(self, headers: dict[str, str], title: str, priority: str, status: str = "pending") -> None:
        create_response = self.client.post(
            "/api/tasks",
            headers=headers,
            json={"title": title, "description": f"{title} description", "priority": priority},
        )
        self.assertEqual(create_response.status_code, 200)
        task_id = create_response.json()["id"]

        if status != "pending":
            update_response = self.client.put(
                f"/api/tasks/{task_id}",
                headers=headers,
                json={"status": status},
            )
            self.assertEqual(update_response.status_code, 200)

    def _record_attention(
        self,
        headers: dict[str, str],
        duration: int,
        intensity: float,
        activity: str,
        created_at: datetime,
    ) -> None:
        response = self.client.post(
            "/api/attention",
            headers=headers,
            json={
                "duration": duration,
                "intensity": intensity,
                "activity": activity,
                "created_at": created_at.isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)

    def _record_pomodoro(self, headers: dict[str, str], duration: int, record_type: str, completed: bool) -> None:
        response = self.client.post(
            "/api/pomodoro",
            headers=headers,
            json={"duration": duration, "type": record_type, "completed": completed},
        )
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
