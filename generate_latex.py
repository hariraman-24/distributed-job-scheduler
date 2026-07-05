import os
from pathlib import Path

# Files list matching the index with language mappings
REPORT_FILES = [
    ("pyproject.toml", "pyproject.toml", None),
    ("scheduler/__init__.py", "scheduler/__init__.py", "Python"),
    ("scheduler/api.py", "scheduler/api.py", "Python"),
    ("scheduler/cli.py", "scheduler/cli.py", "Python"),
    ("scheduler/cron.py", "scheduler/cron.py", "Python"),
    ("scheduler/db.py", "scheduler/db.py", "Python"),
    ("scheduler/errors.py", "scheduler/errors.py", "Python"),
    ("scheduler/executors.py", "scheduler/executors.py", "Python"),
    ("scheduler/repository.py", "scheduler/repository.py", "Python"),
    ("scheduler/retry.py", "scheduler/retry.py", "Python"),
    ("scheduler/schema.sql", "scheduler/schema.sql", "SQL"),
    ("scheduler/security.py", "scheduler/security.py", "Python"),
    ("scheduler/seed.py", "scheduler/seed.py", "Python"),
    ("scheduler/timeutils.py", "scheduler/timeutils.py", "Python"),
    ("scheduler/worker.py", "scheduler/worker.py", "Python"),
    ("web/static/index.html", "web/static/index.html", "HTML"),
    ("web/static/styles.css", "web/static/styles.css", None),
    ("web/static/app.js", "web/static/app.js", "Java"),
    ("tests/test_scheduler.py", "tests/test_scheduler.py", "Python"),
]

def load_file_content(path):
    p = Path(path)
    if not p.exists():
        return "", 0
    content = p.read_text(encoding="utf-8")
    line_count = len(content.splitlines())
    return content, line_count

def build_latex_file():
    code_sections = []
    file_table_rows = []
    
    # Read each source file and create listings block
    for idx, (display_name, file_path, language) in enumerate(REPORT_FILES, 1):
        content, line_count = load_file_content(file_path)
        file_table_rows.append(f"{display_name} & {line_count} \\\\")
        
        lang_option = f"[language={language}]" if language else ""
        code_sections.append(f"""
\\newpage
\\subsection*{{11.{idx} {display_name}}}
\\begin{{lstlisting}}{lang_option}
{content}
\\end{{lstlisting}}""")

    file_rows_latex = "\n".join(file_table_rows)
    code_sections_latex = "\n".join(code_sections)

    latex_content = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=1in]{geometry}
\usepackage{xcolor}
\usepackage{listings}
\usepackage{booktabs}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows, positioning}
\usepackage{hyperref}
\usepackage{fancyhdr}
\setlength{\headheight}{14pt}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{Distributed Job Scheduler - Project Report}
\fancyhead[R]{Page \thepage}
\fancyfoot[L]{Distributed Job Scheduler - Project Report}
\fancyfoot[R]{Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}

\definecolor{codegray}{rgb}{0.5,0.5,0.5}
\definecolor{backcolour}{rgb}{0.98,0.98,0.98}

\lstdefinestyle{codeStyle}{
    backgroundcolor=\color{backcolour},
    numberstyle=\tiny\color{codegray},
    basicstyle=\ttfamily\scriptsize,
    breakatwhitespace=false,
    breaklines=true,
    captionpos=b,
    keepspaces=true,
    numbers=left,
    numbersep=5pt,
    showspaces=false,
    showstringspaces=false,
    showtabs=false,
    tabsize=4
}
\lstset{style=codeStyle}

\begin{document}

% PAGE 1
\begin{center}
    \Huge\textbf{Distributed Job Scheduler} \\[0.5cm]
    \large Project Report
\end{center}

\vspace{1cm}
\noindent Project report for a production-inspired distributed job scheduling platform. This document describes the submitted source code, setup process, architecture, database model, REST APIs, design trade-offs, and automated tests.

