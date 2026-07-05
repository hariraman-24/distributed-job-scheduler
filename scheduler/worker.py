from __future__ import annotations

import signal
import threading
import time
import traceback
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path

from . import db
from .executors import ExecutorRegistry, default_registry
from .repository import SchedulerRepository


class WorkerRuntime:
    def __init__(
        self,
        db_path: str | Path,
        name: str,
        concurrency: int = 4,
        poll_interval: float = 1.0,
        heartbeat_interval: float = 5.0,
        registry: ExecutorRegistry | None = None,
    ) -> None:
        self.db_path = db_path
        self.name = name
        self.concurrency = concurrency
        self.poll_interval = poll_interval
        self.heartbeat_interval = heartbeat_interval
        self.registry = registry or default_registry()
        self.stop_event = threading.Event()
        self.worker_id: str | None = None
        self._active: dict[Future, int] = {}
        self._lock = threading.Lock()

    def run_forever(self) -> None:
        conn = db.connect(self.db_path)
        db.init_db(conn)
        repo = SchedulerRepository(conn)
        worker = repo.register_worker(self.name, self.concurrency)
        self.worker_id = worker["id"]
        self._install_signal_handlers()
        heartbeat = threading.Thread(target=self._heartbeat_loop, name=f"{self.name}-heartbeat", daemon=True)
        heartbeat.start()
        with ThreadPoolExecutor(max_workers=self.concurrency, thread_name_prefix=self.name) as executor:
            try:
                while not self.stop_event.is_set():
                    repo.materialize_due_schedules()
                    repo.requeue_expired_claims()
                    self._retire_finished()
                    available = self.concurrency - self.active_count
                    if available > 0:
                        for job in repo.claim_jobs(self.worker_id, available):
                            future = executor.submit(self._execute_job, job["id"])
                            with self._lock:
                                self._active[future] = job["id"]
                    time.sleep(self.poll_interval)
            finally:
                self.stop_event.set()
                repo.heartbeat_worker(self.worker_id, self.active_count, self.concurrency)
                for future in list(self._active):
                    future.result()
                repo.stop_worker(self.worker_id)
                conn.close()

    @property
    def active_count(self) -> int:
        with self._lock:
            return sum(1 for future in self._active if not future.done())

    def shutdown(self) -> None:
        self.stop_event.set()

    def _execute_job(self, job_id: int) -> None:
        conn = db.connect(self.db_path)
        repo = SchedulerRepository(conn)
        execution = None
        try:
            execution = repo.start_execution(job_id, self.worker_id or "unknown")
            job = repo.get_job(job_id)

            def log(level: str, message: str, metadata: dict | None = None) -> None:
                repo.add_log(job_id, execution["id"], level, message, metadata)

            result = self.registry.execute(job, execution, log)
            repo.complete_execution(execution["id"], result)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            if execution is not None:
                repo.fail_execution(execution["id"], error)
                repo.add_log(job_id, execution["id"], "debug", "Worker traceback", {"traceback": traceback.format_exc()})
        finally:
            conn.close()

    def _heartbeat_loop(self) -> None:
        while not self.stop_event.wait(self.heartbeat_interval):
            if not self.worker_id:
                continue
            conn = db.connect(self.db_path)
            try:
                SchedulerRepository(conn).heartbeat_worker(self.worker_id, self.active_count, self.concurrency)
            finally:
                conn.close()

    def _retire_finished(self) -> None:
        with self._lock:
            finished = [future for future in self._active if future.done()]
            for future in finished:
                future.result()
                self._active.pop(future, None)

    def _install_signal_handlers(self) -> None:
        try:
            signal.signal(signal.SIGINT, lambda *_: self.shutdown())
            signal.signal(signal.SIGTERM, lambda *_: self.shutdown())
        except ValueError:
            pass
