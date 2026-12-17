"""The product's own database (Postgres): what it was built to do, its releases, and the work it has handled.

DATABASE_URL names it. On start the backend creates its tables and loads this release's product.json into them,
so the database always matches the code that is running. The activity table is written by the harness while the
software works, and is never touched here. Without DATABASE_URL the backend serves product.json itself."""
import json
import os
import pathlib

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

HERE = pathlib.Path(__file__).parent


def url() -> str:
    return os.environ.get("DATABASE_URL", "")


def connect():
    return psycopg.connect(url(), row_factory=dict_row, connect_timeout=10)


def load_release(doc: dict) -> None:
    """Create the tables and replace what describes the product with this release's product.json."""
    with connect() as db:
        db.execute((HERE / "schema.sql").read_text())
        for table in ("product", "rules", "params", "decisions", "kinds", "releases"):
            db.execute(f"DELETE FROM {table}")
        db.execute("INSERT INTO product (id, client, summary, mold_version) VALUES (%s, %s, %s, %s)",
                   (doc["product_id"], doc.get("client"), doc.get("summary"), doc.get("mold_version")))
        for n, r in enumerate(doc.get("rules", [])):
            db.execute("INSERT INTO rules VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
                       (r["id"], r.get("text", ""), r.get("source"), n))
        for n, (k, v) in enumerate(doc.get("params", {}).items()):
            db.execute("INSERT INTO params VALUES (%s, %s, %s)", (k, Jsonb(v), n))
        for n, d in enumerate(doc.get("defaults", [])):
            db.execute("INSERT INTO decisions VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
                       (str(d.get("id") or n), d.get("decision"), d.get("reason"), n))
        for n, k in enumerate(doc.get("kinds", [])):
            db.execute("INSERT INTO kinds VALUES (%s, %s, %s) ON CONFLICT (kind) DO NOTHING", (k.get("kind"), k.get("work"), n))
        for n, r in enumerate(doc.get("releases", [])):
            db.execute("INSERT INTO releases VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                       (r["version"], r.get("mold_version"), r.get("checks_passed"), r.get("checks_total"),
                        r.get("bugs_caught"), r.get("bugs_planted"), r.get("commit"), r.get("run_id"),
                        Jsonb(r.get("known_gaps") or []), n))


def product() -> dict:
    with connect() as db:
        p = db.execute("SELECT * FROM product LIMIT 1").fetchone()
        rows = lambda q: db.execute(q).fetchall()  # noqa: E731
        return {
            "product_id": p["id"], "client": p["client"], "summary": p["summary"], "mold_version": p["mold_version"],
            "rules": rows("SELECT id, text, source FROM rules ORDER BY position"),
            "params": {r["name"]: r["value"] for r in rows("SELECT name, value FROM params ORDER BY position")},
            "defaults": rows("SELECT id, decision, reason FROM decisions ORDER BY position"),
            "kinds": rows("SELECT kind, work FROM kinds ORDER BY position"),
            "releases": [{**r, "commit": r.pop("commit_sha")} for r in rows(
                "SELECT version, mold_version, checks_passed, checks_total, bugs_caught, bugs_planted, commit_sha, "
                "run_id, known_gaps FROM releases ORDER BY position")],
            "activity": activity(db), "storage": "database"}


def activity(db=None, limit: int = 50) -> dict:
    own = db is None
    db = db or connect()
    try:
        by = {r["status"] or "unknown": r["n"] for r in
              db.execute("SELECT status, count(*) AS n FROM activity GROUP BY status").fetchall()}
        recent = db.execute("SELECT at, kind, subject, status, summary, version, seconds FROM activity "
                            "ORDER BY id DESC LIMIT %s", (limit,)).fetchall()
        return {"total": sum(by.values()), "by_status": by,
                "recent": [{**r, "at": r["at"].isoformat(timespec="seconds")} for r in recent]}
    finally:
        if own:
            db.close()
