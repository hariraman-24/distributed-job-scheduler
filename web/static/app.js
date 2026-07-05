const state = {
  token: localStorage.getItem("scheduler.token"),
  projects: [],
  queues: [],
  selectedProjectId: null,
  selectedQueueId: null,
  selectedJobId: null,
  jobs: [],
  workers: [],
  deadLetters: [],
  metrics: null,
  timer: null,
  toastTimer: null,
};

const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(path, { ...options, headers });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) throw new Error(data.error?.message || response.statusText);
  return data;
}

async function login(register = false) {
  try {
    const path = register ? "/api/auth/register" : "/api/auth/login";
    const data = await api(path, {
      method: "POST",
      body: JSON.stringify({
        email: $("email").value,
        password: $("password").value,
        display_name: "Scheduler Admin",
        organization_name: "Codity Labs",
      }),
    });
    state.token = data.token;
    localStorage.setItem("scheduler.token", state.token);
    $("authMessage").textContent = "";
    await bootstrap();
  } catch (error) {
    $("authMessage").textContent = error.message;
  }
}

async function bootstrap() {
  if (!state.token) {
    $("authPanel").classList.remove("hidden");
    $("appPanel").classList.add("hidden");
    return;
  }
  $("authPanel").classList.add("hidden");
  $("appPanel").classList.remove("hidden");
  await loadProjects();
  await refresh();
  clearInterval(state.timer);
  state.timer = setInterval(refresh, 3000);
}

async function loadProjects() {
  const data = await api("/api/projects");
  state.projects = data.items;
  if (!state.selectedProjectId && state.projects[0]) state.selectedProjectId = state.projects[0].id;
  $("projectSelect").innerHTML = state.projects.map((p) => `<option value="${p.id}">${escapeHtml(p.name)}</option>`).join("");
  $("projectSelect").value = state.selectedProjectId || "";
  await loadQueues();
}

async function loadQueues() {
  if (!state.selectedProjectId) return;
  const data = await api(`/api/projects/${state.selectedProjectId}/queues`);
  state.queues = data.items;
  if (!state.selectedQueueId && state.queues[0]) state.selectedQueueId = state.queues[0].id;
  if (!state.queues.find((q) => q.id === Number(state.selectedQueueId)) && state.queues[0]) state.selectedQueueId = state.queues[0].id;
  $("queueSelect").innerHTML = state.queues.map((q) => `<option value="${q.id}">${escapeHtml(q.name)}</option>`).join("");
  $("queueSelect").value = state.selectedQueueId || "";
  fillQueueForm();
}

async function refresh() {
  if (!state.token || !state.selectedProjectId) return;
  await loadQueues();
  const [metrics, jobs, workers, deadLetters] = await Promise.all([
    api(`/api/metrics/summary?project_id=${state.selectedProjectId}`),
    api(`/api/jobs?project_id=${state.selectedProjectId}&status=${encodeURIComponent($("statusFilter").value)}`),
    api("/api/workers"),
    api(`/api/dead-letters?project_id=${state.selectedProjectId}`),
  ]);
  state.metrics = metrics;
  state.jobs = jobs.items;
  state.workers = workers.items;
  state.deadLetters = deadLetters.items;
  renderMetrics(metrics);
  renderQueues();
  renderJobs();
  renderWorkers(state.workers);
  renderDeadLetters(state.deadLetters);
  await previewLatestJob();
}

function renderMetrics(metrics) {
  const status = metrics.by_status || {};
  const backlog = (status.queued || 0) + (status.scheduled || 0) + (status.blocked || 0);
  $("metricQueued").textContent = backlog;
  $("metricRunning").textContent = (status.running || 0) + (status.claimed || 0);
  $("metricCompleted").textContent = status.completed || 0;
  $("metricDead").textContent = metrics.dead_letters || status.dead_letter || 0;
  $("workerCount").textContent = `${metrics.workers_online || 0} workers`;
  const queue = currentQueue();
  $("signalQueue").textContent = queue ? queue.name : "-";
  $("signalBacklog").textContent = backlog;
  $("signalWorkers").textContent = metrics.workers_online || 0;
  $("signalUpdated").textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const points = (metrics.throughput || []).slice().reverse();
  const max = Math.max(1, ...points.map((p) => p.count));
  $("throughputBars").innerHTML = points.length
    ? points.map((p) => `<div class="bar" style="height:${28 + (p.count / max) * 200}px"><span>${p.count}</span></div>`).join("")
    : `<p class="message">No completed executions yet.</p>`;
}