\section*{Project Summary}
The system is a durable asynchronous job scheduler that accepts immediate, delayed, scheduled, recurring, and batch jobs. It persists job state in a relational schema, lets workers atomically claim work, records execution history and logs, retries failed jobs according to queue policy, and moves exhausted failures into a dead-letter queue. The web dashboard provides queue health, worker status, job inspection, log review, quick job creation, queue pause/resume, and recovery actions.

\vspace{0.5cm}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Area} & \textbf{Implementation} \\
\midrule
Backend & Python standard library HTTP server, repository state machine, signed bearer tokens, SQLite persistence. \\
Worker Runtime & Concurrent worker loop with polling, atomic claims, execution leases, heartbeats, graceful shutdown, and pluggable handlers. \\
Frontend & Responsive dark operations dashboard served by the backend using static HTML, CSS, and JavaScript. \\
Reliability & Idempotency keys, retry policies, dead-letter queue, job dependencies, timestamps, logs, metrics, and expired lease recovery. \\
Testing & Unit tests cover authentication, idempotency, scheduling, dependencies, concurrent claims, retry, DLQ, cron, and executor behavior. \\
\bottomrule
\end{tabular}
\end{table}

\newpage

% PAGE 2
\section*{1. Source Code With Setup Instructions}
The source code is organized so that the scheduler can be reviewed, run, and tested without installing external project dependencies. Python standard-library services are used for the runtime, while SQLite provides durable relational storage. The dashboard is shipped as static assets under \texttt{web/static}.

\subsection*{1.1 Source Code Structure}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Path} & \textbf{Purpose} \\
\midrule
scheduler/api.py & REST API server, route definitions, authentication checks, JSON response handling, static dashboard serving. \\
scheduler/repository.py & Core scheduling state machine: project, queue, job, worker, claim, retry, schedule, log, and DLQ operations. \\
scheduler/schema.sql & Relational schema, constraints, foreign keys, indexes, queue configuration, jobs, executions, logs, schedules, workers. \\
scheduler/worker.py & Concurrent worker runtime, polling loop, heartbeat loop, job execution, graceful shutdown. \\
scheduler/executors.py & Pluggable job handler registry with default handlers such as echo, sleep, sum, http\_request, fail, fail\_until. \\
scheduler/security.py & Password hashing and signed bearer token creation/verification. \\
scheduler/cli.py & Command-line entry points for init, seed, serve, worker, and scheduler tick. \\
web/static/ & Dashboard HTML, CSS, and JavaScript. \\
docs/ & Architecture, ER, API documentation, and design decisions. \\
tests/test\_scheduler.py & Automated tests for critical behavior. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{1.2 Setup Instructions}
\begin{lstlisting}[numbers=none]
python -m scheduler.cli init --db .\scheduler.db --seed
python -m scheduler.cli serve --db .\scheduler.db --host 127.0.0.1 --port 8080
\end{lstlisting}

