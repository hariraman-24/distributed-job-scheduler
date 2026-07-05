from __future__ import annotations

import json
import mimetypes
import re
import time
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs, urlparse

from . import db
from .errors import AppError, AuthError, ValidationError, NotFoundError
from .repository import SchedulerRepository
from .security import create_token, make_secret, verify_token

HandlerFunc = Callable[["RequestContext"], Any]


@dataclass
class Route:
    method: str
    pattern: re.Pattern[str]
    handler: HandlerFunc
    auth: bool = True


@dataclass
class RequestContext:
    request: BaseHTTPRequestHandler
    repo: SchedulerRepository
    body: dict[str, Any]
    query: dict[str, list[str]]
    params: dict[str, str]
    user: dict[str, Any] | None

    def q(self, name: str, default: Any = None) -> Any:
        values = self.query.get(name)
        return values[0] if values else default


class RateLimiter:
    def __init__(self, limit: int = 180, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = {}

    def allow(self, key: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds
        hits = [value for value in self._hits.get(key, []) if value >= window_start]
        if len(hits) >= self.limit:
            self._hits[key] = hits
            return False
        hits.append(now)
        self._hits[key] = hits
        return True


class SchedulerHTTPServer(ThreadingHTTPServer):
    def __init__(self, address, db_path: str | Path, secret: str | None = None) -> None:
        super().__init__(address, SchedulerRequestHandler)
        self.db_path = db_path
        self.secret = secret or make_secret()
        self.rate_limiter = RateLimiter()


class SchedulerRequestHandler(BaseHTTPRequestHandler):
    server_version = "SchedulerHTTP/0.1"
    routes: list[Route] = []

    def do_GET(self) -> None:
        self._dispatch()

    def do_POST(self) -> None:
        self._dispatch()

    def do_PATCH(self) -> None:
        self._dispatch()

    def do_OPTIONS(self) -> None:
        self._send_json({"ok": True})

    def log_message(self, fmt: str, *args) -> None:
        print(json.dumps({"level": "info", "event": "http_access", "message": fmt % args}))

    def _dispatch(self) -> None:
        try:
            if self.path == "/" or self.path.startswith("/static/"):
                self._serve_static()
                return
            client = self.client_address[0] if self.client_address else "unknown"
            if not self.server.rate_limiter.allow(client):
                raise AppError(429, "rate_limited", "Too many requests")
            parsed = urlparse(self.path)
            route, params = self._match_route(self.command, parsed.path)
            body = self._read_body()
            conn = db.connect(self.server.db_path)
            try:
                db.init_db(conn)
                repo = SchedulerRepository(conn)
                user = None
                if route.auth:
                    user = self._authenticate(repo)
                context = RequestContext(self, repo, body, parse_qs(parsed.query), params, user)
                result = route.handler(context)
                self._send_json(result)
            finally:
                conn.close()
        except AppError as exc:
            self._send_json(exc.to_dict(), status=exc.status)
        except Exception as exc:
            self._send_json(
                {"error": {"code": "internal_error", "message": "Unexpected server error", "details": {"type": type(exc).__name__, "message": str(exc)}}},
                status=500,
            )

    def _match_route(self, method: str, path: str) -> tuple[Route, dict[str, str]]:
        for route in self.routes:
            if route.method != method:
                continue
            match = route.pattern.fullmatch(path)
            if match:
                return route, match.groupdict()
        raise NotFoundError("Endpoint")

    def _read_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if not length:
            return {}
        raw = self.rfile.read(length)
        try:
            value = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValidationError("Request body must be valid JSON") from exc
        if not isinstance(value, dict):
            raise ValidationError("Request body must be a JSON object")
        return value

    def _authenticate(self, repo: SchedulerRepository) -> dict[str, Any]:
        header = self.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            raise AuthError()
        payload = verify_token(header.removeprefix("Bearer ").strip(), self.server.secret)
        return repo.get_user(int(payload["sub"]))

    def _send_json(self, payload: Any, status: int = 200) -> None:
        encoded = json.dumps(payload, separators=(",", ":"), default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
        self.end_headers()
        self.wfile.write(encoded)

    def _serve_static(self) -> None:
        root = Path(__file__).resolve().parent.parent / "web" / "static"
        parsed = urlparse(self.path)
        target = root / ("index.html" if parsed.path == "/" else parsed.path.removeprefix("/static/"))
        if not target.resolve().is_relative_to(root.resolve()) or not target.exists():
            raise NotFoundError("Static asset")
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(str(target))[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def route(method: str, pattern: str, auth: bool = True) -> Callable[[HandlerFunc], HandlerFunc]:
    def decorator(func: HandlerFunc) -> HandlerFunc:
        SchedulerRequestHandler.routes.append(Route(method, re.compile(pattern), func, auth))
        return func
    return decorator


@route("POST", r"/api/auth/register", auth=False)
def register(ctx: RequestContext) -> dict:
    body = ctx.body
    user = ctx.repo.create_user_with_org(
        _required(body, "email"),
        _required(body, "password"),
        body.get("display_name") or body.get("email", "User").split("@")[0],
        body.get("organization_name") or "Personal Organization",
    )
    return {"user": user, "token": create_token(user, ctx.request.server.secret)}


@route("POST", r"/api/auth/login", auth=False)
def login(ctx: RequestContext) -> dict:
    user = ctx.repo.authenticate(_required(ctx.body, "email"), _required(ctx.body, "password"))
    return {"user": user, "token": create_token(user, ctx.request.server.secret)}


@route("GET", r"/api/me")
def me(ctx: RequestContext) -> dict:
    return {"user": ctx.user}


@route("GET", r"/api/projects")
def projects(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_projects(ctx.user["id"])}


@route("POST", r"/api/projects")
def create_project(ctx: RequestContext) -> dict:
    organization_id = _first_org(ctx)
    project = ctx.repo.create_project(
        organization_id,
        _required(ctx.body, "name"),
        ctx.body.get("slug") or _slug(ctx.body["name"]),
        ctx.body.get("description", ""),
    )
    return {"item": project}


@route("GET", r"/api/projects/(?P<project_id>\d+)/queues")
def list_queues(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_queues(int(ctx.params["project_id"]))}


@route("POST", r"/api/projects/(?P<project_id>\d+)/queues")
def create_queue(ctx: RequestContext) -> dict:
    queue = ctx.repo.create_queue(
        int(ctx.params["project_id"]),
        _required(ctx.body, "name"),
        retry_policy_id=ctx.body.get("retry_policy_id"),
        priority=int(ctx.body.get("priority", 0)),
        concurrency_limit=int(ctx.body.get("concurrency_limit", 4)),
        rate_limit_per_minute=ctx.body.get("rate_limit_per_minute"),
        shard_count=int(ctx.body.get("shard_count", 1)),
    )
    return {"item": queue}


@route("PATCH", r"/api/queues/(?P<queue_id>\d+)")
def patch_queue(ctx: RequestContext) -> dict:
    return {"item": ctx.repo.update_queue(int(ctx.params["queue_id"]), ctx.body)}


@route("POST", r"/api/queues/(?P<queue_id>\d+)/pause")
def pause_queue(ctx: RequestContext) -> dict:
    return {"item": ctx.repo.set_queue_paused(int(ctx.params["queue_id"]), True)}


@route("POST", r"/api/queues/(?P<queue_id>\d+)/resume")
def resume_queue(ctx: RequestContext) -> dict:
    return {"item": ctx.repo.set_queue_paused(int(ctx.params["queue_id"]), False)}


@route("GET", r"/api/queues/(?P<queue_id>\d+)/stats")
def queue_stats(ctx: RequestContext) -> dict:
    return {"item": ctx.repo.queue_stats(int(ctx.params["queue_id"]))}


@route("GET", r"/api/projects/(?P<project_id>\d+)/retry-policies")
def retry_policies(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_retry_policies(int(ctx.params["project_id"]))}


@route("POST", r"/api/projects/(?P<project_id>\d+)/retry-policies")
def create_retry_policy(ctx: RequestContext) -> dict:
    body = ctx.body
    item = ctx.repo.create_retry_policy(
        int(ctx.params["project_id"]),
        _required(body, "name"),
        _required(body, "strategy"),
        int(body.get("max_attempts", 3)),
        int(body.get("base_delay_seconds", 5)),
        int(body.get("max_delay_seconds", 300)),
        int(body.get("jitter_percent", 0)),
    )
    return {"item": item}


@route("POST", r"/api/queues/(?P<queue_id>\d+)/jobs")
def create_job(ctx: RequestContext) -> dict:
    body = ctx.body
    item = ctx.repo.create_job(
        int(ctx.params["queue_id"]),
        body.get("job_type") or body.get("type") or "echo",
        body.get("payload") or {},
        mode=body.get("mode", "immediate"),
        run_at=body.get("run_at"),
        delay_seconds=body.get("delay_seconds"),
        cron=body.get("cron"),
        priority=body.get("priority"),
        idempotency_key=body.get("idempotency_key") or ctx.request.headers.get("Idempotency-Key"),
        batch_id=body.get("batch_id"),
        shard_key=body.get("shard_key"),
        dependencies=body.get("dependencies") or [],
        created_by=ctx.user["id"] if ctx.user else None,
    )
    return {"item": item}


@route("POST", r"/api/queues/(?P<queue_id>\d+)/jobs/batch")
def create_batch(ctx: RequestContext) -> dict:
    return ctx.repo.create_batch(
        int(ctx.params["queue_id"]),
        ctx.body.get("jobs") or [],
        ctx.body.get("batch_id"),
        ctx.user["id"] if ctx.user else None,
    )


@route("GET", r"/api/jobs")
def list_jobs(ctx: RequestContext) -> dict:
    return ctx.repo.list_jobs(
        project_id=_int_or_none(ctx.q("project_id")),
        queue_id=_int_or_none(ctx.q("queue_id")),
        status=ctx.q("status"),
        page=int(ctx.q("page", 1)),
        page_size=int(ctx.q("page_size", 50)),
    )


@route("GET", r"/api/jobs/(?P<job_id>\d+)")
def get_job(ctx: RequestContext) -> dict:
    job_id = int(ctx.params["job_id"])
    return {"item": ctx.repo.get_job(job_id), "executions": ctx.repo.list_executions(job_id), "logs": ctx.repo.list_job_logs(job_id)}


@route("GET", r"/api/jobs/(?P<job_id>\d+)/logs")
def job_logs(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_job_logs(int(ctx.params["job_id"]))}


@route("POST", r"/api/jobs/(?P<job_id>\d+)/retry")
def retry_job(ctx: RequestContext) -> dict:
    return {"item": ctx.repo.retry_dead_letter(int(ctx.params["job_id"]))}


@route("GET", r"/api/workers")
def workers(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_workers()}


@route("GET", r"/api/schedules")
def schedules(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_scheduled_jobs(_int_or_none(ctx.q("project_id")))}


@route("GET", r"/api/dead-letters")
def dead_letters(ctx: RequestContext) -> dict:
    return {"items": ctx.repo.list_dead_letters(_int_or_none(ctx.q("project_id")))}


@route("GET", r"/api/metrics/summary")
def metrics(ctx: RequestContext) -> dict:
    return ctx.repo.metrics_summary(_int_or_none(ctx.q("project_id")))


@route("GET", r"/openapi.json", auth=False)
@route("GET", r"/api/docs", auth=False)
def api_docs(ctx: RequestContext) -> dict:
    return {
        "openapi": "3.0.0",
        "info": {"title": "Distributed Job Scheduler API", "version": "0.1.0"},
        "paths": {
            "/api/auth/register": {"post": {"summary": "Create owner user, organization, and default project"}},
            "/api/auth/login": {"post": {"summary": "Exchange credentials for bearer token"}},
            "/api/projects": {"get": {"summary": "List projects"}, "post": {"summary": "Create project"}},
            "/api/projects/{project_id}/queues": {"get": {"summary": "List queues"}, "post": {"summary": "Create queue"}},
            "/api/queues/{queue_id}/jobs": {"post": {"summary": "Create immediate, delayed, scheduled, or recurring job"}},
            "/api/queues/{queue_id}/jobs/batch": {"post": {"summary": "Create a batch of jobs"}},
            "/api/jobs": {"get": {"summary": "Filter and paginate jobs"}},
            "/api/jobs/{job_id}": {"get": {"summary": "Inspect job, executions, and logs"}},
            "/api/jobs/{job_id}/retry": {"post": {"summary": "Retry a dead-letter job"}},
            "/api/workers": {"get": {"summary": "List worker heartbeats and capacity"}},
            "/api/metrics/summary": {"get": {"summary": "Queue, worker, throughput, and failure summary"}},
        },
    }


def make_server(db_path: str | Path, host: str, port: int, secret: str | None = None) -> SchedulerHTTPServer:
    return SchedulerHTTPServer((host, port), db_path, secret=secret)


def _required(body: dict[str, Any], name: str) -> Any:
    value = body.get(name)
    if value is None or value == "":
        raise ValidationError(f"{name} is required")
    return value


def _int_or_none(value: Any) -> int | None:
    return int(value) if value not in (None, "") else None


def _slug(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return text or "project"


def _first_org(ctx: RequestContext) -> int:
    row = ctx.repo.conn.execute(
        "SELECT organization_id FROM memberships WHERE user_id = ? ORDER BY created_at LIMIT 1",
        (ctx.user["id"],),
    ).fetchone()
    if row is None:
        raise ValidationError("User is not attached to an organization")
    return int(row["organization_id"])