function renderQueues() {
  $("queueList").innerHTML = state.queues.map((q) => {
    const stats = q.stats || {};
    return `<article class="queue-item">
      <div class="queue-row">
        <strong>${escapeHtml(q.name)}</strong>
        <span class="pill ${q.paused ? "warn" : "active"}">${q.paused ? "paused" : "active"}</span>
      </div>
      <div class="mini-stats">
        <span class="pill info">priority ${q.priority}</span>
        <span class="pill info">concurrency ${q.concurrency_limit}</span>
        <span class="pill">queued ${stats.queued || 0}</span>
        <span class="pill">running ${(stats.running || 0) + (stats.claimed || 0)}</span>
        <span class="pill ${stats.dead_letter ? "danger" : ""}">dead ${stats.dead_letter || 0}</span>
      </div>
    </article>`;
  }).join("");
  const selected = currentQueue();
  $("pauseButton").textContent = selected?.paused ? "Resume" : "Pause";
  $("queueToggleButton").textContent = selected?.paused ? "Resume Queue" : "Pause Queue";
}

function renderJobs(items = state.jobs) {
  const term = ($("jobSearch")?.value || "").trim().toLowerCase();
  const filtered = term ? items.filter((job) => {
    const queue = state.queues.find((q) => q.id === job.queue_id);
    return [
      `#${job.id}`,
      String(job.id),
      job.job_type,
      job.status,
      queue?.name,
      job.batch_id,
      job.idempotency_key,
    ].filter(Boolean).some((value) => String(value).toLowerCase().includes(term));
  }) : items;
  if (!filtered.length) {
    $("jobsTable").innerHTML = `<tr class="empty-row"><td colspan="7">No jobs match the current filters.</td></tr>`;
    return;
  }
  $("jobsTable").innerHTML = filtered.map((job) => {
    const queue = state.queues.find((q) => q.id === job.queue_id);
    const retryButton = job.status === "dead_letter" ? `<button class="secondary" onclick="retryJob(${job.id})">Retry</button>` : "";
    return `<tr>
      <td>#${job.id}</td>
      <td>${escapeHtml(job.job_type)}</td>
      <td><span class="status ${job.status}">${job.status}</span></td>
      <td>${escapeHtml(queue?.name || String(job.queue_id))}</td>
      <td>${job.attempts}</td>
      <td>${escapeHtml(job.run_at)}</td>
      <td><button class="secondary" onclick="selectJob(${job.id})">Inspect</button> ${retryButton}</td>
    </tr>`;
  }).join("");
}

async function selectJob(id) {
  state.selectedJobId = id;
  const data = await api(`/api/jobs/${id}`);
  $("selectedJobLabel").textContent = `Job #${id}`;
  $("logs").innerHTML = data.logs.map((log) => `<div class="log-line"><span>${escapeHtml(log.created_at)}</span><strong>${log.level}</strong><span>${escapeHtml(log.message)}</span></div>`).join("");
}

async function previewLatestJob() {
  if (state.selectedJobId || !state.jobs.length) return;
  await selectJob(state.jobs[0].id);
}

function renderWorkers(items) {
  $("workerList").innerHTML = items.length ? items.map((worker) => `<article class="worker-item">
    <div class="worker-row">
      <strong>${escapeHtml(worker.name)}</strong>
      <span class="status ${worker.status === "online" ? "completed" : "scheduled"}">${worker.status}</span>
    </div>
    <div class="mini-stats">
      <span class="pill">${escapeHtml(worker.id)}</span>
      <span class="pill">active ${worker.active_jobs}/${worker.max_concurrency}</span>
      <span class="pill">${escapeHtml(worker.last_heartbeat_at)}</span>
    </div>
  </article>`).join("") : `<p class="message">No workers have registered.</p>`;
}

function renderDeadLetters(items) {
  $("deadLetters").innerHTML = items.length ? items.map((item) => `<article class="dead-item">
    <div class="queue-row"><strong>Job #${item.job_id}</strong><button class="secondary" onclick="retryJob(${item.job_id})">Retry</button></div>
    <p>${escapeHtml(item.final_error)}</p>
  </article>`).join("") : `<p class="message">No dead-letter jobs.</p>`;
}

function fillQueueForm() {
  const q = currentQueue();
  if (!q) return;
  const form = $("queueForm");
  form.name.value = q.name;
  form.priority.value = q.priority;
  form.concurrency_limit.value = q.concurrency_limit;
  form.rate_limit_per_minute.value = q.rate_limit_per_minute || "";
}

function currentQueue() {
  return state.queues.find((q) => q.id === Number(state.selectedQueueId));
}

async function submitJob(event) {
  event.preventDefault();
  const payload = JSON.parse($("payload").value || "{}");
  const body = {
    job_type: $("jobType").value,
    payload,
    mode: $("jobMode").value,
    delay_seconds: Number($("delaySeconds").value || 0),
    run_at: $("runAt").value || undefined,
    cron: $("cron").value || undefined,
  };
  await api(`/api/queues/${state.selectedQueueId}/jobs`, { method: "POST", body: JSON.stringify(body) });
  $("jobDialog").close();
  await refresh();
}

async function retryJob(id) {
  await api(`/api/jobs/${id}/retry`, { method: "POST", body: "{}" });
  showToast(`Job #${id} queued again`);
  await refresh();
}