\noindent Open \texttt{http://127.0.0.1:8080} and sign in with the seeded credentials:
\begin{table}[h]
\centering
\begin{tabular}{ll}
\toprule
\textbf{Email} & \textbf{Password} \\
\midrule
admin@example.com & ChangeMe123! \\
\bottomrule
\end{tabular}
\end{table}

\noindent Start a worker in another terminal:
\begin{lstlisting}[numbers=none]
python -m scheduler.cli worker --db .\scheduler.db --name local-worker --concurrency 4
\end{lstlisting}

\noindent Run the automated test suite:
\begin{lstlisting}[numbers=none]
python -m unittest discover -s tests -v
\end{lstlisting}

\newpage

% PAGE 3
\section*{2. Architecture Diagram}
The architecture separates transport, domain state transitions, persistence, and execution. API handlers and worker threads both go through \texttt{SchedulerRepository}, which centralizes validation and lifecycle rules. This prevents API-specific or worker-specific mutations from drifting apart.

\vspace{1cm}
\begin{center}
\begin{tikzpicture}[node distance=1.5cm, auto,
    block/.style={rectangle, draw, fill=blue!5, text width=2.8cm, text centered, rounded corners, minimum height=1cm},
    line/.style={draw, -latex}]
    
    \node [block] (dash) {Dashboard};
    \node [block, right=1.5cm of dash] (api) {REST API};
    \node [block, right=1.5cm of api] (repo) {Repository};
    \node [block, below=1.5cm of repo] (db) {SQLite WAL};
    \node [block, below=1.5cm of api] (worker) {Worker Nodes};
    \node [block, below=1.5cm of worker] (exec) {Executors};
    
    \path [line] (dash) -- (api);
    \path [line] (api) -- (repo);
    \path [line] (repo) -- (db);
    \path [line] (worker) -- (repo);
    \path [line] (worker) -- (exec);
\end{tikzpicture}
\end{center}

\subsection*{2.1 Runtime Components}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Component} & \textbf{Responsibility} \\
\midrule
Dashboard & Displays queue health, worker status, job explorer, logs, metrics, command center, and recovery actions. \\
REST API & Accepts authenticated requests for projects, queues, jobs, schedules, workers, metrics, and DLQ recovery. \\
SchedulerRepository & Owns the state machine: queue creation, job submission, atomic claims, execution completion/failure, retries, schedules, and logs. \\
SQLite WAL database & Persists normalized state with foreign keys, indexes, retry history, worker heartbeats, and dead-letter entries. \\
Workers & Poll queues, claim due jobs, execute handlers concurrently, heartbeat active work, and gracefully drain on shutdown. \\
ExecutorRegistry & Maps job\_type to Python handlers so additional job behavior can be added without changing the scheduling core. \\
\bottomrule
\end{tabular}
\end{table}

\newpage

% PAGE 4
\subsection*{2.2 Job Lifecycle}
Jobs enter as queued, scheduled, or blocked. Workers claim due jobs atomically, mark them running when execution starts, and then complete or fail them. Failures either schedule another attempt or move the job to \texttt{dead\_letter} when attempts are exhausted. Expired worker leases are returned to queued so work is not permanently lost.

\begin{verbatim}
queued / scheduled / blocked
 -> claimed by worker with lock_expires_at
 -> running when execution starts
 -> completed on success
 -> scheduled on retryable failure
 -> dead_letter when retry attempts are exhausted
 -> queued again when a claim or heartbeat lease expires
\end{verbatim}

\subsection*{2.3 Reliability Mechanics}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Mechanism} & \textbf{Why it matters} \\
\midrule
Atomic claim transaction & Workers claim due jobs in a single repository transaction so concurrent pollers do not duplicate work. \\
Execution lease & Each claim has lock\_expires\_at; expired claims can be requeued if a worker stops heartbeating. \\
Idempotency key & Client retries for job creation return the original job instead of creating duplicates. \\
Retry policy & Queues control max attempts, backoff strategy, and DLQ routing. \\
Queue controls & Priority, pause/resume, concurrency limit, rate limit, and shard metadata are modeled at the queue boundary. \\
\bottomrule
\end{tabular}
\end{table}

\newpage

% PAGE 5
\section*{3. ER Diagram}
The database uses a normalized relational model. Organizations own projects; projects own queues and retry policies; queues contain jobs and recurring schedules; jobs produce executions, logs, retry history, dependencies, and dead-letter records.

\vspace{1cm}
\begin{center}
\begin{tikzpicture}[node distance=1.5cm, auto,
    entity/.style={rectangle, draw, fill=gray!5, text width=2.8cm, text centered, rounded corners, minimum height=0.8cm},
    line/.style={draw, -}]
    
    \node [entity] (org) {Organizations};
    \node [entity, right=1cm of org] (proj) {Projects};
    \node [entity, below=1cm of proj] (q) {Queues};
    \node [entity, below=1cm of q] (job) {Jobs};
    \node [entity, below left=1.5cm of job] (exec) {Executions};
    \node [entity, below=1.5cm of job] (log) {Job Logs};
    \node [entity, below right=1.5cm of job] (retry) {Retry History};
    
    \path [line] (org) -- (proj);
    \path [line] (proj) -- (q);
    \path [line] (q) -- (job);
    \path [line] (job) -- (exec);
    \path [line] (job) -- (log);
    \path [line] (job) -- (retry);
