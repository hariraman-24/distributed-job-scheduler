from __future__ import annotations

from .repository import SchedulerRepository


def seed_demo(repo: SchedulerRepository) -> dict:
    existing = repo.conn.execute("SELECT id FROM users WHERE email = 'admin@example.com'").fetchone()
    if existing:
        user = repo.get_user(existing["id"])
        project = repo.list_projects(user["id"])[0]
        return {"user": user, "project": project}
    user = repo.create_user_with_org("admin@example.com", "ChangeMe123!", "Scheduler Admin", "Codity Labs")
    project_id = user["project_id"]
    policies = repo.list_retry_policies(project_id)
    default_policy = policies[0]
    high = repo.create_queue(
        project_id,
        "critical",
        retry_policy_id=default_policy["id"],
        priority=10,
        concurrency_limit=2,
        rate_limit_per_minute=30,
        shard_count=2,
    )
    default = repo.list_queues(project_id)[0]
    repo.create_job(default["id"], "echo", {"message": "hello scheduler"}, idempotency_key="seed-echo", created_by=user["id"])
    repo.create_job(default["id"], "sum", {"values": [4, 8, 15, 16, 23, 42]}, idempotency_key="seed-sum", created_by=user["id"])
    repo.create_job(high["id"], "fail_until", {"failures_before_success": 1}, idempotency_key="seed-retry", created_by=user["id"])
    repo.create_job(default["id"], "echo", {"kind": "recurring"}, mode="recurring", cron="*/5 * * * *", created_by=user["id"])
    return {"user": user, "project": repo.get_project(project_id)}
