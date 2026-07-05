# API Documentation

All REST routes are served under `/api/v1` and return JSON payloads.

---

## Authentication

### `POST /auth/register`
Creates a new administrator or user account.
* **Payload:**
  ```json
  {
    "email": "user@domain.com",
    "password": "securepassword",
    "role": "ADMIN"
  }
  ```
* **Response (201 Created):**
  ```json
  {
    "id": "d0f3fa4e-6b83-4aef-bfa4-a4f7e2d9a3b8",
    "email": "user@domain.com",
    "role": "ADMIN",
    "created_at": "2026-07-04T12:00:00.000000"
  }
  ```

### `POST /auth/login`
Authenticates user credentials and returns a JWT access token.
* **Payload:**
  ```json
  {
    "email": "user@domain.com",
    "password": "securepassword"
  }
  ```
* **Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
    "token_type": "bearer",
    "email": "user@domain.com",
    "role": "ADMIN"
  }
  ```

### `POST /auth/refresh`
Refreshes the current active JWT token session.
* **Headers:** `Authorization: Bearer <JWT_TOKEN>`
* **Response (200 OK):** (Same envelope as `/login`)

---

## Projects

### `GET /projects`
Retrieve all projects.
* **Headers:** `Authorization: Bearer <JWT_TOKEN>`

### `POST /projects`
Creates a project within an organization.
* **Headers:** `Authorization: Bearer <JWT_TOKEN>`
* **Payload:**
  ```json
  {
    "name": "Production Tasks",
    "organization_id": "a1b2c3d4-e5f6-7a8b-9c0d-e1f2a3b4c5d6"
  }
  ```

### `DELETE /projects/{id}`
Removes a project and cascades deletions to child queues and jobs.
* **Headers:** `Authorization: Bearer <JWT_TOKEN>`

---

## Queues

### `GET /queues`
Retrieve all queues.

### `POST /queues`
Creates a new queue under a project.
* **Payload:**
  ```json
  {
    "name": "critical-tasks",
    "project_id": "a1b2c3d4-e5f6-7a8b-9c0d-e1f2a3b4c5d6",
    "priority": 3,
    "max_concurrency": 10,
    "rate_limit_limit": 100,
    "rate_limit_window": 60
  }
  ```

### `PATCH /queues/{id}`
Updates queue settings (e.g. priority capacity). Protected by a Redis distributed lock.

### `PATCH /queues/{id}/pause`
Pauses the queue. Workers will cease claiming new tasks from it.

### `PATCH /queues/{id}/resume`
Resumes the queue.

### `GET /queues/{id}/stats`
Returns active task counts (queued, running, completed, failed, dead letter, active workers).

---

## Jobs

### `POST /jobs`
Enqueues a new job. Supports `Idempotency-Key` header validation.
* **Headers:** `Idempotency-Key: <unique_string>` (Optional)
* **Payload:**
  ```json
  {
    "queue_id": "e1f2a3b4-c5d6-7a8b-9c0d-e1f2a3b4c5d6",
    "type": "IMMEDIATE",
    "payload": {
      "sleep_seconds": 5,
      "should_fail": false
    },
    "priority": 2,
    "run_at": null
  }
  ```

### `GET /jobs`
List jobs with pagination.
* **Query Parameters:**
  - `queue_id`: (UUID, Optional)
  - `status`: (string, Optional)
  - `page`: (integer, default: 1)
  - `limit`: (integer, default: 20)

### `GET /jobs/{id}`
Retrieve a specific job's details, including attempt lists.

### `GET /jobs/{id}/logs`
Retrieve execution logging console statements.

### `POST /jobs/{id}/retry`
Force retry a failed or dead-letter job immediately.

### `POST /jobs/{id}/cancel`
Cancel a queued/scheduled job.

---

## Workers

### `GET /workers`
Lists all worker nodes, heartbeat age, and current loads.

---

## Dead Letter Queue (DLQ)

### `GET /dlq`
Lists all permanently failed dead letter entries with error messages and Claude-generated summaries.

### `POST /dlq/{id}/requeue`
Removes the job from the DLQ and schedules it back into the queue for execution.

---

## Metrics

### `GET /metrics/throughput`
Returns a 24-hour time-series dataset of completed vs failed execution rates.

### `GET /metrics/queue-health`
Returns backlog loads, active execution count, and 24h failure rates for all queues.

---

## WebSockets

### `WS /ws/dashboard`
Establishes a persistent live connection. Broadcasts real-time events:
* **Job Status Update:**
  ```json
  {
    "job_id": "uuid",
    "queue_id": "uuid",
    "status": "COMPLETED",
    "action": "completed"
  }
  ```
* **Worker Heartbeat:**
  ```json
  {
    "worker_id": "uuid",
    "hostname": "worker-node-1",
    "load": 2,
    "last_heartbeat_at": "timestamp",
    "status": "ACTIVE"
  }
  ```