\end{tikzpicture}
\end{center}

\subsection*{3.1 Relationship Summary}
\begin{table}[h]
\centering
\begin{tabular}{lll}
\toprule
\textbf{Parent} & \textbf{Relationship} & \textbf{Child} \\
\midrule
organizations & own & projects \\
projects & own & queues and retry\_policies \\
queues & contain & jobs and scheduled\_jobs \\
jobs & produce & executions, logs, retry\_history, and dead\_letter records \\
jobs & can depend on & other jobs through job\_dependencies \\
\bottomrule
\end{tabular}
\end{table}

\newpage

% PAGE 6
\subsection*{3.2 Key Tables}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Table} & \textbf{Description} \\
\midrule
users, organizations, memberships & Authentication identity, organization ownership, and role metadata. \\
projects & A project namespace that owns multiple queues and retry policies. \\
queues & Queue configuration including priority, concurrency limit, rate limit, pause flag, shard count, and retry policy. \\
jobs & Primary job record with status, payload, schedule time, attempts, idempotency key, lock owner, lock expiry, and result. \\
job\_executions & Attempt-level execution record with worker, attempt number, status, heartbeat, duration, error, and result. \\
job\_logs & Structured log stream tied to jobs and optional execution attempts. \\
retry\_history & Audit trail for retry decisions, strategy, delay, next scheduled time, and reason. \\
scheduled\_jobs & Recurring cron schedules that materialize jobs when due. \\
dead\_letter\_queue & Permanent failure records for jobs that exhausted retry policy. \\
workers, worker\_heartbeats & Worker registration, liveness, capacity, and active job tracking. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{3.3 Indexing and Constraints}
The schema includes indexes for worker polling, dashboard filtering, expired lock recovery, schedule materialization, execution lookup, and log lookup. Foreign keys and cascades keep project-level cleanup consistent, while unique constraints protect duplicate queue names and idempotent job submission.

\begin{lstlisting}[language=sql,numbers=none]
idx_jobs_claimable(queue_id, status, run_at, priority, created_at)
idx_jobs_project_status(project_id, status, updated_at)
idx_jobs_locked(status, lock_expires_at)
idx_schedules_due(enabled, next_run_at)
UNIQUE(queue_id, idempotency_key)
\end{lstlisting}

\newpage

% PAGE 7
\section*{4. API Documentation}
All API endpoints use JSON. Authenticated endpoints require an Authorization header containing a signed bearer token. Errors use a structured envelope with \texttt{error.code} and \texttt{error.message} so clients can handle failures predictably.

\subsection*{4.1 Authentication}
\begin{table}[h]
\centering
\begin{tabular}{lll}
\toprule
\textbf{Method} & \textbf{Endpoint} & \textbf{Purpose} \\
\midrule
POST & /api/auth/register & Create owner user, organization, default project, retry policy. \\
POST & /api/auth/login & Exchange email and password for a bearer token. \\
GET & /api/me & Return the authenticated user. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{4.2 Projects and Queues}
\begin{table}[h]
\centering
\begin{tabular}{lll}
\toprule
\textbf{Method} & \textbf{Endpoint} & \textbf{Purpose} \\
\midrule
GET & /api/projects & List accessible projects. \\
POST & /api/projects & Create a project with default retry policy and queue. \\
GET & /api/projects/\{project\_id\}/queues & List queues with configuration and computed stats. \\
POST & /api/projects/\{project\_id\}/queues & Create a queue with priority, concurrency, and rate limit. \\
PATCH & /api/queues/\{queue\_id\} & Update queue configuration. \\
POST & /api/queues/\{queue\_id\}/pause & Pause worker claims for a queue. \\
POST & /api/queues/\{queue\_id\}/resume & Resume worker claims for a queue. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{4.3 Jobs, Workers, Metrics}
\begin{table}[h]
\centering
\begin{tabular}{lll}
\toprule
\textbf{Method} & \textbf{Endpoint} & \textbf{Purpose} \\
\midrule
POST & /api/queues/\{queue\_id\}/jobs & Create immediate, delayed, scheduled, or recurring jobs. \\
POST & /api/queues/\{queue\_id\}/jobs/batch & Create a batch of jobs with a shared batch\_id. \\
GET & /api/jobs & Filter and paginate jobs by project, queue, status. \\
GET & /api/jobs/\{job\_id\} & Inspect job details, dependencies, executions, and logs. \\
GET & /api/jobs/\{job\_id\}/logs & Return job log stream. \\
POST & /api/jobs/\{job\_id\}/retry & Move a dead-letter job back to queued. \\
GET & /api/workers & List worker status, capacity, and liveness. \\
GET & /api/metrics/summary & Return status counts, throughput, and DLQ count. \\
\bottomrule
\end{tabular}
\end{table}

