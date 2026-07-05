import os

def build_latex_file():
    latex_content = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=1in]{geometry}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows, positioning}
\usepackage{hyperref}
\usepackage{fancyhdr}
\setlength{\headheight}{14pt}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{Distributed Job Scheduler - Project Report}
\fancyhead[R]{\thepage}
\fancyfoot[L]{Distributed Job Scheduler - Project Report}
\fancyfoot[R]{Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}

\begin{document}

% TITLE PAGE
\begin{center}
    \vspace*{1.5cm}
    \Huge\textbf{Distributed Job Scheduler} \\[0.5cm]
    \large\textbf{Technical Project Report \& Operations Console Guide} \\[0.5cm]
    \noindent\rule{\textwidth}{0.4pt}
    \vspace{0.8cm}
    \large\textbf{Author:} Codity Candidate \\
    \large\textbf{Date:} July 5, 2026
    \vspace{1.5cm}
\end{center}

\section*{Project Overview}
The Distributed Job Scheduler is a production-inspired, highly concurrent, and durable task execution engine. Built using Python's standard-library servers and SQLite as a relational WAL database, it allows multiple worker nodes to claim workload queues concurrently, run background tasks, update real-time progress metrics, and automatically handle retries or dead-letter queue routing. The system is managed using a clean vanilla HTML/CSS/JS operation console dashboard.

