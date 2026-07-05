from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class JobContext:
    job: dict[str, Any]
    execution: dict[str, Any]
    log: Callable[[str, str, dict[str, Any] | None], None]


JobHandler = Callable[[dict[str, Any], JobContext], dict[str, Any]]


class ExecutorRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, JobHandler] = {}

    def register(self, job_type: str, handler: JobHandler) -> None:
        self._handlers[job_type] = handler

    def execute(self, job: dict[str, Any], execution: dict[str, Any], log: Callable[[str, str, dict[str, Any] | None], None]) -> dict[str, Any]:
        handler = self._handlers.get(job["job_type"])
        if handler is None:
            raise RuntimeError(f"No executor registered for job type {job['job_type']}")
        return handler(job["payload"], JobContext(job=job, execution=execution, log=log))


def default_registry() -> ExecutorRegistry:
    registry = ExecutorRegistry()
    registry.register("echo", _echo)
    registry.register("sleep", _sleep)
    registry.register("sum", _sum)
    registry.register("fail", _fail)
    registry.register("fail_until", _fail_until)
    registry.register("http_request", _http_request)
    return registry


def _echo(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    context.log("info", "Echo payload processed", {"keys": sorted(payload.keys())})
    return {"echo": payload}


def _sleep(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    seconds = min(30.0, float(payload.get("seconds", 1)))
    context.log("info", "Sleeping", {"seconds": seconds})
    time.sleep(seconds)
    return {"slept_seconds": seconds}


def _sum(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    values = payload.get("values", [])
    if not isinstance(values, list):
        raise RuntimeError("values must be a list")
    total = sum(float(value) for value in values)
    context.log("info", "Summed values", {"count": len(values), "total": total})
    return {"total": total}


def _fail(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    raise RuntimeError(str(payload.get("message", "Intentional failure")))


def _fail_until(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    failures_before_success = int(payload.get("failures_before_success", 1))
    attempt = int(context.execution["attempt"])
    if attempt <= failures_before_success:
        raise RuntimeError(f"Intentional failure before success: attempt {attempt}")
    return {"attempt": attempt, "status": "recovered"}


def _http_request(payload: dict[str, Any], context: JobContext) -> dict[str, Any]:
    url = payload.get("url")
    if not url:
        raise RuntimeError("url is required")
    method = str(payload.get("method", "GET")).upper()
    body = payload.get("body")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=float(payload.get("timeout", 10))) as response:
        content = response.read(4096).decode("utf-8", errors="replace")
        return {"status": response.status, "body_preview": content}