\newpage

% PAGE 8
\section*{5. API Payload Examples}
\subsection*{Immediate job request:}
\begin{lstlisting}[numbers=none]
POST /api/queues/1/jobs
{
  "job_type": "echo",
  "payload": { "message": "hello" },
  "mode": "immediate",
  "idempotency_key": "client-request-123"
}
\end{lstlisting}

\subsection*{Delayed job request:}
\begin{lstlisting}[numbers=none]
{
  "job_type": "sleep",
  "payload": { "seconds": 5 },
  "mode": "delayed",
  "delay_seconds": 60
}
\end{lstlisting}

\subsection*{Recurring job request:}
\begin{lstlisting}[numbers=none]
{
  "job_type": "echo",
  "payload": { "kind": "heartbeat" },
  "mode": "recurring",
  "cron": "*/5 * * * *"
}
\end{lstlisting}

\subsection*{Batch job request:}
\begin{lstlisting}[numbers=none]
{
  "batch_id": "import-2026-07-04",
  "jobs": [
    { "job_type": "echo", "payload": { "row": 1 } },
    { "job_type": "echo", "payload": { "row": 2 }, "dependencies": [1] }
  ]
}
\end{lstlisting}

\subsection*{Error response format:}
\begin{lstlisting}[numbers=none]
{
  "error": {
    "code": "validation_error",
    "message": "run_at is required"
  }
}
\end{lstlisting}

\newpage

% PAGE 9
\section*{6. Design Decisions and Major Trade-Offs}

\subsection*{6.1 Dependency-Light Stack}
The project uses Python's standard library plus SQLite so the reviewer can run the system immediately. This reduces setup friction and keeps the focus on scheduling logic, concurrency control, persistence, and testability.

\subsection*{6.2 SQLite WAL for a Self-Contained Submission}
SQLite is not intended to replace PostgreSQL for high-write multi-node production workloads. However, WAL mode, foreign keys, indexes, and \texttt{BEGIN IMMEDIATE} transactions are sufficient to demonstrate the same core patterns that would be used with PostgreSQL row locks.
\textit{Production swap: replace SQLite claim logic with PostgreSQL SELECT ... FOR UPDATE SKIP LOCKED.}

\subsection*{6.3 Repository-Owned State Machine}
All job lifecycle transitions are implemented inside \texttt{SchedulerRepository}. API handlers and workers do not update lifecycle columns directly. This keeps retries, logs, timestamps, lock handling, and status changes consistent across all callers.

\subsection*{6.4 Lease-Based Claiming}
Workers claim jobs by moving them to claimed with \texttt{locked\_by} and \texttt{lock\_expires\_at}. Heartbeats extend leases. If a worker disappears, expired leases are requeued so work is not stranded. This gives at-least-once execution while preventing duplicate claims during healthy operation.

\subsection*{6.5 Idempotency}
Job creation supports idempotency keys through \texttt{UNIQUE(queue\_id, idempotency\_key)}. If clients retry a create request with the same idempotency key, the original job is returned instead of creating a duplicate.

\subsection*{6.6 Retry and Dead-Letter Semantics}
Retry policy is configured per queue. Failed executions either reschedule according to fixed, linear, or exponential backoff, or move the dead-letter queue after attempts are exhausted.

