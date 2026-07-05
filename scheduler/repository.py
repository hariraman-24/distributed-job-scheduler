from __future__ import annotations

import json
import socket
import uuid
from datetime import timedelta
from typing import Any

from . import db
from .cron import next_run
from .errors import ConflictError, NotFoundError, ValidationError
from .retry import compute_delay_seconds, validate_retry_policy
from .security import hash_password, verify_password
from .timeutils import iso_now, parse_iso, to_iso, utcnow


class SchedulerRepository:
    def __init__(self, conn) -> None:
        self.conn = conn

    def create_user_with_org(
        self,
        email: str,
        password: str,
        display_name: str,
        organization_name: str,
    ) -> dict:
        now = iso_now()
        try:
            with db.transaction(self.conn, immediate=True):
                cur = self.conn.execute(
                    """
                    INSERT INTO users(email, password_hash, display_name, role, created_at)
                    VALUES (?, ?, ?, 'owner', ?)
                    """,
                    (email.lower().strip(), hash_password(password), display_name.strip(), now),
                )
                user_id = cur.lastrowid
                org_id = self.conn.execute(
                    "INSERT INTO organizations(name, created_at) VALUES (?, ?)",
                    (organization_name.strip(), now),
                ).lastrowid
                self.conn.execute(
                    "INSERT INTO memberships(organization_id, user_id, role, created_at) VALUES (?, ?, 'owner', ?)",
                    (org_id, user_id, now),
                )
                project = self.create_project(org_id, "Default Project", "default", "Seed project", commit=False)
        except Exception as exc:
            if "UNIQUE constraint failed: users.email" in str(exc):
                raise ConflictError("A user with this email already exists") from exc
            raise
        user = self.get_user(user_id)
        user["organization_id"] = org_id
        user["project_id"] = project["id"]
        return user

    def authenticate(self, email: str, password: str) -> dict:
        row = self.conn.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),)).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise ValidationError("Invalid email or password")
        return _public_user(dict(row))

    def get_user(self, user_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            raise NotFoundError("User")
        return _public_user(dict(row))

    def create_project(self, organization_id: int, name: str, slug: str, description: str = "", commit: bool = True) -> dict:
        now = iso_now()
        def work() -> dict:
            project_id = self.conn.execute(
                """
                INSERT INTO projects(organization_id, name, slug, description, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (organization_id, name.strip(), slug.strip(), description.strip(), now),
            ).lastrowid
            policy = self.create_retry_policy(
                project_id,
                name="default",
                strategy="exponential",
                max_attempts=3,
                base_delay_seconds=5,
                max_delay_seconds=300,
                jitter_percent=10,
                commit=False,
            )
            self.create_queue(project_id, "default", retry_policy_id=policy["id"], commit=False)
            return self.get_project(project_id)

        if commit:
            with db.transaction(self.conn, immediate=True):
                return work()
        return work()

    def list_projects(self, user_id: int) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT p.*, m.role AS membership_role
            FROM projects p
            JOIN memberships m ON m.organization_id = p.organization_id
            WHERE m.user_id = ?
            ORDER BY p.created_at DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_project(self, project_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if row is None:
            raise NotFoundError("Project")
        return dict(row)

    def create_retry_policy(
        self,
        project_id: int,
        name: str,
        strategy: str,
        max_attempts: int,
        base_delay_seconds: int,
        max_delay_seconds: int,
        jitter_percent: int = 0,
        commit: bool = True,
    ) -> dict:
        validate_retry_policy(strategy, max_attempts, base_delay_seconds, max_delay_seconds)
        now = iso_now()
        def work() -> dict:
            policy_id = self.conn.execute(
                """
                INSERT INTO retry_policies(project_id, name, strategy, max_attempts, base_delay_seconds,
                                          max_delay_seconds, jitter_percent, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (project_id, name.strip(), strategy, max_attempts, base_delay_seconds, max_delay_seconds, jitter_percent, now),
            ).lastrowid
            return self.get_retry_policy(policy_id)
        if commit:
            with db.transaction(self.conn, immediate=True):
                return work()
        return work()

    def list_retry_policies(self, project_id: int) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM retry_policies WHERE project_id = ? ORDER BY name", (project_id,)).fetchall()
        return [dict(row) for row in rows]

    def get_retry_policy(self, policy_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM retry_policies WHERE id = ?", (policy_id,)).fetchone()
        if row is None:
            raise NotFoundError("Retry policy")
        return dict(row)

    def create_queue(
        self,
        project_id: int,
        name: str,
        retry_policy_id: int | None = None,
        priority: int = 0,
        concurrency_limit: int = 4,
        rate_limit_per_minute: int | None = None,
        shard_count: int = 1,
        commit: bool = True,
    ) -> dict:
        if concurrency_limit < 1:
            raise ValidationError("Queue concurrency_limit must be at least 1")
        if shard_count < 1:
            raise ValidationError("Queue shard_count must be at least 1")
        now = iso_now()
        def work() -> dict:
            queue_id = self.conn.execute(
                """
                INSERT INTO queues(project_id, retry_policy_id, name, priority, concurrency_limit,
                                  rate_limit_per_minute, paused, shard_count, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
                """,
                (project_id, retry_policy_id, name.strip(), priority, concurrency_limit, rate_limit_per_minute, shard_count, now, now),
            ).lastrowid
            return self.get_queue(queue_id)
        if commit:
            with db.transaction(self.conn, immediate=True):
                return work()
        return work()

    def list_queues(self, project_id: int) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT q.*, rp.name AS retry_policy_name
            FROM queues q
            LEFT JOIN retry_policies rp ON rp.id = q.retry_policy_id
            WHERE q.project_id = ?
            ORDER BY q.priority DESC, q.name
            """,
            (project_id,),
        ).fetchall()
        return [dict(row) | {"stats": self.queue_stats(row["id"])} for row in rows]

    def get_queue(self, queue_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM queues WHERE id = ?", (queue_id,)).fetchone()
        if row is None:
            raise NotFoundError("Queue")
        return dict(row)

    def update_queue(self, queue_id: int, changes: dict[str, Any]) -> dict:
        allowed = {"name", "priority", "concurrency_limit", "rate_limit_per_minute", "paused", "retry_policy_id", "shard_count"}
        updates = {key: value for key, value in changes.items() if key in allowed}
        if not updates:
            return self.get_queue(queue_id)
        updates["updated_at"] = iso_now()
        assignments = ", ".join(f"{key} = ?" for key in updates)
        values = list(updates.values()) + [queue_id]
        with db.transaction(self.conn, immediate=True):
            self.conn.execute(f"UPDATE queues SET {assignments} WHERE id = ?", values)
        return self.get_queue(queue_id)

    def set_queue_paused(self, queue_id: int, paused: bool) -> dict:
        return self.update_queue(queue_id, {"paused": 1 if paused else 0})

    def queue_stats(self, queue_id: int) -> dict:
        rows = self.conn.execute(
            "SELECT status, COUNT(*) AS count FROM jobs WHERE queue_id = ? GROUP BY status",
            (queue_id,),
        ).fetchall()
        stats = {row["status"]: row["count"] for row in rows}
        stats["total"] = sum(stats.values())
        stats["oldest_queued_at"] = None
        oldest = self.conn.execute(
            "SELECT MIN(created_at) AS created_at FROM jobs WHERE queue_id = ? AND status IN ('queued','scheduled','blocked')",
            (queue_id,),
        ).fetchone()
        if oldest and oldest["created_at"]:
            stats["oldest_queued_at"] = oldest["created_at"]
        return stats

    def create_job(
        self,
        queue_id: int,
        job_type: str,
        payload: dict[str, Any],
        mode: str = "immediate",
        run_at: str | None = None,
        delay_seconds: int | None = None,
        cron: str | None = None,
        priority: int | None = None,
        idempotency_key: str | None = None,
        batch_id: str | None = None,
        shard_key: str | None = None,
        dependencies: list[int] | None = None,
        created_by: int | None = None,
    ) -> dict:
        queue = self.get_queue(queue_id)
        project_id = queue["project_id"]
        now_dt = utcnow()
        now = to_iso(now_dt)
        dependencies = dependencies or []
        if mode == "immediate":
            scheduled_for = now
            status = "queued"
        elif mode == "delayed":
            if delay_seconds is None or delay_seconds < 0:
                raise ValidationError("Delayed jobs require a non-negative delay_seconds")
            scheduled_for = to_iso(now_dt + timedelta(seconds=delay_seconds))
            status = "scheduled"
        elif mode == "scheduled":
            parsed = parse_iso(run_at)
            if parsed is None:
                raise ValidationError("Scheduled jobs require run_at")
            scheduled_for = to_iso(parsed)
            status = "queued" if parsed <= now_dt else "scheduled"
        elif mode == "recurring":
            if not cron:
                raise ValidationError("Recurring jobs require cron")
            next_at = next_run(cron, now_dt)
            return self.create_scheduled_job(project_id, queue_id, job_type, payload, cron, to_iso(next_at), created_by=created_by)
        else:
            raise ValidationError("mode must be immediate, delayed, scheduled, or recurring")
        if dependencies:
            status = "blocked"
        try:
            with db.transaction(self.conn, immediate=True):
                job_id = self.conn.execute(
                    """
                    INSERT INTO jobs(project_id, queue_id, batch_id, job_type, payload_json, status, priority,
                                     run_at, attempts, idempotency_key, shard_key, created_by, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?)
                    """,
                    (
                        project_id,
                        queue_id,
                        batch_id,
                        job_type.strip(),
                        _json(payload),
                        status,
                        queue["priority"] if priority is None else int(priority),
                        scheduled_for,
                        idempotency_key,
                        shard_key,
                        created_by,
                        now,
                        now,
                    ),
                ).lastrowid
                for dependency_id in dependencies:
                    self.conn.execute(
                        "INSERT INTO job_dependencies(job_id, depends_on_job_id, created_at) VALUES (?, ?, ?)",
                        (job_id, dependency_id, now),
                    )
                self.add_log(job_id, None, "info", f"Job accepted as {status}", commit=False)
        except Exception as exc:
            if "UNIQUE constraint failed: jobs.queue_id, jobs.idempotency_key" in str(exc):
                row = self.conn.execute(
                    "SELECT * FROM jobs WHERE queue_id = ? AND idempotency_key = ?",
                    (queue_id, idempotency_key),
                ).fetchone()
                if row:
                    return self.get_job(row["id"])
                raise
        return self.get_job(job_id)

    def create_batch(self, queue_id: int, jobs: list[dict[str, Any]], batch_id: str | None, created_by: int | None = None) -> dict:
        if not jobs:
            raise ValidationError("Batch must contain at least one job")
        batch = batch_id or uuid.uuid4().hex
        created = []
        for item in jobs:
            created.append(
                self.create_job(
                    queue_id,
                    item.get("job_type") or item.get("type") or "echo",
                    item.get("payload") or {},
                    mode=item.get("mode", "immediate"),
                    run_at=item.get("run_at"),
                    delay_seconds=item.get("delay_seconds"),
                    priority=item.get("priority"),
                    idempotency_key=item.get("idempotency_key"),
                    batch_id=batch,
                    shard_key=item.get("shard_key"),
                    dependencies=item.get("dependencies") or [],
                    created_by=created_by,
                )
            )
        return {"batch_id": batch, "jobs": created}

    def create_scheduled_job(
        self,
        project_id: int,
        queue_id: int,
        job_type: str,
        payload: dict[str, Any],
        cron: str,
        next_run_at: str,
        name: str | None = None,
        created_by: int | None = None,
    ) -> dict:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            schedule_id = self.conn.execute(
                """
                INSERT INTO scheduled_jobs(project_id, queue_id, name, job_type, payload_json, cron,
                                          timezone, next_run_at, enabled, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 'UTC', ?, 1, ?, ?)
                """,
                (project_id, queue_id, name or f"{job_type} {cron}", job_type, _json(payload), cron, next_run_at, now, now),
            ).lastrowid
            self.add_log_for_schedule(schedule_id, f"Recurring schedule created by user {created_by or 'system'}", commit=False)
        return self.get_scheduled_job(schedule_id)

    def add_log_for_schedule(self, schedule_id: int, message: str, commit: bool = True) -> None:
        row = self.conn.execute("SELECT id FROM jobs WHERE scheduled_job_id = ? ORDER BY created_at DESC LIMIT 1", (schedule_id,)).fetchone()
        if row:
            self.add_log(row["id"], None, "info", message, commit=commit)

    def get_scheduled_job(self, schedule_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM scheduled_jobs WHERE id = ?", (schedule_id,)).fetchone()
        if row is None:
            raise NotFoundError("Scheduled job")
        item = dict(row)
        item["payload"] = json.loads(item.pop("payload_json"))
        return item

    def list_scheduled_jobs(self, project_id: int | None = None) -> list[dict]:
        if project_id:
            rows = self.conn.execute("SELECT * FROM scheduled_jobs WHERE project_id = ? ORDER BY next_run_at", (project_id,)).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM scheduled_jobs ORDER BY next_run_at").fetchall()
        items = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            items.append(item)
        return items

    def materialize_due_schedules(self, limit: int = 100) -> list[dict]:
        now_dt = utcnow()
        now = to_iso(now_dt)
        materialized: list[dict] = []
        with db.transaction(self.conn, immediate=True):
            rows = self.conn.execute(
                """
                SELECT * FROM scheduled_jobs
                WHERE enabled = 1 AND next_run_at <= ?
                ORDER BY next_run_at
                LIMIT ?
                """,
                (now, limit),
            ).fetchall()
            for row in rows:
                schedule = dict(row)
                payload = json.loads(schedule["payload_json"])
                idempotency_key = f"schedule:{schedule['id']}:{schedule['next_run_at']}"
                try:
                    job_id = self.conn.execute(
                        """
                        INSERT INTO jobs(project_id, queue_id, scheduled_job_id, job_type, payload_json, status,
                                         priority, run_at, attempts, idempotency_key, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, 'queued',
                                (SELECT priority FROM queues WHERE id = ?), ?, 0, ?, ?, ?)
                        """,
                        (
                            schedule["project_id"],
                            schedule["queue_id"],
                            schedule["id"],
                            schedule["job_type"],
                            _json(payload),
                            schedule["queue_id"],
                            schedule["next_run_at"],
                            idempotency_key,
                            now,
                            now,
                        ),
                    ).lastrowid
                    self.add_log(job_id, None, "info", "Materialized from recurring schedule", commit=False)
                    materialized.append(self.get_job(job_id))
                except Exception:
                    pass
                next_at = next_run(schedule["cron"], parse_iso(schedule["next_run_at"]) or now_dt)
                self.conn.execute(
                    "UPDATE scheduled_jobs SET next_run_at = ?, updated_at = ? WHERE id = ?",
                    (to_iso(next_at), now, schedule["id"]),
                )
        return materialized

    def release_unblocked_jobs(self) -> int:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            rows = self.conn.execute(
                """
                SELECT j.id, j.run_at FROM jobs j
                WHERE j.status = 'blocked'
                AND NOT EXISTS (
                    SELECT 1 FROM job_dependencies d
                    JOIN jobs parent ON parent.id = d.depends_on_job_id
                    WHERE d.job_id = j.id AND parent.status <> 'completed'
                )
                """
            ).fetchall()
            for row in rows:
                target_status = "queued" if (parse_iso(row["run_at"]) or utcnow()) <= utcnow() else "scheduled"
                self.conn.execute("UPDATE jobs SET status = ?, updated_at = ? WHERE id = ?", (target_status, now, row["id"]))
                self.add_log(row["id"], None, "info", "Dependencies satisfied", commit=False)
        return len(rows)

    def list_jobs(
        self,
        project_id: int | None = None,
        queue_id: int | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> dict:
        page = max(1, page)
        page_size = min(100, max(1, page_size))
        clauses = []
        params: list[Any] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if queue_id:
            clauses.append("queue_id = ?")
            params.append(queue_id)
        if status:
            clauses.append("status = ?")
            params.append(status)
        where = "WHERE " + " AND ".join(clauses) if clauses else ""
        total = self.conn.execute(f"SELECT COUNT(*) AS count FROM jobs {where}", params).fetchone()["count"]
        rows = self.conn.execute(
            f"""
            SELECT * FROM jobs {where}
            ORDER BY created_at DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            params + [page_size, (page - 1) * page_size],
        ).fetchall()
        return {"items": [_hydrate_job(row) for row in rows], "page": page, "page_size": page_size, "total": total}

    def get_job(self, job_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if row is None:
            raise NotFoundError("Job")
        item = _hydrate_job(row)
        deps = self.conn.execute(
            "SELECT depends_on_job_id FROM job_dependencies WHERE job_id = ? ORDER BY depends_on_job_id",
            (job_id,),
        ).fetchall()
        item["dependencies"] = [row["depends_on_job_id"] for row in deps]
        return item

    def add_log(
        self,
        job_id: int,
        execution_id: int | None,
        level: str,
        message: str,
        metadata: dict[str, Any] | None = None,
        commit: bool = True,
    ) -> None:
        def work() -> None:
            self.conn.execute(
                """
                INSERT INTO job_logs(job_id, execution_id, level, message, metadata_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (job_id, execution_id, level, message, _json(metadata or {}), iso_now()),
            )
        if commit:
            with db.transaction(self.conn):
                work()
        else:
            work()

    def list_job_logs(self, job_id: int) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM job_logs WHERE job_id = ? ORDER BY created_at", (job_id,)).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            item["metadata"] = json.loads(item.pop("metadata_json"))
            items.append(item)
        return items

    def register_worker(self, name: str, max_concurrency: int) -> dict:
        now = iso_now()
        worker_id = f"wrk_{uuid.uuid4().hex[:16]}"
        hostname = socket.gethostname()
        with db.transaction(self.conn, immediate=True):
            self.conn.execute(
                """
                INSERT INTO workers(id, name, hostname, status, max_concurrency, active_jobs,
                                    started_at, last_heartbeat_at)
                VALUES (?, ?, ?, 'online', ?, 0, ?, ?)
                """,
                (worker_id, name, hostname, max_concurrency, now, now),
            )
        return self.get_worker(worker_id)

    def heartbeat_worker(self, worker_id: str, active_jobs: int, capacity: int) -> None:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            self.conn.execute(
                "UPDATE workers SET status = 'online', active_jobs = ?, last_heartbeat_at = ? WHERE id = ?",
                (active_jobs, now, worker_id),
            )
            self.conn.execute(
                "INSERT INTO worker_heartbeats(worker_id, active_jobs, capacity, recorded_at) VALUES (?, ?, ?, ?)",
                (worker_id, active_jobs, capacity, now),
            )
            self.conn.execute(
                """
                UPDATE job_executions
                SET heartbeat_at = ?
                WHERE worker_id = ? AND status = 'running'
                """,
                (now, worker_id),
            )
            lease_until = to_iso(utcnow() + timedelta(seconds=60))
            self.conn.execute(
                """
                UPDATE jobs SET lock_expires_at = ?
                WHERE locked_by = ? AND status IN ('claimed','running')
                """,
                (lease_until, worker_id),
            )

    def stop_worker(self, worker_id: str) -> None:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            self.conn.execute(
                "UPDATE workers SET status = 'offline', active_jobs = 0, stopped_at = ?, last_heartbeat_at = ? WHERE id = ?",
                (now, now, worker_id),
            )

    def list_workers(self) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM workers ORDER BY last_heartbeat_at DESC").fetchall()
        return [dict(row) for row in rows]

    def get_worker(self, worker_id: str) -> dict:
        row = self.conn.execute("SELECT * FROM workers WHERE id = ?", (worker_id,)).fetchone()
        if row is None:
            raise NotFoundError("Worker")
        return dict(row)

    def requeue_expired_claims(self) -> int:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            rows = self.conn.execute(
                """
                SELECT id FROM jobs
                WHERE status IN ('claimed','running') AND lock_expires_at IS NOT NULL AND lock_expires_at < ?
                """,
                (now,),
            ).fetchall()
            for row in rows:
                self.conn.execute(
                    """
                    UPDATE jobs
                    SET status = 'queued', locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (now, row["id"]),
                )
                self.add_log(row["id"], None, "warning", "Execution lease expired; job returned to queue", commit=False)
        return len(rows)

    def claim_jobs(self, worker_id: str, limit: int, lease_seconds: int = 60) -> list[dict]:
        if limit < 1:
            return []
        now = iso_now()
        lease_until = to_iso(utcnow() + timedelta(seconds=lease_seconds))
        claimed: list[dict] = []
        with db.transaction(self.conn, immediate=True):
            self.release_unblocked_jobs_without_transaction()
            queues = self.conn.execute(
                """
                SELECT * FROM queues
                WHERE paused = 0
                ORDER BY priority DESC, id ASC
                """
            ).fetchall()
            remaining = limit
            for queue in queues:
                if remaining <= 0:
                    break
                active = self.conn.execute(
                    """
                    SELECT COUNT(*) AS count FROM jobs
                    WHERE queue_id = ? AND status IN ('claimed','running')
                    AND (lock_expires_at IS NULL OR lock_expires_at >= ?)
                    """,
                    (queue["id"], now),
                ).fetchone()["count"]
                capacity = max(0, int(queue["concurrency_limit"]) - int(active))
                if queue["rate_limit_per_minute"]:
                    recent = self.conn.execute(
                        """
                        SELECT COUNT(*) AS count
                        FROM job_executions e
                        JOIN jobs j ON j.id = e.job_id
                        WHERE j.queue_id = ? AND e.started_at >= datetime('now', '-60 seconds')
                        """,
                        (queue["id"],),
                    ).fetchone()["count"]
                    capacity = min(capacity, max(0, int(queue["rate_limit_per_minute"]) - int(recent)))
                capacity = min(capacity, remaining)
                if capacity <= 0:
                    continue
                rows = self.conn.execute(
                    """
                    SELECT j.id
                    FROM jobs j
                    WHERE j.queue_id = ?
                    AND j.status IN ('queued','scheduled')
                    AND j.run_at <= ?
                    AND NOT EXISTS (
                        SELECT 1 FROM job_dependencies d
                        JOIN jobs parent ON parent.id = d.depends_on_job_id
                        WHERE d.job_id = j.id AND parent.status <> 'completed'
                    )
                    ORDER BY j.priority DESC, j.run_at ASC, j.created_at ASC, j.id ASC
                    LIMIT ?
                    """,
                    (queue["id"], now, capacity),
                ).fetchall()
                for row in rows:
                    updated = self.conn.execute(
                        """
                        UPDATE jobs
                        SET status = 'claimed', locked_by = ?, lock_expires_at = ?, updated_at = ?
                        WHERE id = ? AND status IN ('queued','scheduled')
                        """,
                        (worker_id, lease_until, now, row["id"]),
                    ).rowcount
                    if updated:
                        self.add_log(row["id"], None, "info", f"Claimed by {worker_id}", commit=False)
                        claimed.append(self.get_job(row["id"]))
                        remaining -= 1
            return claimed

    def release_unblocked_jobs_without_transaction(self) -> int:
        now = iso_now()
        rows = self.conn.execute(
            """
            SELECT j.id, j.run_at FROM jobs j
            WHERE j.status = 'blocked'
            AND NOT EXISTS (
                SELECT 1 FROM job_dependencies d
                JOIN jobs parent ON parent.id = d.depends_on_job_id
                WHERE d.job_id = j.id AND parent.status <> 'completed'
            )
            """
        ).fetchall()
        for row in rows:
            target_status = "queued" if (parse_iso(row["run_at"]) or utcnow()) <= utcnow() else "scheduled"
            self.conn.execute("UPDATE jobs SET status = ?, updated_at = ? WHERE id = ?", (target_status, now, row["id"]))
            self.add_log(row["id"], None, "info", "Dependencies satisfied", commit=False)
        return len(rows)

    def start_execution(self, job_id: int, worker_id: str) -> dict:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            job = self.get_job(job_id)
            if job["locked_by"] != worker_id or job["status"] != "claimed":
                raise ConflictError("Job is not claimed by this worker")
            attempt = int(job["attempts"]) + 1
            self.conn.execute(
                """
                UPDATE jobs
                SET status = 'running', attempts = ?, updated_at = ?
                WHERE id = ?
                """,
                (attempt, now, job_id),
            )
            execution_id = self.conn.execute(
                """
                INSERT INTO job_executions(job_id, worker_id, attempt, status, started_at, heartbeat_at)
                VALUES (?, ?, ?, 'running', ?, ?)
                """,
                (job_id, worker_id, attempt, now, now),
            ).lastrowid
            self.add_log(job_id, execution_id, "info", f"Started attempt {attempt}", commit=False)
            return self.get_execution(execution_id)

    def complete_execution(self, execution_id: int, result: dict[str, Any]) -> dict:
        now_dt = utcnow()
        now = to_iso(now_dt)
        with db.transaction(self.conn, immediate=True):
            execution = self.get_execution(execution_id)
            started_at = parse_iso(execution["started_at"]) or now_dt
            duration_ms = int((now_dt - started_at).total_seconds() * 1000)
            self.conn.execute(
                """
                UPDATE job_executions
                SET status = 'completed', finished_at = ?, duration_ms = ?, result_json = ?
                WHERE id = ?
                """,
                (now, duration_ms, _json(result), execution_id),
            )
            self.conn.execute(
                """
                UPDATE jobs
                SET status = 'completed', completed_at = ?, updated_at = ?, locked_by = NULL,
                    lock_expires_at = NULL, result_json = ?
                WHERE id = ?
                """,
                (now, now, _json(result), execution["job_id"]),
            )
            self.add_log(execution["job_id"], execution_id, "info", "Job completed", {"duration_ms": duration_ms}, commit=False)
            self.release_unblocked_jobs_without_transaction()
            return self.get_job(execution["job_id"])

    def fail_execution(self, execution_id: int, error: str) -> dict:
        now_dt = utcnow()
        now = to_iso(now_dt)
        with db.transaction(self.conn, immediate=True):
            execution = self.get_execution(execution_id)
            job = self.get_job(execution["job_id"])
            started_at = parse_iso(execution["started_at"]) or now_dt
            duration_ms = int((now_dt - started_at).total_seconds() * 1000)
            self.conn.execute(
                """
                UPDATE job_executions
                SET status = 'failed', finished_at = ?, duration_ms = ?, error = ?
                WHERE id = ?
                """,
                (now, duration_ms, error, execution_id),
            )
            policy = self.policy_for_queue(job["queue_id"])
            attempts = int(job["attempts"])
            if attempts < int(policy["max_attempts"]):
                next_attempt = attempts + 1
                delay = compute_delay_seconds(policy, next_attempt)
                scheduled_for = to_iso(now_dt + timedelta(seconds=delay))
                self.conn.execute(
                    """
                    UPDATE jobs
                    SET status = 'scheduled', run_at = ?, next_retry_at = ?, failure_reason = ?,
                        locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (scheduled_for, scheduled_for, error, now, job["id"]),
                )
                self.conn.execute(
                    """
                    INSERT INTO retry_history(job_id, execution_id, attempt, strategy, delay_seconds,
                                             scheduled_for, reason, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (job["id"], execution_id, attempts, policy["strategy"], delay, scheduled_for, error, now),
                )
                self.add_log(job["id"], execution_id, "warning", f"Attempt {attempts} failed; retry scheduled", {"delay_seconds": delay}, commit=False)
            else:
                self.conn.execute(
                    """
                    UPDATE jobs
                    SET status = 'dead_letter', failure_reason = ?, locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (error, now, job["id"]),
                )
                self.conn.execute(
                    """
                    INSERT OR REPLACE INTO dead_letter_queue(job_id, final_error, retry_count, failed_at, notes)
                    VALUES (?, ?, ?, ?, '')
                    """,
                    (job["id"], error, attempts, now),
                )
                self.add_log(job["id"], execution_id, "error", "Job moved to dead letter queue", {"error": error}, commit=False)
            return self.get_job(execution["job_id"])

    def policy_for_queue(self, queue_id: int) -> dict:
        row = self.conn.execute(
            """
            SELECT rp.*
            FROM queues q
            LEFT JOIN retry_policies rp ON rp.id = q.retry_policy_id
            WHERE q.id = ?
            """,
            (queue_id,),
        ).fetchone()
        if row and row["id"]:
            return dict(row)
        return {
            "strategy": "exponential",
            "max_attempts": 3,
            "base_delay_seconds": 5,
            "max_delay_seconds": 300,
            "jitter_percent": 0,
        }

    def get_execution(self, execution_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM job_executions WHERE id = ?", (execution_id,)).fetchone()
        if row is None:
            raise NotFoundError("Execution")
        item = dict(row)
        if item.get("result_json"):
            item["result"] = json.loads(item.pop("result_json"))
        return item

    def list_executions(self, job_id: int) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM job_executions WHERE job_id = ? ORDER BY started_at", (job_id,)).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            if item.get("result_json"):
                item["result"] = json.loads(item.pop("result_json"))
            items.append(item)
        return items

    def list_dead_letters(self, project_id: int | None = None) -> list[dict]:
        if project_id:
            rows = self.conn.execute(
                """
                SELECT dlq.*, j.project_id, j.queue_id, j.job_type
                FROM dead_letter_queue dlq
                JOIN jobs j ON j.id = dlq.job_id
                WHERE j.project_id = ?
                ORDER BY dlq.failed_at DESC
                """,
                (project_id,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT dlq.*, j.project_id, j.queue_id, j.job_type
                FROM dead_letter_queue dlq
                JOIN jobs j ON j.id = dlq.job_id
                ORDER BY dlq.failed_at DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def retry_dead_letter(self, job_id: int) -> dict:
        now = iso_now()
        with db.transaction(self.conn, immediate=True):
            job = self.get_job(job_id)
            if job["status"] != "dead_letter":
                raise ConflictError("Only dead-letter jobs can be retried manually")
            self.conn.execute(
                """
                UPDATE jobs
                SET status = 'queued', run_at = ?, attempts = 0, failure_reason = NULL,
                    next_retry_at = NULL, updated_at = ?
                WHERE id = ?
                """,
                (now, now, job_id),
            )
            self.conn.execute("DELETE FROM dead_letter_queue WHERE job_id = ?", (job_id,))
            self.add_log(job_id, None, "info", "Manually retried from dead letter queue", commit=False)
        return self.get_job(job_id)

    def metrics_summary(self, project_id: int | None = None) -> dict:
        params: list[Any] = []
        where = ""
        if project_id:
            where = "WHERE project_id = ?"
            params.append(project_id)
        by_status = self.conn.execute(f"SELECT status, COUNT(*) AS count FROM jobs {where} GROUP BY status", params).fetchall()
        throughput = self.conn.execute(
            """
            SELECT substr(finished_at, 1, 13) AS hour, COUNT(*) AS count
            FROM job_executions
            WHERE status = 'completed' AND finished_at IS NOT NULL
            GROUP BY substr(finished_at, 1, 13)
            ORDER BY hour DESC
            LIMIT 24
            """
        ).fetchall()
        failures = self.conn.execute(
            """
            SELECT substr(finished_at, 1, 13) AS hour, COUNT(*) AS count
            FROM job_executions
            WHERE status = 'failed' AND finished_at IS NOT NULL
            GROUP BY substr(finished_at, 1, 13)
            ORDER BY hour DESC
            LIMIT 24
            """
        ).fetchall()
        workers_online = self.conn.execute("SELECT COUNT(*) AS count FROM workers WHERE status = 'online'").fetchone()["count"]
        return {
            "by_status": {row["status"]: row["count"] for row in by_status},
            "throughput": [dict(row) for row in throughput],
            "failures": [dict(row) for row in failures],
            "workers_online": workers_online,
            "dead_letters": len(self.list_dead_letters(project_id)),
        }


def _hydrate_job(row) -> dict:
    item = dict(row)
    item["payload"] = json.loads(item.pop("payload_json"))
    if item.get("result_json"):
        item["result"] = json.loads(item.pop("result_json"))
    else:
        item.pop("result_json", None)
    return item


def _public_user(user: dict) -> dict:
    user.pop("password_hash", None)
    return user


def _json(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), sort_keys=True)
