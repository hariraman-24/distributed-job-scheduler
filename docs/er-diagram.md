# Entity Relationship (ER) Diagram

This entity relationship diagram maps the database tables, data types, constraint mappings, and primary/foreign keys implemented via Alembic migrations.

```mermaid
erDiagram
    users {
        uuid id PK
        string email UK
        string password_hash
        string role
        timestamp created_at
    }

    organizations {
        uuid id PK
        string name
        timestamp created_at
    }

    organization_members {
        uuid user_id PK, FK
        uuid organization_id PK, FK
        string role
        timestamp created_at
    }

    projects {
        uuid id PK
        string name
        uuid organization_id FK
        timestamp created_at
    }

    retry_policies {
        uuid id PK
        string name
        string strategy
        integer base_delay_ms
        integer max_retries
        integer max_delay_ms
        timestamp created_at
    }

    queues {
        uuid id PK
        uuid project_id FK
        string name
        integer priority
        integer max_concurrency
        boolean is_paused
        uuid default_retry_policy_id FK
        integer rate_limit_limit
        integer rate_limit_window
    }

    jobs {
        uuid id PK
        uuid queue_id FK
        string type
        jsonb payload
        string status
        integer priority
        timestamp run_at
        integer attempt_count
        string idempotency_key UK
        uuid retry_policy_id FK
        timestamp created_at
        timestamp updated_at
    }

    job_executions {
        uuid id PK
        uuid job_id FK
        uuid worker_id
        timestamp started_at
        timestamp finished_at
        string status
        text error_message
        integer duration_ms
    }

    scheduled_jobs {
        uuid id PK
        uuid project_id FK
        string name
        string cron_expression
        timestamp next_run_at
        jsonb job_template
        boolean is_active
        timestamp created_at
    }

    workers {
        uuid id PK
        string hostname
        string status
        integer max_concurrency
        timestamp last_heartbeat_at
    }

    worker_heartbeats {
        uuid id PK
        uuid worker_id FK
        timestamp created_at
        integer load
    }

    job_logs {
        uuid id PK
        uuid job_execution_id FK
        string log_level
        text message
        timestamp created_at
    }

    dead_letter_jobs {
        uuid id PK
        uuid job_id FK, UK
        timestamp failed_at
        text reason
        text ai_summary
        text ai_suggested_fix
    }

    %% Relationships
    users ||--o{ organization_members : "belongs to"
    organizations ||--o{ organization_members : "contains"
    organizations ||--o{ projects : "owns"
    projects ||--o{ queues : "owns"
    projects ||--o{ scheduled_jobs : "schedules"
    retry_policies ||--o{ queues : "defaults retry config"
    retry_policies ||--o{ jobs : "custom retry config"
    queues ||--o{ jobs : "contains"
    jobs ||--o{ job_executions : "executed by"
    jobs ||--o| dead_letter_jobs : "lands in"
    job_executions ||--o{ job_logs : "records log lines"
    workers ||--o{ worker_heartbeats : "reports metric log"
```

## Indexes and Constraints

1. **Unique Queue Name per Project:** A unique constraint is declared on `queues(project_id, name)` to prevent duplicate queues within a project.
2. **Idempotency Check Index:** An index `idx_jobs_idempotency_key` unique on `jobs(idempotency_key)` is enforced `WHERE idempotency_key IS NOT NULL` to safeguard against duplicate submissions.
3. **Atomic Claiming Composite Index:** A composite index `idx_jobs_queue_status_run_at` on `jobs(queue_id, status, run_at)` speeds up worker claiming selects.
4. **Partial Job Status Index:** A partial index `idx_jobs_status_partial` on `jobs(status) WHERE status IN ('QUEUED', 'SCHEDULED')` prevents full table scans on large tables by focusing claiming queries only on executable jobs.
5. **Worker Heartbeat Tracking:** A composite index `idx_worker_heartbeats_worker_created` on `worker_heartbeats(worker_id, created_at)` allows fast time-series analysis of worker workloads.
