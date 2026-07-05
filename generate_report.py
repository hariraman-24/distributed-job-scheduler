import os
import sys
import html
from pathlib import Path

# Files list matching Page 15 index
REPORT_FILES = [
    ("pyproject.toml", "pyproject.toml"),
    ("scheduler/__init__.py", "scheduler/__init__.py"),
    ("scheduler/api.py", "scheduler/api.py"),
    ("scheduler/cli.py", "scheduler/cli.py"),
    ("scheduler/cron.py", "scheduler/cron.py"),
    ("scheduler/db.py", "scheduler/db.py"),
    ("scheduler/errors.py", "scheduler/errors.py"),
    ("scheduler/executors.py", "scheduler/executors.py"),
    ("scheduler/repository.py", "scheduler/repository.py"),
    ("scheduler/retry.py", "scheduler/retry.py"),
    ("scheduler/schema.sql", "scheduler/schema.sql"),
    ("scheduler/security.py", "scheduler/security.py"),
    ("scheduler/seed.py", "scheduler/seed.py"),
    ("scheduler/timeutils.py", "scheduler/timeutils.py"),
    ("scheduler/worker.py", "scheduler/worker.py"),
    ("web/static/index.html", "web/static/index.html"),
    ("web/static/styles.css", "web/static/styles.css"),
    ("web/static/app.js", "web/static/app.js"),
    ("tests/test_scheduler.py", "tests/test_scheduler.py"),
]

def load_file_content(path):
    p = Path(path)
    if not p.exists():
        return ""
    lines = p.read_text(encoding="utf-8").splitlines()
    formatted = []
    for i, line in enumerate(lines, 1):
        formatted.append(f"{i:04d} | {html.escape(line)}")
    return "\n".join(formatted), len(lines)

def build_report_html():
    file_table_rows = []
    code_sections = []
    
    # Process each code file
    for idx, (display_name, file_path) in enumerate(REPORT_FILES, 1):
        content, line_count = load_file_content(file_path)
        file_table_rows.append(f"<tr><td>{display_name}</td><td>{line_count}</td></tr>")
        
        code_sections.append(f"""
        <div class="page-break"></div>
        <div class="page">
            <header class="page-header">
                <span>Distributed Job Scheduler - Project Report</span>
                <span>Page {15 + idx}</span>
            </header>
            <h2 class="section-title">11.{idx} {display_name}</h2>
            <p class="subtitle">{line_count} source lines</p>
            <pre class="code-block"><code>{content}</code></pre>
            <footer class="page-footer">
                <span>Distributed Job Scheduler - Project Report</span>
                <span>Page {15 + idx}</span>
            </footer>
        </div>
        """)
        
    file_rows_html = "\n".join(file_table_rows)
    code_sections_html = "\n".join(code_sections)
    
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Distributed Job Scheduler - Project Report</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&family=JetBrains+Mono&display=swap');
        
        * {{
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            color: #333333;
            line-height: 1.5;
            margin: 0;
            padding: 0;
            background-color: #f5f5f7;
        }}
        .page {{
            background: white;
            width: 210mm;
            height: 297mm;
            margin: 20px auto;
            padding: 20mm 20mm 20mm 20mm;
            position: relative;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            display: flex;
            flex-direction: column;
        }}
        .page-header {{
            display: flex;
            justify-content: space-between;
            font-size: 10px;
            color: #888888;
            border-bottom: 1px solid #e1e1e3;
            padding-bottom: 8px;
            margin-bottom: 25px;
        }}
        .page-footer {{
            position: absolute;
            bottom: 20mm;
            left: 20mm;
            right: 20mm;
            display: flex;
            justify-content: space-between;
            font-size: 10px;
            color: #888888;
            border-top: 1px solid #e1e1e3;
            padding-top: 8px;
        }}
        h1 {{
            font-size: 40px;
            font-weight: 900;
            color: #111111;
            margin-top: 40px;
            margin-bottom: 15px;
        }}
        h2 {{
            font-size: 26px;
            font-weight: 800;
            color: #111111;
            margin-top: 0;
            margin-bottom: 15px;
        }}
        h3 {{
            font-size: 18px;
            font-weight: 700;
            color: #222222;
            margin-top: 25px;
            margin-bottom: 10px;
        }}
        p {{
            font-size: 13.5px;
            color: #555555;
            margin-top: 0;
            margin-bottom: 20px;
        }}
        .lead {{
            font-size: 15px;
            color: #444444;
        }}
        .subtitle {{
            font-size: 12px;
            color: #888888;
            margin-top: -10px;
            margin-bottom: 15px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            margin-bottom: 20px;
            font-size: 13px;
        }}
        th, td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid #e1e1e3;
        }}
        th {{
            background-color: #f5f5f7;
            font-weight: 600;
            color: #333333;
        }}
        .code-block {{
            background-color: #fafafa;
            border: 1px solid #e1e1e3;
            border-radius: 4px;
            padding: 12px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 10px;
            overflow-x: auto;
            white-space: pre-wrap;
            margin: 0;
            flex-grow: 1;
            max-height: 215mm;
        }}
        .diagram-container {{
            border: 1px solid #e1e1e3;
            border-radius: 6px;
            padding: 15px;
            background-color: #fafafa;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 20px;
        }}
        .lifecycle-box {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            background-color: #fafafa;
            border-left: 3px solid #00e5ff;
            padding: 12px;
            margin-left: 20px;
            margin-bottom: 20px;
        }}
        
        /* Print Styles */
        @media print {{
            body {{
                background-color: transparent;
            }}
            .page {{
                margin: 0;
                box-shadow: none;
                page-break-after: always;
            }}
            .page-break {{
                display: block;
                page-break-before: always;
            }}
        }}
    </style>