\subsection*{6.7 Dashboard as Operations Console}
The dashboard is intentionally an operational tool rather than a landing page. It prioritizes queue health, worker freshness, job search, logs, command-center actions, and recovery workflows.

\newpage

% PAGE 10
\section*{7. Source Code Evidence}

\subsection*{7.1 Atomic Claiming Concept}
\begin{lstlisting}[language=python,numbers=none]
with db.transaction(conn, immediate=True):
    release_unblocked_jobs_without_transaction()
    for queue in active_queues_ordered_by_priority:
        capacity = queue.concurrency_limit - active_claims
        rows = select_due_jobs(queue, capacity)
        update each selected job:
            status = 'claimed'
            locked_by = worker_id
            lock_expires_at = now + lease_seconds
\end{lstlisting}

\subsection*{7.2 Retry Failure Path}
\begin{lstlisting}[language=python,numbers=none]
if attempts < policy.max_attempts:
    delay = compute_delay_seconds(policy, next_attempt)
    status = 'scheduled'
    run_at = now + delay
    insert retry_history row
else:
    status = 'dead_letter'
    insert dead_letter_queue row
\end{lstlisting}

\subsection*{7.3 Worker Runtime Concept}
\begin{lstlisting}[language=python,numbers=none]
while not stopping:
    materialize_due_schedules()
    requeue_expired_claims()
    claim_jobs(worker_id, available_capacity)
    execute claimed jobs concurrently
    heartbeat active work and extend leases
\end{lstlisting}

\newpage

% PAGE 11
\section*{8. Automated Tests for Critical Functionality}
The test suite focuses on behavior that would be risky in a scheduler: duplicate execution, retry correctness, delayed scheduling, dependency gating, and dead-letter recovery.

\vspace{0.5cm}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Coverage Area} & \textbf{Critical behavior verified} \\
\midrule
Authentication & Password login succeeds and signed bearer tokens verify correctly. \\
Idempotent job creation & Duplicate job creation with the same idempotency key returns the original job. \\
Delayed scheduling & Delayed jobs are not claimed before run\_at becomes due. \\
Concurrent claims & Multiple workers polling at the same time do not claim the same jobs. \\
Retry path & A failed job is rescheduled and can complete on a later attempt. \\
Dead-letter recovery & Exhausted failures enter DLQ and can be manually retried. \\
Dependency gating & Dependent jobs remain blocked until parent jobs complete. \\
Recurring schedules & Due cron schedules materialize runnable jobs. \\
Executor registry & Registered handlers execute and emit job logs. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{Test command:}
\begin{lstlisting}[language=bash,numbers=none]
python -m unittest discover -s tests -v
\end{lstlisting}
\noindent Expected result: all nine tests pass.

\newpage

% PAGE 12
\section*{9. Deliverables Summary}
The project includes the requested deliverables as local source files and documentation artifacts. This report summarizes where each deliverable can be reviewed.

\vspace{0.5cm}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Required Deliverable} & \textbf{Where It Is Provided} \\
\midrule
Source code \& setup & README.md, pyproject.toml, scheduler/, web/static/, tests/ \\
Implementation instructions & Section 10 of this report \\
Architecture diagram & docs/architecture.md and Section 2 of this report \\
ER diagram & docs/er-diagram.md and Section 3 of this report \\
API documentation & docs/api.md, /openapi.json, and Sections 4-5 of this report \\
Design decisions document & docs/design-decisions.md and Section 6 of this report \\
Automated tests & tests/test\_scheduler.py and Section 8 of this report \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{Recommended Review Order}
\begin{itemize}
    \item Run the setup commands from README.md.
    \item Follow the implementation instructions in Section 10 for the end-to-end demo.
    \item Open the dashboard and create a probe job from the command center.
    \item Start a worker and watch the job complete.
    \item Inspect architecture and ER documentation.
    \item Run the automated tests.
\end{itemize}

\newpage

% PAGE 13
\section*{10. Implementation Instructions}
Use this section as the reviewer runbook for implementing, running, verifying, and extending the distributed job scheduler. The project is intentionally dependency-light: the application runtime uses Python's standard library and SQLite, so it can be started quickly on a clean machine.

