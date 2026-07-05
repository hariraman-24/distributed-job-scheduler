import os
from pathlib import Path

def build_report_html():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Distributed Job Scheduler - Project Report</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&family=JetBrains+Mono&display=swap');
        
        * {
            box-sizing: border-box;
        }
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            color: #333333;
            line-height: 1.5;
            margin: 0;
            padding: 0;
            background-color: #f5f5f7;
        }
        .page {
            background: white;
            width: 210mm;
            height: 297mm;
            margin: 20px auto;
            padding: 20mm 20mm 20mm 20mm;
            position: relative;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            display: flex;
            flex-direction: column;
        }
        .page-header {
            display: flex;
            justify-content: space-between;
            font-size: 10px;
            color: #888888;
            border-bottom: 1px solid #e1e1e3;
            padding-bottom: 8px;
            margin-bottom: 25px;
        }
        .page-footer {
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
        }
        h1 {
            font-size: 36px;
            font-weight: 900;
            color: #111111;
            margin-top: 30px;
            margin-bottom: 15px;
        }
        h2 {
            font-size: 24px;
            font-weight: 800;
            color: #111111;
            margin-top: 0;
            margin-bottom: 15px;
            border-bottom: 1.5px solid #222;
            padding-bottom: 4px;
        }
        h3 {
            font-size: 16px;
            font-weight: 700;
            color: #222222;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        p, li {
            font-size: 13.5px;
            color: #444444;
            margin-top: 0;
            margin-bottom: 15px;
        }
        .lead {
            font-size: 15px;
            color: #333333;
            font-weight: 500;
            line-height: 1.6;
        }
        .github-box {
            background-color: #fafafa;
            border: 1px dashed #444444;
            padding: 15px;
            border-radius: 6px;
            text-align: center;
            margin-bottom: 25px;
        }
        .github-box a {
            font-family: 'JetBrains Mono', monospace;
            font-size: 14px;
            color: #0066cc;
            text-decoration: none;
            font-weight: 600;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            margin-bottom: 20px;
            font-size: 13px;
        }
        th, td {
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid #e1e1e3;
        }
        th {
            background-color: #f5f5f7;
            font-weight: 600;
            color: #333333;
        }
        .code-block {
            background-color: #fafafa;
            border: 1px solid #e1e1e3;
            border-radius: 4px;
            padding: 12px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            overflow-x: auto;
            white-space: pre-wrap;
            margin: 0;
            margin-bottom: 20px;
        }
        .diagram-container {
            border: 1px solid #e1e1e3;
            border-radius: 6px;
            padding: 15px;
            background-color: #fafafa;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 20px;
        }
        .lifecycle-box {
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            background-color: #fafafa;
            border-left: 3px solid #0052cc;
            padding: 12px;
            margin-left: 10px;
            margin-bottom: 20px;
            line-height: 1.6;
        }
        ol, ul {
            margin-bottom: 20px;
            padding-left: 20px;
        }
        
        /* Print Styles */
        @media print {
            body {
                background-color: transparent;
            }
            .page {
                margin: 0;
                box-shadow: none;
                page-break-after: always;
            }
            .page-break {
                display: block;
                page-break-before: always;
            }
        }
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
        <p class="lead">Project report and operation runbook for a production-inspired, highly concurrent, and resilient distributed job scheduling engine backed by SQLite WAL database storage.</p>
        
        <div class="github-box">
            <p style="margin-bottom:5px; font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:0.5px; color:#666;">Source Code Repository</p>
            <a href="https://github.com/hariraman-24/distributed-job-scheduler" target="_blank">https://github.com/hariraman-24/distributed-job-scheduler</a>
        </div>

        <h2>Project Summary</h2>
        <p>The system is a durable, database-driven job scheduler built in Python and HTML/CSS/JS. It implements a complete relational model representing organizations, projects, queues, jobs, attempt-level execution history, structured logs, and dead-letter records. Poller nodes claim workloads using database locks, extend leases via active heartbeats, handle job failures according to queue-specific backoff retry policies, and transition exhausted failures to a dead-letter queue. Live queue state, worker health, logs, and manual overrides are managed in real time through the operations dashboard.</p>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 25%;">Area</th>
                    <th>Implementation Detail</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>REST HTTP APIs</strong></td>
                    <td>Custom HTTP server mapping routes, parsing payloads, handling Auth header verification, rate limiting, and outputting JSON schemas.</td>
                </tr>
                <tr>
                    <td><strong>State Machine</strong></td>
                    <td>Unified SchedulerRepository transaction operations maintaining states, leases, dependencies, heartbeats, and queue priorities.</td>
                </tr>
                <tr>
                    <td><strong>Worker Runtime</strong></td>
                    <td>Cooperative multi-threaded loops for materializing cron schedules, claiming due tasks, running executors, and heartbeating active work.</td>
                </tr>
                <tr>
                    <td><strong>Web Dashboard</strong></td>
                    <td>Clean, dark-themed operations dashboard utilizing vanilla script fetches and auto-refresh states.</td>
                </tr>
                <tr>
                    <td><strong>Automated Testing</strong></td>
                    <td>Comprehensive unit test suite verifying race conditions, retries, cron schemas, and key safety features.</td>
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
        
        <h2>1. System Architecture</h2>
        <p>The application separates concerns strictly between input layers (Dashboard/API handlers), business and state machine transition rules (SchedulerRepository), persistence layers (SQLite WAL), and worker runtimes.</p>
        
        <div class="diagram-container">
            <svg width="600" height="260" viewBox="0 0 600 260">
                <!-- Dashboard -->
                <rect x="20" y="30" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="90" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Dashboard UI</text>
                
                <!-- REST API -->
                <rect x="210" y="30" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="280" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">REST JSON API</text>
                
                <!-- Repository -->
                <rect x="400" y="30" width="160" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="480" y="60" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">SchedulerRepository</text>
                
                <!-- Workers -->
                <rect x="110" y="140" width="120" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="170" y="170" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Worker Loop</text>
                
                <rect x="260" y="140" width="120" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="320" y="170" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Worker Threads</text>
                
                <!-- SQLite WAL -->
                <rect x="410" y="130" width="140" height="50" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="480" y="160" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">SQLite WAL DB</text>
                
                <!-- Executors -->
                <rect x="110" y="210" width="270" height="35" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="245" y="232" text-anchor="middle" font-family="Inter" font-size="12" font-weight="bold">Executors (echo, sum, sleep)</text>
                
                <!-- Connectors -->
                <path d="M 160 55 L 210 55" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 350 55 L 400 55" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 480 80 L 480 130" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 230 165 L 410 70" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 380 165 L 410 75" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 170 190 L 170 210" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                <path d="M 320 190 L 320 210" fill="none" stroke="#333333" stroke-width="1.2" marker-end="url(#arrow)"/>
                
                <!-- Markers -->
                <defs>
                    <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#333333" />
                    </marker>
                </defs>
            </svg>
        </div>
        
        <h2>2. Job Lifecycle State Machine</h2>
        <p>To avoid race conditions and guarantee that tasks are executed reliably, jobs traverse distinct lifecycle states:</p>
        
        <div class="lifecycle-box">
            blocked (dependent parent not completed)<br>
            &nbsp; &rarr; queued (ready to run / run_at is due)<br>
            &nbsp; &nbsp; &rarr; claimed (worker lease acquired with expiration lock)<br>
            &nbsp; &nbsp; &nbsp; &rarr; running (actively running handler code)<br>
            &nbsp; &nbsp; &nbsp; &nbsp; &rarr; completed (on executor success)<br>
            &nbsp; &nbsp; &nbsp; &nbsp; &rarr; scheduled (on retry delay, attempt count increments)<br>
            &nbsp; &nbsp; &nbsp; &nbsp; &rarr; dead_letter (exhausted retry limits, moves to DLQ)
        </div>
        
        <p>Lease recovery runs continuously: if a worker's lock lease expires without a fresh heartbeat check-in, the job reverts to <code>queued</code> to ensure it isn't orphaned or lost.</p>
        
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
        
        <h2>3. Demonstration Runbook</h2>
        <p>This runbook outlines how to start the processes, verify scheduling mechanics, and inspect operations console indicators.</p>
        
        <h3>3.1 Database Initialization & Seeding</h3>
        <p>Build the SQLite database structure and seed the default user configuration:</p>
        <pre class="code-block"><code>python -m scheduler.cli init --db .\\scheduler.db --seed</code></pre>
        
        <h3>3.2 Server Execution</h3>
        <p>Launch the API and serve static frontend code on port 8080:</p>
        <pre class="code-block"><code>python -m scheduler.cli serve --db .\\scheduler.db --host 127.0.0.1 --port 8080</code></pre>
        <p>Log in to the dashboard via <strong>http://127.0.0.1:8080/</strong> with:
        <br>Email: <code>admin@example.com</code> / Password: <code>ChangeMe123!</code></p>
        
        <h3>3.3 Worker Launch</h3>
        <p>Start the worker polling runtime in a separate shell terminal:</p>
        <pre class="code-block"><code>python -m scheduler.cli worker --db .\\scheduler.db --name local-worker --concurrency 4</code></pre>
        
        <h3>3.4 Operational Test Procedures</h3>
        <ol>
            <li><strong>Run a Probe:</strong> Click <strong>Run Probe</strong> on the dashboard console. A probe job will be submitted, claimed, and successfully run. Click <strong>Inspect</strong> to view log streams.</li>
            <li><strong>Create Batch Jobs:</strong> Click <strong>Batch Jobs</strong>. This submits three jobs sequentially: an echo job, a sum job, and a fail_until job to test backoffs.</li>
            <li><strong>Queue Toggling:</strong> Click <strong>Pause Queue</strong> to stop claims. Queue a probe job and verify it stays in the queue. Click <strong>Resume Queue</strong> to let the worker claim the job.</li>
            <li><strong>Verify DLQ:</strong> Observe the failed job retry. After attempts are exhausted, watch it shift to the <strong>Dead Letter Queue</strong> section in the Config view. You can click <strong>Retry</strong> to re-enqueue it.</li>
        </ol>
        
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
        
        <h2>4. Key Design Decisions</h2>
        <ul>
            <li><strong>SQLite WAL Mode:</strong> The project uses SQLite WAL (Write-Ahead Logging) mode, enabling concurrent reads alongside database writes. This serves as a self-contained demonstration of database-backed queueing patterns.</li>
            <li><strong>Atomic Claim Transaction:</strong> To prevent workers from claiming the same job under load, claiming is managed inside a single database write lock transaction (<code>BEGIN IMMEDIATE</code>). This functions similarly to a <code>SELECT FOR UPDATE SKIP LOCKED</code> query in PostgreSQL.</li>
            <li><strong>Lease-Based Claiming:</strong> Every job claim includes a lease time limit (<code>lock_expires_at</code>). If a worker crashes, other workers detect the expired lease and requeue the job automatically.</li>
            <li><strong>Pluggable Executors:</strong> Job execution logic is isolated in an executor registry ([scheduler/executors.py](file:///h:/codity/scheduler/executors.py)), meaning new jobs can be added without modifying the core state machine.</li>
        </ul>
        
        <h2>5. Verification Status</h2>
        <p>The system was verified using a comprehensive unit test suite covering auth logic, database constraints, retry sequences, dependency gates, cron parsing, and claims security. Run the test suite with:</p>
        <pre class="code-block"><code>python -m pytest</code></pre>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 50%;">Verified Case</th>
                    <th>Result Status</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Password login & token generation</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Idempotency key checks</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Delayed scheduling wait</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Concurrency protection (Atomic claims)</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Retry backoff & execution progression</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Dead-letter queue & manual recovery</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Dependency blocking rules</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Cron recurring schedule materialization</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
                <tr>
                    <td>Executor logs and registry mapping</td>
                    <td style="color:#008800; font-weight:600;">PASSED</td>
                </tr>
            </tbody>
        </table>
        
        <footer class="page-footer">
            <span>Distributed Job Scheduler - Project Report</span>
            <span>Page 4</span>
        </footer>
    </div>

</body>
</html>
"""
    with open("project_report.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print("Successfully built project_report.html without source code listings!")

if __name__ == "__main__":
    build_report_html()