</head>
<body>

    <!-- PAGE 1 -->
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 1</span>
        </header>
        <h1>Distributed Job Scheduler</h1>
        <p class="lead">Project report for a production-inspired distributed job scheduling platform. This document describes the submitted source code, setup process, architecture, database model, REST APIs, design trade-offs, and automated tests.</p>
        
        <h2>Project Summary</h2>
        <p>The system is a durable asynchronous job scheduler that accepts immediate, delayed, scheduled, recurring, and batch jobs. It persists job state in a relational schema, lets workers atomically claim work, records execution history and logs, retries failed jobs according to queue policy, and moves exhausted failures into a dead-letter queue. The web dashboard provides queue health, worker status, job inspection, log review, quick job creation, queue pause/resume, and recovery actions.</p>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 25%;">Area</th>
                    <th>Implementation</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Backend</strong></td>
                    <td>Python standard library HTTP server, repository state machine, signed bearer tokens, SQLite persistence.</td>
                </tr>
                <tr>
                    <td><strong>Worker Runtime</strong></td>
                    <td>Concurrent worker loop with polling, atomic claims, execution leases, heartbeats, graceful shutdown, and pluggable handlers.</td>
                </tr>
                <tr>
                    <td><strong>Frontend</strong></td>
                    <td>Responsive dark operations dashboard served by the backend using static HTML, CSS, and JavaScript.</td>
                </tr>
                <tr>
                    <td><strong>Reliability</strong></td>
                    <td>Idempotency keys, retry policies, dead-letter queue, job dependencies, timestamps, logs, metrics, and expired lease recovery.</td>
                </tr>
                <tr>
                    <td><strong>Testing</strong></td>
                    <td>Unit tests cover authentication, idempotency, scheduling, dependencies, concurrent claims, retry, DLQ, cron, and executor behavior.</td>
                </tr>
            </tbody>
        </table>
        
        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 1</span>
        </footer>
    </div>

    <!-- PAGE 2 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 2</span>
        </header>
        <h2>1. Source Code With Setup Instructions</h2>
        <p>The source code is organized so that the scheduler can be reviewed, run, and tested without installing external project dependencies. Python standard-library services are used for the runtime, while SQLite provides durable relational storage. The dashboard is shipped as static assets under web/static.</p>
        
        <h3>1.1 Source Code Structure</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 30%;">Path</th>
                    <th>Purpose</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>scheduler/api.py</td>
                    <td>REST API server, route definitions, authentication checks, JSON response handling, static dashboard serving.</td>
                </tr>
                <tr>
                    <td>scheduler/repository.py</td>
                    <td>Core scheduling state machine: project, queue, job, worker, claim, retry, schedule, log, and DLQ operations.</td>
                </tr>
                <tr>
                    <td>scheduler/schema.sql</td>
                    <td>Relational schema, constraints, foreign keys, indexes, queue configuration, jobs, executions, logs, schedules, workers.</td>
                </tr>
                <tr>
                    <td>scheduler/worker.py</td>
                    <td>Concurrent worker runtime, polling loop, heartbeat loop, job execution, graceful shutdown.</td>
                </tr>
                <tr>
                    <td>scheduler/executors.py</td>
                    <td>Pluggable job handler registry with default handlers such as echo, sleep, sum, http_request, fail, fail_until.</td>
                </tr>
                <tr>
                    <td>scheduler/security.py</td>
                    <td>Password hashing and signed bearer token creation/verification.</td>
                </tr>
                <tr>
                    <td>scheduler/cli.py</td>
                    <td>Command-line entry points for init, seed, serve, worker, and scheduler tick.</td>
                </tr>
                <tr>
                    <td>web/static/</td>
                    <td>Dashboard HTML, CSS, and JavaScript.</td>
                </tr>
                <tr>
                    <td>docs/</td>
                    <td>Architecture, ER, API documentation, and design decisions.</td>
                </tr>
                <tr>
                    <td>tests/test_scheduler.py</td>
                    <td>Automated tests for critical behavior.</td>
                </tr>
            </tbody>
        </table>
        
        <h3>1.2 Setup Instructions</h3>
        <pre class="code-block" style="flex-grow:0; max-height:100px; padding:8px; margin-bottom:10px;"><code>python -m scheduler.cli init --db .\\scheduler.db --seed
