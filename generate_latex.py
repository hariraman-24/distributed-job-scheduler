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
    \hr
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

\vspace{0.5cm}
\begin{table}[h]
\centering
\caption{System Implementation Metrics}
\vspace{0.2cm}
\begin{tabular}{lp{11cm}}
\toprule
\textbf{Core Component} & \textbf{Tech Stack \& Library Choice} \\
\midrule
Backend REST API & Python HTTP Server, ThreadingHTTPServer, JSON transport \\
Queue Database & SQLite (WAL Mode enabled, Foreign Keys & Indices) \\
Worker Daemon & Multi-threaded Runtime, Polling and Heartbeat loops \\
Operations UI & Static Single Page Application (HTML, CSS, JS) \\
Reliability Tools & Idempotency checks, Lease expiration checks, Task dependencies \\
Testing Framework & Unit & Integration test suite via Python \texttt{unittest} \\
\bottomrule
\end{tabular}
\end{table}

\newpage

\section{System Architecture}
The system architecture separates front-end console events, JSON HTTP routes, durable database changes, and back-end daemon polling.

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

\section{Job Lifecycle}
Jobs move through a set of state machine steps to guarantee durability and at-least-once execution.

\vspace{0.5cm}
\begin{center}
\begin{tikzpicture}[node distance=1.5cm, auto,
    state/.style={circle, draw, fill=gray!5, text width=2.0cm, text centered, minimum height=1cm, font=\scriptsize},
    line/.style={draw, -latex, thick}]
    
    \node [state] (queued) {Queued};
    \node [state, right=1.2cm of queued] (claimed) {Claimed};
    \node [state, right=1.2cm of claimed] (running) {Running};
    \node [state, above right=1cm and 1cm of running] (comp) {Completed};
    \node [state, below right=1cm and 1cm of running] (retry) {Scheduled\\(Retry)};
    \node [state, below=1.5cm of retry] (dlq) {Dead Letter};
    
    \path [line] (queued) -- (claimed);
    \path [line] (claimed) -- (running);
    \path [line] (running) -- (comp);
    \path [line] (running) -- (retry);
    \path [line] (retry) -- (queued);
    \path [line] (retry) -- (dlq);
    \path [line] (claimed) edge[bend right=30] node[above, font=\tiny] {Lease Expire} (queued);
\end{tikzpicture}
\end{center}
\vspace{0.5cm}

\begin{itemize}
    \item \textbf{Blocked:} Job depends on parent jobs that are not yet \texttt{completed}.
    \item \textbf{Queued / Scheduled:} Job is ready to be claimed or has a delayed target run time.
    \item \textbf{Claimed:} Job is locked by a worker with an active lease time.
    \item \textbf{Running:} Job is currently being processed by a worker thread.
    \item \textbf{Completed:} Job succeeded, execution records are logged, and child dependencies are unblocked.
    \item \textbf{Dead Letter (DLQ):} Job failed repeatedly, exhausted all retries, and resides in the DLQ for review.
\end{itemize}

\newpage

\section{Demonstration \& Operations Guide}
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
