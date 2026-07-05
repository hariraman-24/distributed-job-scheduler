import os
from pathlib import Path

def build_report_html():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Distributed Job Scheduler - Project Report</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono&display=swap');
        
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
            padding: 20mm;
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
            margin-bottom: 20px;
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
            font-size: 34px;
            font-weight: 900;
            color: #111111;
            margin-top: 25px;
            margin-bottom: 15px;
        }
        h2 {
            font-size: 22px;
            font-weight: 800;
            color: #111111;
            margin-top: 0;
            margin-bottom: 15px;
            border-bottom: 2px solid #222;
            padding-bottom: 4px;
        }
        h3 {
            font-size: 15px;
            font-weight: 700;
            color: #222222;
            margin-top: 15px;
            margin-bottom: 8px;
        }
        p, li {
            font-size: 13px;
            color: #444444;
            margin-top: 0;
            margin-bottom: 12px;
        }
        .lead {
            font-size: 14.5px;
            color: #333333;
            font-weight: 500;
            line-height: 1.6;
        }
        .github-box {
            background-color: #fafafa;
            border: 1px dashed #444444;
            padding: 12px;
            border-radius: 6px;
            text-align: center;
            margin-bottom: 20px;
        }
        .github-box a {
            font-family: 'JetBrains Mono', monospace;
            font-size: 13.5px;
            color: #0052cc;
            text-decoration: none;
            font-weight: 600;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
            margin-bottom: 15px;
            font-size: 12px;
        }
        th, td {
            padding: 8px 10px;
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
            padding: 10px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 10.5px;
            overflow-x: auto;
            white-space: pre-wrap;
            margin: 0;
            margin-bottom: 15px;
        }
        .diagram-container {
            border: 1px solid #e1e1e3;
            border-radius: 6px;
            padding: 15px;
            background-color: #fafafa;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 15px;
        }
        .lifecycle-box {
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            background-color: #fafafa;
            border-left: 3px solid #0052cc;
            padding: 10px;
            margin-left: 10px;
            margin-bottom: 15px;
            line-height: 1.6;
        }
        ol, ul {
            margin-bottom: 15px;
            padding-left: 20px;
        }
        .badge {
            display: inline-block;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .badge.pass {
            background-color: #e2f0d9;
            color: #385723;
        }
        .badge.pk {
            background-color: #e8f0fe;
            color: #1a73e8;
        }
        .badge.fk {
            background-color: #fce8e6;
            color: #d93025;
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
        <p class="lead">Resilient, database-driven job scheduling platform architecture, data schemas, API specifications, and operational guide.</p>
        
        <div class="github-box">
            <p style="margin-bottom:4px; font-weight:600; font-size:11px; text-transform:uppercase; letter-spacing:0.5px; color:#666;">Source Code Repository</p>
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
        
        <h2>1. System Architecture</h2>
        <p>The application separates concerns strictly between input layers (Dashboard/API handlers), business and state machine transition rules (SchedulerRepository), persistence layers (SQLite WAL), and worker runtimes.</p>
        
        <div class="diagram-container">
            <svg width="600" height="150" viewBox="0 0 600 150">
                <!-- Dashboard -->
                <rect x="10" y="10" width="120" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="70" y="34" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Dashboard UI</text>
                
                <!-- REST API -->
                <rect x="160" y="10" width="120" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="220" y="34" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">REST JSON API</text>
                
                <!-- Repository -->
                <rect x="310" y="10" width="140" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="380" y="34" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">SchedulerRepository</text>
                
                <!-- DB -->
                <rect x="480" y="10" width="110" height="110" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="535" y="70" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">SQLite WAL</text>
                
                <!-- Workers -->
                <rect x="80" y="80" width="110" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="135" y="104" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Worker Daemon</text>
                
                <!-- Executors -->
                <rect x="230" y="80" width="220" height="40" rx="4" fill="#ffffff" stroke="#333333" stroke-width="1.5"/>
                <text x="340" y="104" text-anchor="middle" font-family="Inter" font-size="11" font-weight="bold">Executors (echo, sum, sleep)</text>
                
                <!-- Connectors -->
                <path d="M 130 30 L 160 30" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 280 30 L 310 30" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 450 30 L 480 30" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 190 100 L 230 100" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                <path d="M 135 80 L 310 40" fill="none" stroke="#333333" stroke-width="1" marker-end="url(#arrow)"/>
                
                <defs>
                    <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#333333" />
                    </marker>
                </defs>
            </svg>
        </div>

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
        
        <h2>2. Database Schema & Design</h2>
        
        <h3>2.1 Entity Relationship Diagram</h3>
        <p>The database relational connections map as follows:</p>
        
        <div class="diagram-container">
            <svg width="600" height="150" viewBox="0 0 600 150">
                <!-- Org -->
                <rect x="10" y="50" width="100" height="40" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="60" y="74" text-anchor="middle" font-family="Inter" font-size="10" font-weight="bold">Organizations</text>
                
                <!-- Proj -->
                <rect x="140" y="50" width="80" height="40" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="180" y="74" text-anchor="middle" font-family="Inter" font-size="10" font-weight="bold">Projects</text>
                
                <!-- Queue -->
                <rect x="250" y="50" width="80" height="40" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="290" y="74" text-anchor="middle" font-family="Inter" font-size="10" font-weight="bold">Queues</text>
                
                <!-- Job -->
                <rect x="360" y="50" width="80" height="40" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="400" y="74" text-anchor="middle" font-family="Inter" font-size="10" font-weight="bold">Jobs</text>
                
                <!-- Executions -->
                <rect x="470" y="10" width="110" height="35" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="525" y="32" text-anchor="middle" font-family="Inter" font-size="9" font-weight="bold">Job Executions</text>

                <!-- Logs -->
                <rect x="470" y="55" width="110" height="35" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="525" y="77" text-anchor="middle" font-family="Inter" font-size="9" font-weight="bold">Job Logs</text>

                <!-- DLQ -->
                <rect x="470" y="100" width="110" height="35" rx="4" fill="#f8f9fa" stroke="#333333" stroke-width="1.5"/>
                <text x="525" y="122" text-anchor="middle" font-family="Inter" font-size="9" font-weight="bold">Dead Letter Queue</text>
                
                <!-- Connections -->
                <line x1="110" y1="70" x2="140" y2="70" stroke="#333333" stroke-width="1.2"/>
                <text x="125" y="65" text-anchor="middle" font-family="Inter" font-size="8">1:N</text>
                
                <line x1="220" y1="70" x2="250" y2="70" stroke="#333333" stroke-width="1.2"/>
                <text x="235" y="65" text-anchor="middle" font-family="Inter" font-size="8">1:N</text>
                
                <line x1="330" y1="70" x2="360" y2="70" stroke="#333333" stroke-width="1.2"/>
                <text x="345" y="65" text-anchor="middle" font-family="Inter" font-size="8">1:N</text>
                
                <path d="M 440 70 L 470 27" fill="none" stroke="#333333" stroke-width="1.2"/>
                <text x="455" y="45" text-anchor="middle" font-family="Inter" font-size="8">1:N</text>
                
                <line x1="440" y1="72" x2="470" y2="72" stroke="#333333" stroke-width="1.2"/>
                <text x="455" y="67" text-anchor="middle" font-family="Inter" font-size="8">1:N</text>
                
                <path d="M 440 70 L 470 117" fill="none" stroke="#333333" stroke-width="1.2"/>
                <text x="455" y="100" text-anchor="middle" font-family="Inter" font-size="8">1:1</text>
            </svg>
        </div>

        <h3>2.2 Normalization Model</h3>
        <p>The schema achieves <strong>Third Normal Form (3NF)</strong> to maintain data consistency and minimize duplication:</p>
        <ul>
            <li><strong>Separate Projects & Organizations:</strong> Projects are logically grouped inside Organizations, separating ownership namespaces and roles.</li>
            <li><strong>Split Job Logs & Executions:</strong> Job execution histories and logging records are split out of the core <code>jobs</code> table. The <code>jobs</code> table remains clean and lightweight, optimizing index lookup speed during database claims.</li>
            <li><strong>Payload Serialization:</strong> Job payloads are stored inside a single <code>payload_json</code> column. Since the argument structures vary widely across different executor tasks, string serialization ensures flexibility without causing database schema bloating.</li>
        </ul>

        <h3>2.3 Keys, Constraints, and Cascading Behavior</h3>
        <ul>
            <li><strong>Primary Keys:</strong> Declared on all entities (e.g. <code>id INTEGER PRIMARY KEY AUTOINCREMENT</code> on jobs/queues, and UUID strings for worker registrations) to ensure unique record lookups.</li>
            <li><strong>Cascading Deletes (ON DELETE CASCADE):</strong> Cascading is explicitly defined on crucial relationships:
                <ul>
                    <li>If a Project is deleted, its Queues, Scheduled Jobs, and Jobs are immediately cascading-deleted.</li>
                    <li>If a Job is deleted, its Job Executions, Logs, and DLQ entries are deleted. This prevents orphaned child records.</li>
                </ul>
            </li>
            <li><strong>Cascading Nullifications (ON DELETE SET NULL):</strong> Applied where historic records must be preserved:
                <ul>
                    <li>If a Worker node is deregistered or heartbeats expire, the <code>jobs.locked_by</code> column is nullified, resetting the job state while retaining execution metrics.</li>
                    <li>If a User is removed, the <code>jobs.created_by</code> column is nullified.</li>
                </ul>
            </li>
        </ul>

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
        
        <h3>2.4 Table Indexes & Query Optimizations</h3>
        <p>Database indexing is optimized for the worker-claiming state machine:</p>
        <ol>
            <li><strong><code>idx_jobs_claimable(queue_id, status, run_at, priority, created_at)</code>:</strong> A compound index that optimizes worker polling. Instead of running full table scans across millions of historical logs, the worker can locate ready-to-claim jobs in constant time.</li>
            <li><strong><code>UNIQUE (queue_id, idempotency_key)</code>:</strong> A unique index constraint that guarantees idempotency at the database level. Double-submissions of identical payloads on the same queue are automatically rejected.</li>
            <li><strong><code>idx_jobs_locked(status, lock_expires_at)</code>:</strong> Optimized for lease-recovery scripts to requeue abandoned jobs.</li>
        </ol>

        <h2>3. Tenancy & Core Configuration</h2>
        
        <h3>3.1 Organization/Project Tenancy</h3>
        <p>The tenancy layout splits workloads: Organizations contain members via the <code>memberships</code> mapping table, which matches roles (<code>owner</code>, <code>admin</code>, <code>member</code>, <code>viewer</code>). Projects serve as administrative zones, each with isolated configurations and queues. Queues are unique within a project slug, preventing namespace collisions between projects.</p>
        
        <h3>3.2 Queue Attributes</h3>
        <p>Each queue supports custom configurations to manage runtime throttling:</p>
        <ul>
            <li><strong>Priority:</strong> Controls the order of execution. Higher priority queues are drained first.</li>
            <li><strong>Concurrency Limit:</strong> Caps active job claims globally.</li>
            <li><strong>Rate Limit:</strong> Caps execution speed per minute using sliding windows.</li>
            <li><strong>Paused:</strong> Suspends worker polling loops on this queue.</li>
        </ul>

        <h3>3.3 Authentication & JWT Token Model</h3>
        <p>Password verification uses salted SHA256 hashes inside <a href="file:///h:/codity/scheduler/security.py">security.py</a>. Secure authentication yields a signed JSON Web Token (JWT) with user details, tenancy organization ID, and role. Subsequent requests verify the token in the <code>Authorization: Bearer</code> header to enforce endpoint role gates.</p>

        <h2>4. API Specifications</h2>
        
        <h3>4.1 Pagination & Filtering</h3>
        <p>The <code>GET /api/jobs</code> endpoint accepts query filters (<code>project_id</code>, <code>queue_id</code>, <code>status</code>) and handles offset pagination using standard <code>page</code> and <code>page_size</code> parameters (defaulting to 50 jobs per page).</p>
        
        <h3>4.2 Endpoint Routing Index</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 15%;">Method</th>
                    <th style="width: 35%;">Endpoint</th>
                    <th>Purpose</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>POST</td>
                    <td>/api/auth/register</td>
                    <td>Registers user, organization, default project, queue.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/auth/login</td>
                    <td>Exchanges email/password credentials for JWT token.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/projects</td>
                    <td>Lists accessible projects.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/projects/{id}/queues</td>
                    <td>Lists queues, limits, and runtime stats.</td>
                </tr>
                <tr>
                    <td>PATCH</td>
                    <td>/api/queues/{id}</td>
                    <td>Updates queue configuration values.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{id}/pause</td>
                    <td>Pauses active worker claims.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/queues/{id}/jobs</td>
                    <td>Creates a job (immediate, delayed, or recurring).</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/jobs</td>
                    <td>Paginated query of jobs with queue and status filters.</td>
                </tr>
                <tr>
                    <td>GET</td>
                    <td>/api/jobs/{id}/logs</td>
                    <td>Retrieves real-time executor logs.</td>
                </tr>
                <tr>
                    <td>POST</td>
                    <td>/api/jobs/{id}/retry</td>
                    <td>Re-enqueues failed dead-letter jobs.</td>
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
        
        <h2>5. Verification Status</h2>
        <p>The codebase includes a full integration testing suite (<code>tests/test_scheduler.py</code>) running against database transactions. Execute the tests with:</p>
        <pre class="code-block"><code>python -m pytest</code></pre>
        
        <table>
            <thead>
                <tr>
                    <th>Test Name</th>
                    <th>Scope Description</th>
                    <th style="width: 20%;">Result</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>test_password_login_and_token</td>
                    <td>Verifies password verification and signed JWT parsing checks.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_idempotency_key_returns_existing_job</td>
                    <td>Verifies duplicate claims are ignored using database key constraints.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_delayed_job_is_not_claimed_until_due</td>
                    <td>Verifies delayed executors remain queued until run_at is due.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_atomic_claims_do_not_duplicate</td>
                    <td>Verifies multi-threaded concurrent claims don't trigger double executions.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_retry_then_completion</td>
                    <td>Verifies linear/fixed/exponential delay scheduling and attempt counters.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_dead_letter_after_attempts_exhausted</td>
                    <td>Verifies DLQ transitions and manual recovery re-queuing.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_dependencies_block_until_parent_completes</td>
                    <td>Verifies execution order guarantees via blocking parent links.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
                <tr>
                    <td>test_recurring_schedule_materializes_due_job</td>
                    <td>Verifies cron iterator calculates future next_run times accurately.</td>
                    <td><span class="badge pass">PASSED</span></td>
                </tr>
            </tbody>
        </table>

        <h2>6. Setup and Demonstration Guide</h2>
        <ol>
            <li><strong>Initialize SQLite Database:</strong>
                <pre style="margin:5px 0;"><code style="font-family:'JetBrains Mono'; font-size:11px;">python -m scheduler.cli init --db .\\scheduler.db --seed</code></pre>
            </li>
            <li><strong>Start REST Server:</strong>
                <pre style="margin:5px 0;"><code style="font-family:'JetBrains Mono'; font-size:11px;">python -m scheduler.cli serve --db .\\scheduler.db --port 8080</code></pre>
                Log in via <code>http://127.0.0.1:8080/</code> (admin@example.com / ChangeMe123!).
            </li>
            <li><strong>Start Worker:</strong>
                <pre style="margin:5px 0;"><code style="font-family:'JetBrains Mono'; font-size:11px;">python -m scheduler.cli worker --db .\\scheduler.db --concurrency 4</code></pre>
            </li>
            <li><strong>Interact:</strong> Click <strong>Run Probe</strong> on the UI to create a job, click <strong>Inspect</strong> to view real-time log traces, click <strong>Pause Queue</strong> to verify blocking claims, and inspect status transitions.</li>
        </ol>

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