python -m scheduler.cli serve --db .\\scheduler.db --host 127.0.0.1 --port 8080</code></pre>
        <p style="margin-bottom:10px;">Open http://127.0.0.1:8080 and sign in with the seeded credentials:</p>
        <table style="margin-top:0; margin-bottom:15px;">
            <thead>
                <tr>
                    <th>Email</th>
                    <th>Password</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>admin@example.com</td>
                    <td>ChangeMe123!</td>
                </tr>
            </tbody>
        </table>
        <p style="margin-bottom:5px;">Start a worker in another terminal:</p>
        <pre class="code-block" style="flex-grow:0; max-height:40px; padding:6px; margin-bottom:10px;"><code>python -m scheduler.cli worker --db .\\scheduler.db --name local-worker --concurrency 4</code></pre>
        <p style="margin-bottom:5px;">Run the automated test suite:</p>
        <pre class="code-block" style="flex-grow:0; max-height:40px; padding:6px; margin-bottom:10px;"><code>python -m unittest discover -s tests -v</code></pre>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 2</span>
        </footer>
    </div>

    <!-- PAGE 3 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 3</span>
        </header>
        <h2>2. Architecture Diagram</h2>
        <p>The architecture separates transport, domain state transitions, persistence, and execution. API handlers and worker threads both go through SchedulerRepository, which centralizes validation and lifecycle rules. This prevents API-specific or worker-specific mutations from drifting apart.</p>
        
        <div class="diagram-container">
            <svg width="600" height="280" viewBox="0 0 600 280">
                <!-- Dashboard -->
                <rect x="20" y="30" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="90" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Dashboard</text>
                
                <!-- REST API -->
                <rect x="210" y="30" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="280" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">REST API</text>
                
                <!-- Repository -->
                <rect x="400" y="30" width="160" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="480" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">SchedulerRepository</text>
                
                <!-- Workers -->
                <rect x="110" y="140" width="120" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="170" y="170" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Worker A</text>
                
                <rect x="260" y="140" width="120" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="320" y="170" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Worker B</text>
                
                <!-- SQLite WAL -->
                <rect x="410" y="130" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="480" y="160" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">SQLite WAL</text>
                
                <!-- Executors -->
                <rect x="110" y="215" width="270" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="245" y="240" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Executors</text>
                
                <!-- Connectors -->
                <path d="M 160 55 L 210 55" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 350 55 L 400 55" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 480 80 L 480 130" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 230 165 L 410 70" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 380 165 L 410 75" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 170 190 L 170 215" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 320 190 L 320 215" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                
                <!-- Markers -->
                <defs>
                    <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#333333" />
                    </marker>
                </defs>
            </svg>
        </div>
        
        <h3>2.1 Runtime Components</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 25%;">Component</th>
                    <th>Responsibility</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Dashboard</strong></td>
                    <td>Displays queue health, worker status, job explorer, logs, metrics, command center, and recovery actions.</td>
                </tr>
                <tr>
                    <td><strong>REST API</strong></td>
                    <td>Accepts authenticated requests for projects, queues, jobs, schedules, workers, metrics, and DLQ recovery.</td>
                </tr>
                <tr>
                    <td><strong>SchedulerRepository</strong></td>
                    <td>Owns the state machine: queue creation, job submission, atomic claims, execution completion/failure, retries, schedules, and logs.</td>
                </tr>
                <tr>
                    <td><strong>SQLite WAL database</strong></td>
                    <td>Persists normalized state with foreign keys, indexes, retry history, worker heartbeats, and dead-letter entries.</td>
                </tr>
                <tr>
                    <td><strong>Workers</strong></td>
                    <td>Poll queues, claim due jobs, execute handlers concurrently, heartbeat active work, and gracefully drain on shutdown.</td>
                </tr>
                <tr>
                    <td><strong>ExecutorRegistry</strong></td>
                    <td>Maps job_type to Python handlers so additional job behavior can be added without changing the scheduling core.</td>
                </tr>
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 3</span>
        </footer>
    </div>

    <!-- PAGE 4 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 4</span>
        </header>
        <h2>2.2 Job Lifecycle</h2>
        <p>Jobs enter as queued, scheduled, or blocked. Workers claim due jobs atomically, mark them running when execution starts, and then complete or fail them. Failures either schedule another attempt or move the job to dead_letter when attempts are exhausted. Expired worker leases are returned to queued so work is not permanently lost.</p>
        
        <div class="lifecycle-box">
            queued / scheduled / blocked<br>
            &nbsp;-&gt; claimed by worker with lock_expires_at<br>
            &nbsp;-&gt; running when execution starts<br>
            &nbsp;-&gt; completed on success<br>
            &nbsp;-&gt; scheduled on retryable failure<br>
            &nbsp;-&gt; dead_letter when retry attempts are exhausted<br>
            &nbsp;-&gt; queued again when a claim or heartbeat lease expires
        </div>
        
        <h2>2.3 Reliability Mechanics</h2>
        <table>
            <thead>
                <tr>
                    <th style="width: 30%;">Mechanism</th>
                    <th>Why it matters</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Atomic claim transaction</strong></td>
                    <td>Workers claim due jobs in a single repository transaction so concurrent pollers do not duplicate work.</td>
                </tr>
                <tr>
                    <td><strong>Execution lease</strong></td>
                    <td>Each claim has lock_expires_at; expired claims can be safely requeued if a worker stops heartbeating.</td>
                </tr>
                <tr>
                    <td><strong>Idempotency key</strong></td>
                    <td>Client retries for job creation return the original job instead of creating duplicates.</td>
                </tr>
                <tr>
                    <td><strong>Retry policy</strong></td>
                    <td>Queues control max attempts, backoff strategy, and DLQ routing.</td>
                </tr>
                <tr>
                    <td><strong>Queue controls</strong></td>
                    <td>Priority, pause/resume, concurrency limit, rate limit, and shard metadata are modeled at the queue boundary.</td>
                </tr>
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 4</span>
        </footer>
    </div>

    <!-- PAGE 5 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 5</span>
        </header>
        <h2>3. ER Diagram</h2>
        <p>The database uses a normalized relational model. Organizations own projects; projects own queues and retry policies; queues contain jobs and recurring schedules; jobs produce executions, logs, retry history, dependencies, and dead-letter records.</p>
        
        <div class="diagram-container" style="height: 380px;">
            <svg width="600" height="340" viewBox="0 0 600 340">
                <!-- Row 1: Users, Orgs, Projects -->
                <rect x="30" y="20" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="80" y="45" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Users</text>
                
                <rect x="180" y="20" width="120" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="240" y="45" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Organizations</text>
                
                <rect x="360" y="20" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="410" y="45" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Projects</text>
                
                <!-- Row 2: Queues, Retry policies -->
                <rect x="360" y="100" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="410" y="125" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Queues</text>
                
                <rect x="480" y="100" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="530" y="125" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Retry Policies</text>
                
                <!-- Row 3: Jobs, Scheduled jobs -->
                <rect x="360" y="180" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="410" y="205" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Jobs</text>
                
                <rect x="480" y="180" width="110" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="535" y="205" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Scheduled Jobs</text>
                
                <!-- Row 4: Workers, Executions, Logs, Retry history -->
                <rect x="30" y="260" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="80" y="285" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Workers</text>
                
                <rect x="170" y="260" width="110" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="225" y="285" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Executions</text>
                
                <rect x="300" y="260" width="90" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="345" y="285" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Logs</text>
                
                <rect x="410" y="260" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="460" y="285" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Retry History</text>
                
                <rect x="480" y="20" width="100" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="530" y="45" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Dead Letter</text>
                
                <!-- Lines -->
                <line x1="130" y1="40" x2="180" y2="40" stroke="#888888" stroke-width="1.2"/>
                <line x1="300" y1="40" x2="360" y2="40" stroke="#888888" stroke-width="1.2"/>
                <line x1="410" y1="60" x2="410" y2="100" stroke="#888888" stroke-width="1.2"/>
                <line x1="410" y1="140" x2="410" y2="180" stroke="#888888" stroke-width="1.2"/>
                <line x1="430" y1="60" x2="530" y2="100" stroke="#888888" stroke-width="1.2"/>
                <line x1="460" y1="120" x2="480" y2="120" stroke="#888888" stroke-width="1.2"/>
                <line x1="460" y1="200" x2="480" y2="200" stroke="#888888" stroke-width="1.2"/>
                
                <line x1="130" y1="280" x2="170" y2="280" stroke="#888888" stroke-width="1.2"/>
                <line x1="225" y1="260" x2="370" y2="220" stroke="#888888" stroke-width="1.2"/>
                <line x1="345" y1="260" x2="400" y2="220" stroke="#888888" stroke-width="1.2"/>
                <line x1="450" y1="260" x2="420" y2="220" stroke="#888888" stroke-width="1.2"/>
                <line x1="530" y1="180" x2="530" y2="60" stroke="#888888" stroke-width="1.2"/>
            </svg>
        </div>
        
        <h3>3.1 Relationship Summary</h3>
        <table>
            <thead>
                <tr>
                    <th>Parent</th>
                    <th>Relationship</th>
                    <th>Child</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>organizations</td>
                    <td>own</td>
                    <td>projects</td>
                </tr>
                <tr>
                    <td>projects</td>
                    <td>own</td>
                    <td>queues and retry_policies</td>
                </tr>
                <tr>
                    <td>queues</td>
                    <td>contain</td>
                    <td>jobs and scheduled_jobs</td>
                </tr>
                <tr>
                    <td>jobs</td>
                    <td>produce</td>
                    <td>executions, logs, retry_history, and dead_letter records</td>
                </tr>
                <tr>
                    <td>jobs</td>
                    <td>can depend on</td>
                    <td>other jobs through job_dependencies</td>
                </tr>
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 5</span>
        </footer>
    </div>

    <!-- PAGE 6 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 6</span>
        </header>
        <h2>3.2 Key Tables</h2>
        <table>
            <thead>
                <tr>
                    <th style="width: 30%;">Table</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>users, organizations, memberships</td>
                    <td>Authentication identity, organization ownership, and role metadata.</td>
                </tr>
                <tr>
                    <td>projects</td>
                    <td>A project namespace that owns multiple queues and retry policies.</td>
                </tr>
                <tr>
                    <td>queues</td>
                    <td>Queue configuration including priority, concurrency limit, rate limit, pause flag, shard count, and retry policy.</td>
                </tr>
                <tr>
                    <td>jobs</td>
                    <td>Primary job record with status, payload, schedule time, attempts, idempotency key, lock owner, lock expiry, and result.</td>
                </tr>
                <tr>
                    <td>job_executions</td>
                    <td>Attempt-level execution record with worker, attempt number, status, heartbeat, duration, error, and result.</td>
                </tr>
                <tr>
                    <td>job_logs</td>
                    <td>Structured log stream tied to jobs and optional execution attempts.</td>
                </tr>
                <tr>
                    <td>retry_history</td>
                    <td>Audit trail for retry decisions, strategy, delay, next scheduled time, and reason.</td>
                </tr>
                <tr>
                    <td>scheduled_jobs</td>
                    <td>Recurring cron schedules that materialize jobs when due.</td>
                </tr>
                <tr>
                    <td>dead_letter_queue</td>
                    <td>Permanent failure records for jobs that exhausted retry policy.</td>
                </tr>
                <tr>
                    <td>workers, worker_heartbeats</td>
                    <td>Worker registration, liveness, capacity, and active job tracking.</td>
                </tr>
            </tbody>
        </table>
        
        <h2>3.3 Indexing and Constraints</h2>
        <p>The schema includes indexes for worker polling, dashboard filtering, expired lock recovery, schedule materialization, execution lookup, and log lookup. Foreign keys and cascades keep project-level cleanup consistent, while unique constraints protect duplicate queue names and idempotent job submission.</p>
        
        <pre class="code-block" style="flex-grow:0; max-height:180px; padding:15px; margin-bottom:20px;"><code>idx_jobs_claimable(queue_id, status, run_at, priority, created_at)