\subsection*{10.1 Local Implementation Flow}
\begin{table}[h]
\centering
\begin{tabular}{clp{8cm}}
\toprule
\textbf{Step} & \textbf{Command or Action} & \textbf{Expected Result} \\
\midrule
1 & \texttt{python -m scheduler.cli init --db .\textbackslash{}scheduler.db --seed} & Creates SQLite schema and seeds admin user. \\
2 & \texttt{python -m scheduler.cli serve --db .\textbackslash{}scheduler.db --port 8080} & Starts REST API \& dashboard on localhost:8080. \\
3 & Sign in using admin credentials & Operations console loads stats and config. \\
4 & \texttt{python -m scheduler.cli worker --db .\textbackslash{}scheduler.db} & Starts worker polling daemon. \\
5 & Trigger a Probe job from the dashboard & Job explorer completes execution with logs. \\
6 & \texttt{python -m unittest discover -s tests -v} & Runs automated test suite. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{10.2 Runtime Process Model}
\noindent Run the API process and worker process separately:
\begin{lstlisting}[numbers=none]
# Terminal A
python -m scheduler.cli serve --db .\scheduler.db --host 127.0.0.1 --port 8080

# Terminal B
python -m scheduler.cli worker --db .\scheduler.db --name local-worker --concurrency 4
\end{lstlisting}

\subsection*{10.3 API-Based Smoke Test}
\begin{lstlisting}[numbers=none]
POST /api/auth/login
{ "email": "admin@example.com", "password": "ChangeMe123!" }

POST /api/queues/{queue_id}/jobs
Authorization: Bearer <token>
{
  "job_type": "echo",
  "payload": { "message": "hello recruiter" },
  "mode": "immediate",
  "idempotency_key": "demo-001"
}
\end{lstlisting}

\newpage

% PAGE 14
\subsection*{10.4 Adding a New Job Type}
New job behavior belongs in the executor registry, not in the scheduler state machine. This keeps the scheduler generic while allowing project-specific work handlers to be plugged in cleanly.
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Implementation Point} & \textbf{Instruction} \\
\midrule
Define handler & Create a Python function accepting payload dictionary, returning serializable dict. \\
Register handler & Register in scheduler/executors.py in the default registry. \\
Submit job & Submit job with matching job\_type. \\
Verify behavior & Watch worker execute the task and output logs to console. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{10.5 Reliability Features to Demonstrate}
\begin{table}[h]
\centering
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Feature} & \textbf{How to Demonstrate It} \\
\midrule
Idempotency & Submit twice with same idempotency key; API returns original job. \\
Delayed jobs & Create mode=delayed job; confirm worker doesn't claim before run\_at. \\
Retries & Create fail\_until job; watch attempts retry and log history. \\
DLQ & Let a job fail until exhausted; inspect DLQ and retry it. \\
Dependencies & Create child with parent dependency; watch it block until parent completes. \\
Lease recovery & End worker process mid-job; lease will expire and job is requeued. \\
Queue controls & Pause a queue to stop claims, resume it, and watch workers continue. \\
\bottomrule
\end{tabular}
\end{table}

\subsection*{10.6 Troubleshooting Checklist}
\begin{itemize}
    \item If dashboard won't load, verify server is running on port 8080.
    \item If jobs remain queued, verify a worker process is active and queue is not paused.
    \item If tests fail, run \texttt{init} to refresh the database state.
\end{itemize}

\newpage

% PAGE 15
\section*{11. Full Source Code - File by File}
The following sections embed every file from the project directory.

\subsection*{11.1 pyproject.toml}
\begin{table}[h]
\centering
\begin{tabular}{lr}
\toprule
\textbf{File} & \textbf{Lines} \\
\midrule
""" + file_rows_latex + r"""
\bottomrule
\end{tabular}
\end{table}
""" + code_sections_latex + r"""

\end{document}
"""

    with open("main.tex", "w", encoding="utf-8") as f:
        f.write(latex_content)
    print("Successfully compiled main.tex with all source code embedded!")

if __name__ == "__main__":
    build_latex_file()
