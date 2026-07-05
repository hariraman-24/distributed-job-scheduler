from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import db
from .api import make_server
from .repository import SchedulerRepository
from .seed import seed_demo
from .worker import WorkerRuntime


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Distributed job scheduler")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Initialize the scheduler database")
    init.add_argument("--db", default="scheduler.db")
    init.add_argument("--seed", action="store_true")

    seed = sub.add_parser("seed", help="Create demo data")
    seed.add_argument("--db", default="scheduler.db")

    serve = sub.add_parser("serve", help="Run the REST API and dashboard")
    serve.add_argument("--db", default="scheduler.db")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    serve.add_argument("--secret", default=None)

    worker = sub.add_parser("worker", help="Run a worker process")
    worker.add_argument("--db", default="scheduler.db")
    worker.add_argument("--name", default="worker")
    worker.add_argument("--concurrency", type=int, default=4)
    worker.add_argument("--poll-interval", type=float, default=1.0)

    tick = sub.add_parser("tick", help="Materialize schedules and release dependency-blocked jobs once")
    tick.add_argument("--db", default="scheduler.db")

    args = parser.parse_args(argv)
    db_path = Path(args.db)

    if args.command == "init":
        conn = db.connect(db_path)
        db.init_db(conn)
        if args.seed:
            print(json.dumps(seed_demo(SchedulerRepository(conn)), indent=2))
        conn.close()
        print(f"Initialized {db_path}")
    elif args.command == "seed":
        conn = db.connect(db_path)
        db.init_db(conn)
        print(json.dumps(seed_demo(SchedulerRepository(conn)), indent=2))
        conn.close()
    elif args.command == "serve":
        conn = db.connect(db_path)
        db.init_db(conn)
        conn.close()
        server = make_server(db_path, args.host, args.port, secret=args.secret)
        print(f"Scheduler dashboard: http://{args.host}:{args.port}")
        print("Press Ctrl+C to stop")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
    elif args.command == "worker":
        WorkerRuntime(
            db_path,
            args.name,
            concurrency=args.concurrency,
            poll_interval=args.poll_interval,
        ).run_forever()
    elif args.command == "tick":
        conn = db.connect(db_path)
        db.init_db(conn)
        repo = SchedulerRepository(conn)
        materialized = repo.materialize_due_schedules()
        released = repo.release_unblocked_jobs()
        expired = repo.requeue_expired_claims()
        print(json.dumps({"materialized": len(materialized), "released": released, "expired_requeued": expired}, indent=2))
        conn.close()


if __name__ == "__main__":
    main()