idx_jobs_project_status(project_id, status, updated_at)
idx_jobs_locked(status, lock_expires_at)
idx_schedules_due(enabled, next_run_at)
UNIQUE(queue_id, idempotency_key)</code></pre>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 6</span>
        </footer>
    </div>

    <!-- PAGE 7 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 7</span>
        </header>
        <h2>4. API Documentation</h2>
        <p>All API endpoints use JSON. Authenticated endpoints require an Authorization header containing a signed bearer token. Errors use a structured envelope with error.code and error.message so clients can handle failures predictably.</p>
        
        <h3>4.1 Authentication</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 15%;">Method</th>
                    <th style="width: 40%;">Endpoint</th>
                    <th>Purpose</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>POST</td>
                    <td>/api/auth/register</td>
                    <td>Create owner user, organization, default project, retry policy, and queue.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/auth/login</td>
                    <td>Exchange email and password for a bearer token.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/me</td>
                    <td>Return the authenticated user.</td>
                </tr>
            </tbody>
        </table>
        
        <h3>4.2 Projects and Queues</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 15%;">Method</th>
                    <th style="width: 40%;">Endpoint</th>
                    <th>Purpose</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>GET</td>
                    <td>/api/projects</td>
                    <td>List accessible projects.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/projects</td>
                    <td>Create a project with default retry policy and queue.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/projects/{project_id}/queues</td>
                    <td>List queues with configuration and computed stats.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/projects/{project_id}/queues</td>
                    <td>Create a queue with priority, concurrency, rate limit, and shard configuration.</td>
                </tr>
                <tr>
                    <td>PATCH</td>
                    <td>/api/queues/{queue_id}</td>
                    <td>Update queue configuration.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{queue_id}/pause</td>
                    <td>Pause worker claims for a queue.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{queue_id}/resume</td>
                    <td>Resume worker claims for a queue.</td>
                </tr>
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 7</span>
        </footer>
    </div>

    <!-- PAGE 8 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 8</span>
        </header>
        <h2>4.3 Jobs, Workers, Metrics</h2>
        <table>
            <thead>
                <tr>
                    <th style="width: 15%;">Method</th>
                    <th style="width: 40%;">Endpoint</th>
                    <th>Purpose</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{queue_id}/jobs</td>
                    <td>Create immediate, delayed, scheduled, or recurring jobs.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{queue_id}/jobs/batch</td>
                    <td>Create a batch of jobs with a shared batch_id.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/jobs</td>
                    <td>Filter and paginate jobs by project, queue, status, page, and page_size.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/jobs/{job_id}</td>
                    <td>Inspect job details, dependencies, executions, and logs.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/jobs/{job_id}/logs</td>
                    <td>Return job log stream.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/jobs/{job_id}/retry</td>
                    <td>Move a dead-letter job back to queued.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/workers</td>
                    <td>List worker status, capacity, active jobs, host, and heartbeat time.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/schedules</td>
                    <td>List recurring schedules and next run times.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/dead-letters</td>
                    <td>List jobs that exhausted retry attempts.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/metrics/summary</td>
                    <td>Return status counts, throughput, failure counts, workers online, and DLQ count.</td>
                </tr>
            </tbody>
        </table>
        
        <h2>5. API Payload Examples</h2>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <div>
                <p style="font-weight:600; margin-bottom:2px; font-size:11px;">Immediate job request:</p>
                <pre class="code-block" style="max-height:120px; font-size:9px; padding:6px;"><code>POST /api/queues/1/jobs
{{
  "job_type": "echo",
  "payload": {{ "message": "hello" }},
  "mode": "immediate",
  "idempotency_key": "request-123"
}}</code></pre>
            </div>
            <div>
                <p style="font-weight:600; margin-bottom:2px; font-size:11px;">Recurring job request:</p>
                <pre class="code-block" style="max-height:120px; font-size:9px; padding:6px;"><code>POST /api/queues/1/jobs
{{
  "job_type": "echo",
  "payload": {{ "kind": "heartbeat" }},
  "mode": "recurring",
  "cron": "*/5 * * * *"
}}</code></pre>
            </div>
        </div>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 8</span>
        </footer>
    </div>

    <!-- PAGE 9 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 9</span>
        </header>
        <h2>6. Design Decisions and Major Trade-Offs</h2>
        
        <h3>6.1 Dependency-Light Stack</h3>
        <p>The project uses Python's standard library plus SQLite so the reviewer can run the system immediately. This reduces setup friction and keeps the focus on scheduling logic, concurrency control, persistence, and testability.</p>
        
        <h3>6.2 SQLite WAL for a Self-Contained Submission</h3>
        <p>SQLite is not intended to replace PostgreSQL for high-write multi-node production workloads. However, WAL mode, foreign keys, indexes, and BEGIN IMMEDIATE transactions are sufficient to demonstrate the same core patterns that would be used with PostgreSQL row locks.</p>
        <p style="font-style:italic;">Production swap: replace SQLite claim logic with PostgreSQL SELECT ... FOR UPDATE SKIP LOCKED.</p>
        
        <h3>6.3 Repository-Owned State Machine</h3>
        <p>All job lifecycle transitions are implemented inside SchedulerRepository. API handlers and workers do not update lifecycle columns directly. This keeps retries, logs, timestamps, lock handling, and status changes consistent across all callers.</p>
        
        <h3>6.4 Lease-Based Claiming</h3>
        <p>Workers claim jobs by moving them to claimed with locked_by and lock_expires_at. Heartbeats extend leases. If a worker disappears, expired leases are requeued so work is not stranded. This gives at-least-once execution while preventing duplicate claims during healthy operation.</p>
        
        <h3>6.5 Idempotency</h3>
        <p>Job creation supports idempotency keys through UNIQUE(queue_id, idempotency_key). If clients retry a create request with the same idempotency key, the original job is returned instead of creating a duplicate.</p>
        
        <h3>6.6 Retry and Dead-Letter Semantics</h3>
        <p>Retry policy is configured per queue. Failed executions either reschedule according to fixed, linear, or exponential backoff, or move the dead-letter queue after attempts are exhausted.</p>
        
        <h3>6.7 Dashboard as Operations Console</h3>
        <p>The dashboard is intentionally an operational tool rather than a landing page. It prioritizes queue health, worker freshness, job search, logs, command-center actions, and recovery workflows.</p>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 9</span>
        </footer>
    </div>

    <!-- PAGE 10 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 10</span>
        </header>
        <h2>7. Source Code Evidence</h2>
        <p>The following excerpts highlight the implementation areas that matter most for a distributed job scheduler: atomic claims, retry recovery, and execution coverage.</p>
        
        <h3>7.1 Atomic Claiming Concept</h3>
        <pre class="code-block" style="flex-grow:0; max-height:160px; padding:10px; margin-bottom:15px; font-size:10px;"><code>with db.transaction(conn, immediate=True):
    release_unblocked_jobs_without_transaction()
    for queue in active_queues_ordered_by_priority:
        capacity = queue.concurrency_limit - active_claims
        rows = select_due_jobs(queue, capacity)
        update each selected job:
            status = 'claimed'
            locked_by = worker_id
            lock_expires_at = now + lease_seconds</code></pre>
            
        <h3>7.2 Retry Failure Path</h3>
        <pre class="code-block" style="flex-grow:0; max-height:130px; padding:10px; margin-bottom:15px; font-size:10px;"><code>if attempts &lt; policy.max_attempts:
    delay = compute_delay_seconds(policy, next_attempt)
    status = 'scheduled'
    run_at = now + delay
    insert retry_history row