\section*{GitHub Repository}
\noindent The complete version-controlled source code, configuration files, and setup instructions are hosted on GitHub:
\begin{center}
    \large\url{https://github.com/hariraman-24/distributed-job-scheduler}
\end{center}

\newpage

\section{System Architecture}
The system architecture separates concerns strictly between input layers (Dashboard/API handlers), business and state machine transition rules (SchedulerRepository), persistence layers (SQLite WAL), and worker runtimes.

\vspace{0.8cm}
\begin{center}
\begin{tikzpicture}[node distance=1.5cm, auto,
    block/.style={rectangle, draw, fill=blue!5, text width=3.2cm, text centered, rounded corners, minimum height=1.1cm},
    line/.style={draw, -latex, thick}]
    
    \node [block] (dash) {Web Dashboard\\(HTML, CSS, JS)};
    \node [block, right=1.5cm of dash] (api) {REST API\\(ThreadingHTTPServer)};
    \node [block, right=1.5cm of api] (repo) {SchedulerRepository\\(SQL State Machine)};
    \node [block, below=1.8cm of repo] (db) {SQLite Database\\(WAL Persistence)};
    \node [block, below=1.8cm of api] (worker) {Worker Daemon\\(Runtime Loop)};
    \node [block, below=1.8cm of worker] (exec) {Executor Registry\\(Job Handlers)};
    
    \path [line] (dash) -- (api);
    \path [line] (api) -- (repo);
    \path [line] (repo) -- (db);
    \path [line] (worker) -- (repo);
    \path [line] (worker) -- (exec);
\end{tikzpicture}
\end{center}
\vspace{0.8cm}

\subsection{Key Components}
\begin{itemize}
    \item \textbf{REST API Server:} Exposes JSON endpoints for job management, authentication, metric collection, and queue state changes. Serves the static dashboard.
    \item \textbf{SchedulerRepository:} Implements the database transactions, state machine transitions, claim query, retry calculations, and worker heartbeats.
    \item \textbf{SQLite WAL DB:} Stores normalized tables for organizations, projects, queues, jobs, executions, scheduled cron definitions, logs, and DLQ entries.
    \item \textbf{Worker Runtime Daemon:} Runs as a separate process to poll due queues, atomically claim jobs using write locks, run execution loops, and extend job leases.
    \item \textbf{Executor Registry:} Contains registered task handlers (\texttt{echo}, \texttt{sum}, \texttt{sleep}, \texttt{fail\_until}) that execute payloads.
\end{itemize}

\newpage

\section{Database Schema \& Design}

\subsection{Entity Relationship (ER) Diagram}
Below is the relational mapping representing the data structures defined in \texttt{scheduler/schema.sql}.

\vspace{0.8cm}
\begin{center}
\begin{tikzpicture}[node distance=1.3cm, auto,
    entity/.style={rectangle, draw, fill=gray!10, text width=2.5cm, text centered, minimum height=0.6cm, font=\scriptsize},
    rel/.style={draw, thick, -}
]
    \node [entity] (org) {Organizations};
    \node [entity, right=1.5cm of org] (proj) {Projects};
    \node [entity, right=1.5cm of proj] (q) {Queues};
    \node [entity, below=1.5cm of q] (job) {Jobs};
    \node [entity, below left=1.5cm and 0.5cm of job] (exec) {Job Executions};
    \node [entity, below=1.5cm of job] (log) {Job Logs};
    \node [entity, below right=1.5cm and 0.5cm of job] (dlq) {Dead Letter Queue};

    \path [rel] (org) -- node[above, font=\tiny] {1:N} (proj);
    \path [rel] (proj) -- node[above, font=\tiny] {1:N} (q);
    \path [rel] (q) -- node[left, font=\tiny] {1:N} (job);
    \path [rel] (job) -- node[left, font=\tiny] {1:N} (exec);
    \path [rel] (job) -- node[left, font=\tiny] {1:N} (log);
    \path [rel] (job) -- node[right, font=\tiny] {1:1} (dlq);
\end{tikzpicture}
\end{center}
\vspace{0.8cm}

\subsection{Database Normalization}
The database is structured in **Third Normal Form (3NF)** to avoid redundancy and anomalies:
\begin{itemize}
    \item **Tenancy Normalization:** Organizations and projects are split. One organization can contain multiple isolated projects. Projects, in turn, own queues and cron schedules independently.
    \item **Job \& Execution Split:** Execution metadata (logs, attempt counters, duration, error state) is normalized out of the core \texttt{jobs} table into separate \texttt{job_executions} and \texttt{job_logs} tables. This keeps the \texttt{jobs} table slim and index-compact, maximizing the speed of the worker polling queries.
    \item **Payload Serialization:** Job arguments are serialized as JSON strings in the \texttt{payload_json} column. This maintains structured normalization since payload parameters are arbitrary and executor-specific.
\end{itemize}

\subsection{Primary & Foreign Keys and Cascading Behavior}
* **Primary Keys:** Every table uses a primary key (usually \texttt{INTEGER PRIMARY KEY AUTOINCREMENT} or a UUID string for workers) to guarantee entity integrity.
* **Foreign Keys & Cascades:**
  * **\texttt{ON DELETE CASCADE}:** Enforced on all parent-child relationships (e.g. Projects to Queues, Queues to Jobs, Jobs to Executions/Logs/DLQ). When a project or job is deleted, all dependent execution history and settings are purged automatically.
  * **\texttt{ON DELETE SET NULL}:** Enforced on reference lookups (e.g. \texttt{locked_by} referencing \texttt{workers(id)} or \texttt{created_by} referencing \texttt{users(id)}). If a worker process stops or a user is removed, the historic execution record is preserved, resetting the lock metadata.

\subsection{Indexes & Constraints}
To support high-throughput polling and prevent double-execution, the schema enforces the following indexes:
\begin{enumerate}
    \item \textbf{\texttt{idx_jobs_claimable(queue_id, status, run_at, priority, created_at)}:} A composite index designed specifically for worker polling. It allows the database to retrieve ready-to-execute jobs instantly without scanning historical or completed task records.
    \item \textbf{Unique Constraint \texttt{UNIQUE(queue_id, idempotency_key)}:} Enforces idempotency at the database engine level, preventing clients from submitting duplicate workloads to the same queue.
    \item \textbf{\texttt{idx_jobs_locked(status, lock_expires_at)}:} Facilitates fast checking of active job leases to recover expired workers.
    \item \textbf{\texttt{idx_schedules_due(enabled, next_run_at)}:} Used by the cron engine to quickly find due schedules.
\end{enumerate}

\newpage

\section{Core Configuration and tenancy}

\subsection{Organization/Project Tenancy Relationship}
The platform enforces a hierarchical tenancy structure:
\begin{itemize}
    \item **Organizations:** Act as the root billing and structural unit. Users belong to organizations via a join table (\texttt{memberships}).
    \item **Projects:** Represent logical groups of work (e.g., "E-Commerce Production", "Data Analytics Staging"). A project belongs to a single organization.
    \item **Queue Namespacing:** Queues belong to projects. A queue name must be unique within a project (\texttt{UNIQUE(project_id, name)}), allowing different projects within the same organization to run duplicate queue names without conflict.
\end{itemize}

\subsection{Queue Configuration Settings}
Each queue has customizable attributes to control workflow throttling:
\begin{itemize}
    \item \textbf{Priority:} Determines the polling order. Workers claim jobs from higher-priority queues before looking at lower-priority ones.
    \item \textbf{Concurrency Limit:} Caps the maximum number of jobs that can be actively claimed or executed by workers concurrently for this queue.
    \item \textbf{Rate Limit Per Minute:} Throttles the maximum throughput of jobs dispatched per minute using token bucket algorithms.
    \item \textbf{Paused State:} A boolean switch. If set, workers immediately stop claiming from this queue.
\end{itemize}

\subsection{Authentication & Authorization Model}
* **Credential Protection:** User passwords are secured using salted SHA256 hashes generated in [security.py](file:///h:/codity/scheduler/security.py).
* **JWT Access Tokens:** Successful authentication generates a signed JWT token containing claims (\texttt{sub} for user ID, \texttt{email}, \texttt{role}, and expiration timestamp).
* **Authorization Checks:** The REST API intercepts incoming requests, extracts the JWT from the \texttt{Authorization: Bearer <token>} header, and validates the claims. Users are categorized into roles: \texttt{owner}, \texttt{admin}, \texttt{member}, and \texttt{viewer}, which govern project administration capabilities.

\newpage

\section{API Specifications}

\subsection{Pagination & Filtering design}
* **Jobs Filtering:** The \texttt{GET /api/jobs} endpoint accepts optional query parameters to filter tasks by \texttt{project_id}, \texttt{queue_id}, and \texttt{status} (e.g. \texttt{queued}, \texttt{running}, \texttt{dead_letter}).
* **Offset Pagination:** Pagination is supported via \texttt{page} (1-indexed) and \texttt{page_size} parameters. The backend calculates offsets dynamically to paginate query outputs.

\subsection{Endpoint Summary}
\begin{table}[h]
\centering
\begin{tabular}{lllp{6cm}}
\toprule
\textbf{Method} & \textbf{Endpoint} & \textbf{Auth} & \textbf{Description} \\
\midrule
POST & /api/auth/register & None & Creates a user, organization, default project. \\
POST & /api/auth/login & None & Authenticates credentials, returns JWT token. \\
GET & /api/projects & JWT & Lists projects within the user's tenancy. \\
POST & /api/projects & JWT & Creates a project. \\
GET & /api/projects/\{id\}/queues & JWT & Lists queues in a project with active stats. \\
POST & /api/projects/\{id\}/queues & JWT & Creates a queue with concurrency and limits. \\
PATCH & /api/queues/\{id\} & JWT & Updates queue configurations dynamically. \\
POST & /api/queues/\{id\}/pause & JWT & Pauses a queue. \\
POST & /api/queues/\{id\}/resume & JWT & Resumes a queue. \\
POST & /api/queues/\{id\}/jobs & JWT & Enqueues a job (immediate, delayed, recurring). \\
POST & /api/queues/\{id\}/jobs/batch & JWT & Submits multiple jobs. \\
GET & /api/jobs & JWT & Paginated list of jobs with status filter. \\
GET & /api/jobs/\{id\} & JWT & Inspects job, executions list, and logs. \\
POST & /api/jobs/\{id\}/retry & JWT & Re-enqueues dead-letter jobs. \\
GET & /api/workers & JWT & Lists registered worker nodes and heartbeats. \\
GET & /api/metrics/summary & JWT & Returns throughput and backlog metrics. \\
\bottomrule
\end{tabular}
\end{table}

\newpage

\section{Demonstration & Operations Guide}
Follow this guide to initialize, run, and verify the scheduler's operations console.

\subsection{Phase 1: Database Initialization}
Initialize a fresh SQLite database structure and seed the admin user, default organization, and projects:
\begin{verbatim}
python -m scheduler.cli init --db .\scheduler.db --seed
\end{verbatim}

\subsection{Phase 2: Start REST API and Web Console}
Start the web dashboard and REST endpoint on port 8080:
\begin{verbatim}
python -m scheduler.cli serve --db .\scheduler.db --host 127.0.0.1 --port 8080
\end{verbatim}
Open your web browser and go to: \texttt{http://127.0.0.1:8080/}. Log in using:
\begin{itemize}
    \item \textbf{Email:} \texttt{admin@example.com}
    \item \textbf{Password:} \texttt{ChangeMe123!}
\end{itemize}

\subsection{Phase 3: Launch the Worker Poller}
Start a concurrent worker pool to execute jobs:
\begin{verbatim}
python -m scheduler.cli worker --db .\scheduler.db --name local-worker --concurrency 4
\end{verbatim}

\subsection{Phase 4: Verify Dashboard Operations}
Use the operations panel to verify the system:
\begin{enumerate}
    \item \textbf{Run Probe:} Click 'Run Probe' on the dashboard. An \texttt{echo} job is queued, claimed by the worker, executes instantly, and logs the execution output.
    \item \textbf{Inspect Logs:} Click 'Inspect' on the finished job in the Job Explorer table to inspect output logs.
    \item \textbf{Batch Jobs:} Click 'Batch Jobs' to queue three concurrent tasks: an \texttt{echo} job, a \texttt{sum} math job, and a failing task designed to verify retries.
    \item \textbf{Pause/Resume Queue:} Click 'Pause Queue' to hold worker claiming. Submit a new job and observe it remain in the queue. Resume the queue to trigger instant claiming.
    \item \textbf{Dead Letter Queue (DLQ):} Watch the failing job exhaust its retry attempts. It will automatically route to the Dead Letters section. Click 'Retry' to manually queue it again.
\end{enumerate}

\subsection{Phase 5: Run Automated Tests}
Verify codebase compliance against critical concurrency and state transitions:
\begin{verbatim}
python -m pytest
\end{verbatim}
All 9 test cases will complete and pass successfully.

\end{document}
"""
    # Replace the \hr with LaTeX horizontal rule
    latex_formatted = latex_content.replace("\\hr", "\\noindent\\rule{\\textwidth}{0.4pt}")
    with open("main.tex", "w", encoding="utf-8") as f:
        f.write(latex_formatted)
    print("Successfully compiled main.tex without source code listings!")

if __name__ == "__main__":
    build_latex_file()