async function runProbe() {
  const queue = currentQueue();
  if (!queue) return showToast("Select a queue first", true);
  const stamp = new Date().toISOString();
  const data = await api(`/api/queues/${queue.id}/jobs`, {
    method: "POST",
    body: JSON.stringify({
      job_type: "echo",
      payload: { source: "command-center", stamp },
      mode: "immediate",
      idempotency_key: `probe-${Date.now()}`,
    }),
  });
  state.selectedJobId = null;
  showToast(`Probe job #${data.item.id} queued`);
  await refresh();
}

async function createBatchJobs() {
  const queue = currentQueue();
  if (!queue) return showToast("Select a queue first", true);
  const data = await api(`/api/queues/${queue.id}/jobs/batch`, {
    method: "POST",
    body: JSON.stringify({
      batch_id: `ui-batch-${Date.now()}`,
      jobs: [
        { job_type: "echo", payload: { kind: "first-look", step: 1 } },
        { job_type: "sum", payload: { values: [3, 5, 8, 13] } },
        { job_type: "fail_until", payload: { failures_before_success: 1 } },
      ],
    }),
  });
  state.selectedJobId = null;
  showToast(`${data.jobs.length} batch jobs queued`);
  await refresh();
}

async function retryAllDeadLetters() {
  if (!state.deadLetters.length) return showToast("No dead-letter jobs");
  for (const item of state.deadLetters) {
    await api(`/api/jobs/${item.job_id}/retry`, { method: "POST", body: "{}" });
  }
  state.selectedJobId = null;
  showToast(`${state.deadLetters.length} dead-letter jobs queued`);
  await refresh();
}

async function copyApiCall() {
  const queue = currentQueue();
  if (!queue) return showToast("Select a queue first", true);
  const command = [
    "curl -X POST http://127.0.0.1:8080/api/queues/" + queue.id + "/jobs",
    "  -H \"Authorization: Bearer " + state.token + "\"",
    "  -H \"Content-Type: application/json\"",
    "  -d '{\"job_type\":\"echo\",\"payload\":{\"message\":\"hello from api\"},\"mode\":\"immediate\"}'",
  ].join(" \\\n");
  try {
    await navigator.clipboard.writeText(command);
    showToast("API call copied");
  } catch {
    showToast("Clipboard unavailable", true);
  }
}

async function toggleQueue() {
  const q = currentQueue();
  if (!q) return showToast("Select a queue first", true);
  await api(`/api/queues/${q.id}/${q.paused ? "resume" : "pause"}`, { method: "POST", body: "{}" });
  showToast(`${q.name} ${q.paused ? "resumed" : "paused"}`);
  await refresh();
}

function showToast(message, isError = false) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.add("visible");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => toast.classList.remove("visible"), 2600);
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" }[ch]));
}

$("loginButton").addEventListener("click", () => login(false));
$("registerButton").addEventListener("click", () => login(true));
$("logoutButton").addEventListener("click", () => {
  localStorage.removeItem("scheduler.token");
  state.token = null;
  bootstrap();
});
$("refreshButton").addEventListener("click", refresh);
$("projectSelect").addEventListener("change", async (event) => {
  state.selectedProjectId = Number(event.target.value);
  state.selectedQueueId = null;
  await refresh();
});
$("queueSelect").addEventListener("change", (event) => {
  state.selectedQueueId = Number(event.target.value);
  fillQueueForm();
});
$("statusFilter").addEventListener("change", refresh);
$("jobSearch").addEventListener("input", () => renderJobs());
$("newJobButton").addEventListener("click", () => $("jobDialog").showModal());
$("submitJobButton").addEventListener("click", submitJob);
$("pauseButton").addEventListener("click", toggleQueue);
$("queueToggleButton").addEventListener("click", toggleQueue);
$("probeButton").addEventListener("click", runProbe);
$("batchButton").addEventListener("click", createBatchJobs);
$("retryAllButton").addEventListener("click", retryAllDeadLetters);
$("curlButton").addEventListener("click", copyApiCall);
$("queueForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.target;
  await api(`/api/queues/${state.selectedQueueId}`, {
    method: "PATCH",
    body: JSON.stringify({
      name: form.name.value,
      priority: Number(form.priority.value),
      concurrency_limit: Number(form.concurrency_limit.value),
      rate_limit_per_minute: form.rate_limit_per_minute.value ? Number(form.rate_limit_per_minute.value) : null,
    }),
  });
  await refresh();
});
document.querySelectorAll(".nav-button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".nav-button").forEach((node) => node.classList.remove("active"));
    document.querySelectorAll(".view").forEach((node) => node.classList.remove("active"));
    button.classList.add("active");
    $(`${button.dataset.view}View`).classList.add("active");
    $("pageTitle").textContent = button.textContent === "Overview" ? "Queue Health" : button.textContent;
  });
});

bootstrap().catch((error) => {
  localStorage.removeItem("scheduler.token");
  state.token = null;
  $("authMessage").textContent = error.message;
  bootstrap();
});
