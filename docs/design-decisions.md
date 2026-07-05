# Design Decisions & Architectural Choices

This document outlines key technical decisions made during the design and implementation of the Distributed Job Scheduler Platform.

---

## 1. Relational Database Schema Normalization

### Why `JSONB` for Job Payloads and Templates?
The `payload` column in the `jobs` table and the `job_template` column in the `scheduled_jobs` table are modeled using PostgreSQL's native `JSONB` type:
- **Flexibility:** Jobs represent diverse workloads (e.g., sending emails, processing videos, sync tasks) requiring highly distinct parameter models. Structured JSON avoids table-per-job bloating.
- **Indexable Querying:** Unlike standard text fields, `JSONB` is parsed binary JSON, which allows us to search or index keys inside the payload if we want to run search queries on payloads in the future.
- **SQLite Compatibility:** For unit testing, we decorated the column using `.with_variant(JSON, "sqlite")`. This falls back to standard text-based JSON parsing during test collection but enforces Postgres `JSONB` in the Docker staging/production cluster.

### Why `job_executions` is Separate from `jobs`?
Instead of storing execution metadata inside columns of the `jobs` table, we split them into a separate `job_executions` table linked via a foreign key:
- **One-to-Many Retries:** Under network failures or database bottlenecks, a single job may be executed multiple times according to its retry policy. A separate table stores clean logs of every attempt, start/finish timestamps, durations, and specific execution exceptions.
- **Clean Audit Logs:** Separation keeps the `jobs` table lightweight and optimized for the claiming polling queries, as workers don't have to scan or update large stack trace text strings stored on the core queue records.

---

## 2. Queue Concurrency & Locking Strategy

### Why `SELECT ... FOR UPDATE SKIP LOCKED` over a Message Broker?
Usually, message brokers like RabbitMQ or Apache Kafka are used to distribute tasks. However, building the scheduling engine on a relational database using PostgreSQL `SKIP LOCKED` offers distinct advantages:
- **Atomic Transactional Guarantees:** A database-driven schedule allows us to perform transactions that claim a job *and* log an execution attempt atomically. If the worker crashes immediately after claiming, the database rolls back, resetting the job status. Message brokers require complex two-phase commits or manual acknowledgement to achieve the same guarantee.
- **Simpler Infrastructure:** We avoid the complexity of deploying, clustering, and monitoring message brokers in early stages. PostgreSQL serves as both the persistence store and the scheduling queue.
- **Dynamic Prioritization & Ordering:** Databases allow sorting by `priority DESC, run_at ASC` dynamically. Standard queues (like RabbitMQ) have limited priority support and cannot easily reorder messages that have already been queued.
- **SKIP LOCKED Concurrency:** A standard `FOR UPDATE` query blocks other workers until the locking transaction commits, causing serialization bottlenecks. `SKIP LOCKED` instructs Postgres to evaluate eligible jobs but skip any that are currently locked by other workers, achieving full concurrent throughput across multiple worker nodes without double claiming.

### Why Redis for Queue-Level Locks?
Redis (via `redis-py` locks) is used for queue-level actions:
- **Fast Mutexes:** Modifying queue states (pausing, resuming, changing concurrency limits) needs distributed synchronization. Acquiring a Redis lock before altering queue configuration prevents state synchronization bugs across multiple API service instances.
- **Idempotency checks:** We use Redis `SETNX` (set if not exists) as a fast, low-overhead distributed cache to register incoming `Idempotency-Key` headers. This prevents double job submissions before they hit Postgres.

---

## 3. Concurrency & Asyncio Execution Model

### The Python Asyncio Daemon Model
The worker service uses Python's asynchronous event loop (`asyncio`) to handle concurrent polling, heartbeats, and job executions:
- **High Concurrency, Low Overhead:** Asyncio utilizes cooperative multitasking on a single thread. Spawning 100 concurrent tasks uses a fraction of the memory and thread context-switching overhead of spawning 100 OS-level threads.
- **Cooperative Polling:** By awaiting network calls (PostgreSQL queries, Redis publications, Anthropic API calls), the event loop remains free to process heartbeats and poll other active queues.

---

## 4. Scaling Considerations (What to change for High-Scale Production)

If this platform were to scale to process millions of jobs per second:
1. **Database Partitioning:** The `jobs`, `job_executions`, and `job_logs` tables would grow rapidly. We would implement table partitioning on `jobs` by status or date (e.g. archiving completed jobs older than 7 days into cold storage) to keep active indices small enough to fit in RAM.
2. **Dedicated Broker for Telemetry:** Using Redis Pub/Sub for WebSockets works well for low-medium loads. For massive scales, we would route telemetry logs and console log lines through a streaming platform like Kafka or AWS Kinesis to avoid PostgreSQL writes on every single log line.
3. **Queue-level sharding:** We would shard PostgreSQL databases by project or organization so that databases can be scaled independently, reducing central resource constraints.