else:
    status = 'dead_letter'
    insert dead_letter_queue row</code></pre>
            
        <h3>7.3 Worker Runtime Concept</h3>
        <pre class="code-block" style="flex-grow:0; max-height:120px; padding:10px; font-size:10px;"><code>while not stopping:
    materialize_due_schedules()
    requeue_expired_claims()
    claim_jobs(worker_id, available_capacity)
    execute claimed jobs concurrently
    heartbeat active work and extend leases</code></pre>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 10</span>
        </footer>
    </div>

    <!-- PAGE 11 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 11</span>
        </header>
        <h2>8. Automated Tests for Critical Functionality</h2>
        <p>The test suite focuses on behavior that would be risky in a scheduler: duplicate execution, retry correctness, delayed scheduling, dependency gating, and dead-letter recovery.</p>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 30%;">Coverage Area</th>
                    <th>Critical behavior verified</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Authentication</strong></td>
                    <td>Password login succeeds and signed bearer tokens verify correctly.</td>
                </tr>
                <tr>
                    <td><strong>Idempotent job creation</strong></td>
                    <td>Duplicate job creation with the same idempotency key returns the original job.</td>
                </tr>
                <tr>
                    <td><strong>Delayed scheduling</strong></td>
                    <td>Delayed jobs are not claimed before run_at becomes due.</td>
                </tr>
                <tr>
                    <td><strong>Concurrent claims</strong></td>
                    <td>Multiple workers polling at the same time do not claim the same jobs.</td>
                </tr>
                <tr>
                    <td><strong>Retry path</strong></td>
                    <td>A failed job is rescheduled and can complete on a later attempt.</td>
                </tr>
                <tr>
                    <td><strong>Dead-letter recovery</strong></td>
                    <td>Exhausted failures enter DLQ and can be manually retried.</td>
                </tr>
                <tr>
                    <td><strong>Dependency gating</strong></td>
                    <td>Dependent jobs remain blocked until parent jobs complete.</td>
                </tr>
                <tr>
                    <td><strong>Recurring schedules</strong></td>
                    <td>Due cron schedules materialize runnable jobs.</td>
                </tr>
                <tr>
                    <td><strong>Executor registry</strong></td>
                    <td>Registered handlers execute and emit job logs.</td>
                </tr>
            </tbody>
        </table>
        
        <h3>Test command:</h3>
        <pre class="code-block" style="flex-grow:0; max-height:40px; padding:6px; margin-bottom:10px;"><code>python -m unittest discover -s tests -v</code></pre>
        <p>Expected result: all nine tests pass.</p>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 11</span>
        </footer>
    </div>

    <!-- PAGE 12 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 12</span>
        </header>
        <h2>9. Deliverables Summary</h2>
        <p>The project includes the requested deliverables as local source files and documentation artifacts. This report summarizes where each deliverable can be reviewed.</p>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 40%;">Required Deliverable</th>
                    <th>Where It Is Provided</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Source code with setup instructions</td>
                    <td>README.md, pyproject.toml, scheduler/, web/static/, tests/, and Section 11 of this report</td>
                </tr>
                <tr>
                    <td>Implementation instructions</td>
                    <td>Section 10 of this report</td>
                </tr>
                <tr>
                    <td>Architecture diagram</td>
                    <td>docs/architecture.md and Section 2 of this report</td>
                </tr>
                <tr>
                    <td>ER diagram</td>
                    <td>docs/er-diagram.md and Section 3 of this report</td>
                </tr>
                <tr>
                    <td>API documentation</td>
                    <td>docs/api.md, /openapi.json, and Sections 4-5 of this report</td>
                </tr>
                <tr>
                    <td>Design decisions document describing major trade-offs</td>
                    <td>docs/design-decisions.md and Section 6 of this report</td>
                </tr>
                <tr>
                    <td>Automated tests for critical functionality</td>
                    <td>tests/test_scheduler.py and Section 8 of this report</td>
                </tr>
            </tbody>
        </table>
        
        <h3>Recommended Review Order</h3>
        <ul>
            <li>Run the setup commands from README.md.</li>
            <li>Follow the implementation instructions in Section 10 for the end-to-end demo.</li>
            <li>Open the dashboard and create a probe job from the command center.</li>
            <li>Start a worker and watch the job complete.</li>
            <li>Inspect architecture and ER documentation.</li>
            <li>Run the automated tests.</li>
        </ul>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 12</span>
        </footer>
    </div>

    <!-- PAGE 13 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 13</span>
        </header>
        <h2>10. Implementation Instructions</h2>
        <p>Use this section as the reviewer runbook for implementing, running, verifying, and extending the distributed job scheduler. The project is intentionally dependency-light: the application runtime uses Python's standard library and SQLite, so it can be started quickly on a clean machine.</p>
        
        <h3>10.1 Local Implementation Flow</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 8%;">Step</th>
                    <th style="width: 50%;">Command or Action</th>
                    <th>Expected Result</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>1</td>
                    <td>python -m scheduler.cli init --db .\\scheduler.db --seed</td>
                    <td>Creates the SQLite schema and seed organization, project, queue, retry policy, and admin user.</td>
                </tr>
                <tr>
                    <td>2</td>
                    <td>python -m scheduler.cli serve --db .\\scheduler.db --host 127.0.0.1 --port 8080</td>
                    <td>Starts the REST API and serves the dashboard at http://127.0.0.1:8080.</td>
                </tr>
                <tr>
                    <td>3</td>
                    <td>Sign in with admin@example.com / ChangeMe123!</td>
                    <td>Dashboard loads queue health, metrics, workers, jobs, schedules, and DLQ panels.</td>
                </tr>
                <tr>
                    <td>4</td>
                    <td>python -m scheduler.cli worker --db .\\scheduler.db --name local-worker --concurrency 4</td>
                    <td>Starts a worker that polls queues, claims due jobs, heartbeats leases, and executes handlers.</td>
                </tr>
                <tr>
                    <td>5</td>
                    <td>Create a probe job from the dashboard command center</td>
                    <td>Job appears in the job explorer, moves through claimed/running, then completes with logs.</td>
                </tr>
                <tr>
                    <td>6</td>
                    <td>python -m unittest discover -s tests -v</td>
                    <td>Runs the automated critical-behavior test suite.</td>
                </tr>
            </tbody>
        </table>
        
        <h3>10.2 Runtime Process Model</h3>
        <p>Run the API process and worker process separately. The API accepts user actions and stores durable job state. Workers are stateless runtime processes that repeatedly materialize due schedules, recover expired leases, claim eligible work, execute handlers, and record results.</p>
        <p style="font-weight: 600; margin-bottom: 2px;">Terminal A:</p>
        <pre class="code-block" style="flex-grow:0; max-height:40px; padding:6px; margin-bottom:10px;"><code>python -m scheduler.cli serve --db .\\scheduler.db --host 127.0.0.1 --port 8080</code></pre>
        <p style="font-weight: 600; margin-bottom: 2px;">Terminal B:</p>
        <pre class="code-block" style="flex-grow:0; max-height:40px; padding:6px; margin-bottom:10px;"><code>python -m scheduler.cli worker --db .\\scheduler.db --name local-worker --concurrency 4</code></pre>
        
        <h3>10.3 API-Based Smoke Test</h3>
        <p>The dashboard is the fastest reviewer path, but the same flow can be exercised through JSON APIs. Authenticate, create a job under a queue, start a worker, then inspect the job, logs, workers, and metrics endpoints.</p>
        <pre class="code-block" style="flex-grow:0; max-height:180px; padding:8px; font-size:10px;"><code>POST /api/auth/login
{
  "email": "admin@example.com",
  "password": "ChangeMe123!"
}

