from __future__ import annotations

import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from scheduler import db
from scheduler.executors import default_registry
from scheduler.repository import SchedulerRepository
from scheduler.security import create_token, verify_token


class SchedulerTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.conn = db.connect(self.db_path)
        db.init_db(self.conn)
        self.repo = SchedulerRepository(self.conn)
        self.user = self.repo.create_user_with_org("test@example.com", "ChangeMe123!", "Test User", "Test Org")
        self.project = self.repo.get_project(self.user["project_id"])
        self.queue = self.repo.list_queues(self.project["id"])[0]
        self.worker = self.repo.register_worker("test-worker", 4)

    def tearDown(self) -> None:
        self.conn.close()
        self.tmp.cleanup()

    def test_password_login_and_token(self) -> None:
        user = self.repo.authenticate("test@example.com", "ChangeMe123!")
        token = create_token(user, "secret")
        payload = verify_token(token, "secret")
        self.assertEqual(payload["email"], "test@example.com")

    def test_idempotency_key_returns_existing_job(self) -> None:
        first = self.repo.create_job(self.queue["id"], "echo", {"a": 1}, idempotency_key="same")
        second = self.repo.create_job(self.queue["id"], "echo", {"a": 2}, idempotency_key="same")
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(second["payload"], {"a": 1})

    def test_delayed_job_is_not_claimed_until_due(self) -> None:
        self.repo.create_job(self.queue["id"], "echo", {}, mode="delayed", delay_seconds=60)
        claimed = self.repo.claim_jobs(self.worker["id"], 1)
        self.assertEqual(claimed, [])

    def test_atomic_claims_do_not_duplicate_under_concurrency(self) -> None:
        for index in range(12):
            self.repo.create_job(self.queue["id"], "echo", {"index": index})
        worker_ids = [self.repo.register_worker(f"worker-{i}", 4)["id"] for i in range(6)]

        def claim(worker_id: str) -> list[int]:
            conn = db.connect(self.db_path)
            try:
                repo = SchedulerRepository(conn)
                return [job["id"] for job in repo.claim_jobs(worker_id, 4)]
            finally:
                conn.close()

        with ThreadPoolExecutor(max_workers=6) as pool:
            claimed = [job_id for result in pool.map(claim, worker_ids) for job_id in result]

        self.assertEqual(len(claimed), len(set(claimed)))
        self.assertEqual(len(claimed), 4)

    def test_retry_then_completion(self) -> None:
        job = self.repo.create_job(self.queue["id"], "fail_until", {"failures_before_success": 1})
        claimed = self.repo.claim_jobs(self.worker["id"], 1)[0]
        execution = self.repo.start_execution(claimed["id"], self.worker["id"])
        failed = self.repo.fail_execution(execution["id"], "boom")
        self.assertEqual(failed["status"], "scheduled")
        self.conn.execute("UPDATE jobs SET run_at = ? WHERE id = ?", ("2000-01-01T00:00:00Z", job["id"]))
        claimed_again = self.repo.claim_jobs(self.worker["id"], 1)[0]
        execution_again = self.repo.start_execution(claimed_again["id"], self.worker["id"])
        done = self.repo.complete_execution(execution_again["id"], {"ok": True})
        self.assertEqual(done["status"], "completed")
        self.assertEqual(done["attempts"], 2)

    def test_dead_letter_after_attempts_exhausted_and_manual_retry(self) -> None:
        policy = self.repo.create_retry_policy(self.project["id"], "one-shot", "fixed", 1, 0, 0)
        queue = self.repo.update_queue(self.queue["id"], {"retry_policy_id": policy["id"]})
        job = self.repo.create_job(queue["id"], "fail", {})
        claimed = self.repo.claim_jobs(self.worker["id"], 1)[0]
        execution = self.repo.start_execution(claimed["id"], self.worker["id"])
        failed = self.repo.fail_execution(execution["id"], "always fails")
        self.assertEqual(failed["status"], "dead_letter")
        self.assertEqual(len(self.repo.list_dead_letters(self.project["id"])), 1)
        retried = self.repo.retry_dead_letter(job["id"])
        self.assertEqual(retried["status"], "queued")
        self.assertEqual(retried["attempts"], 0)

    def test_dependencies_block_until_parent_completes(self) -> None:
        parent = self.repo.create_job(self.queue["id"], "echo", {})
        child = self.repo.create_job(self.queue["id"], "echo", {}, dependencies=[parent["id"]])
        claimed = self.repo.claim_jobs(self.worker["id"], 2)
        self.assertEqual([job["id"] for job in claimed], [parent["id"]])
        execution = self.repo.start_execution(parent["id"], self.worker["id"])
        self.repo.complete_execution(execution["id"], {"ok": True})
        claimed_after = self.repo.claim_jobs(self.worker["id"], 2)
        self.assertEqual([job["id"] for job in claimed_after], [child["id"]])

    def test_recurring_schedule_materializes_due_job(self) -> None:
        schedule = self.repo.create_job(self.queue["id"], "echo", {"tick": True}, mode="recurring", cron="* * * * *")
        self.conn.execute("UPDATE scheduled_jobs SET next_run_at = ? WHERE id = ?", ("2000-01-01T00:00:00Z", schedule["id"]))
        materialized = self.repo.materialize_due_schedules()
        self.assertEqual(len(materialized), 1)
        self.assertEqual(materialized[0]["scheduled_job_id"], schedule["id"])

    def test_default_registry_executes_sum(self) -> None:
        registry = default_registry()
        job = {"job_type": "sum", "payload": {"values": [1, 2, 3]}}
        execution = {"attempt": 1}
        logs: list[tuple[str, str]] = []
        result = registry.execute(job, execution, lambda level, msg, meta=None: logs.append((level, msg)))
        self.assertEqual(result["total"], 6)
        self.assertTrue(logs)


if __name__ == "__main__":
    unittest.main()