POST /api/queues/{queue_id}/jobs
Authorization: Bearer &lt;token&gt;
{
  "job_type": "echo",
  "payload": { "message": "hello recruiter" },
  "mode": "immediate",
  "idempotency_key": "demo-001"
}

GET /api/jobs/{job_id}
GET /api/jobs/{job_id}/logs
GET /api/metrics/summary</code></pre>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 13</span>
        </footer>
    </div>

    <!-- PAGE 14 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 14</span>
        </header>
        <h2>10.4 Adding a New Job Type</h2>
        <p>New job behavior belongs in the executor registry, not in the scheduler state machine. This keeps the scheduler generic while allowing project-specific work handlers to be plugged in cleanly.</p>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 30%;">Implementation Point</th>
                    <th>Instruction</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Define handler</td>
                    <td>Create a Python function that accepts a payload dictionary and returns a JSON-serializable result.</td>
                </tr>
                <tr>
                    <td>Register handler</td>
                    <td>Register it in scheduler/executors.py using the ExecutorRegistry pattern.</td>
                </tr>
                <tr>
                    <td>Submit job</td>
                    <td>Create a job whose job_type matches the registered handler name.</td>
                </tr>
                <tr>
                    <td>Verify behavior</td>
                    <td>Run a worker and confirm the job result and log stream through the dashboard or API.</td>
                </tr>
                <tr>
                    <td>Test it</td>
                    <td>Add a focused unittest covering success and failure behavior for the new handler.</td>
                </tr>
            </tbody>
        </table>
        
        <h3>10.5 Reliability Features to Demonstrate</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 25%;">Feature</th>
                    <th>How to Demonstrate It</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Idempotency</td>
                    <td>Submit the same queue_id and idempotency_key twice; the API returns the original job instead of creating a duplicate.</td>
                </tr>
                <tr>
                    <td>Delayed jobs</td>
                    <td>Create a job with mode=delayed and delay_seconds; verify workers do not claim it until run_at is due.</td>
                </tr>
                <tr>
                    <td>Retries</td>
                    <td>Submit fail_until with failures_before_success; watch retry_history and scheduled attempts.</td>
                </tr>
                <tr>
                    <td>Dead-letter queue</td>
                    <td>Submit a failing job with limited attempts; inspect /api/dead-letters and retry it manually.</td>
                </tr>
                <tr>
                    <td>Dependencies</td>
                    <td>Create a child job with parent dependency; it remains blocked until the parent completes.</td>
                </tr>
                <tr>
                    <td>Lease recovery</td>
                    <td>A claimed job whose lock expires can be requeued, protecting against disappeared workers.</td>
                </tr>
                <tr>
                    <td>Queue controls</td>
                    <td>Pause a queue to stop claims, resume it, and watch workers continue processing.</td>
                </tr>
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 14</span>
        </footer>
    </div>

    <!-- PAGE 15 -->
    <div class="page-break"></div>
    <div class="page">
        <header class="page-header">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 15</span>
        </header>
        <h2>11. Full Source Code - File by File</h2>
        <p>The following pages reproduce every line from the submitted source files. Long physical lines are soft-wrapped so they stay inside the PDF page; continuation rows keep the line-number gutter blank.</p>
        
        <table>
            <thead>
                <tr>
                    <th>File</th>
                    <th style="width: 20%;">Lines</th>
                </tr>
            </thead>
            <tbody>
                {file_rows_html}
            </tbody>
        </table>

        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 15</span>
        </footer>
    </div>

    <!-- CODE PAGES (PAGES 16+) -->
    {code_sections_html}

</body>
</html>
"""
    
    # Save the output HTML and format placeholders
    html_formatted = html_content.replace("{file_rows_html}", file_rows_html).replace("{code_sections_html}", code_sections_html)
    with open("project_report.html", "w", encoding="utf-8") as f:
        f.write(html_formatted)
    print("Successfully built project_report.html matching A4 formatting templates!")
    print(" -> File created: project_report.html")
    print(" -> You can now open it in any browser and print it (Ctrl+P -> Save as PDF) to get the exact project report PDF.")

if __name__ == "__main__":
    build_report_html()
