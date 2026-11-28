"""
Run k6 steady-state load tests against an isolated seeded InventoryMS server:
  - 1 VU, 65s (Run 1 & Run 2)
  - 5 VUs, 65s (Run 1 & Run 2)

Saves raw k6 stdout/stderr logs, per-run JSON summaries, and an aggregated
comparison table at `reports/perf/k6-runs-summary.json`.
"""
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = BASE_DIR / "reports" / "perf"

RUNS = [
    {"name": "1vu-run1", "vus": 1, "duration": "65s"},
    {"name": "1vu-run2", "vus": 1, "duration": "65s"},
    {"name": "5vu-run1", "vus": 5, "duration": "65s"},
    {"name": "5vu-run2", "vus": 5, "duration": "65s"},
]


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    k6_exe = shutil.which("k6") or r"C:\Program Files\k6\k6.exe"
    if not Path(k6_exe).exists():
        raise RuntimeError("k6 binary not found")

    tmp_dir = Path(tempfile.mkdtemp(prefix="k6_db_"))
    db_path = tmp_dir / "k6.sqlite3"
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()
    env["DEBUG"] = "True"
    env["LOGIN_MAX_ATTEMPTS"] = "1000"
    env["SQLITE_PATH"] = str(db_path)

    py = sys.executable
    subprocess.run([py, "manage.py", "migrate", "--noinput"], cwd=BASE_DIR, env=env, check=True)
    subprocess.run([py, "manage.py", "seed_demo"], cwd=BASE_DIR, env=env, check=True)

    # Set ample stock so all 4 steady-state runs operate on identical data without stock depletion
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE store_item SET quantity = 50000 WHERE quantity > 0")
    conn.commit()
    conn.close()

    proc = subprocess.Popen(
        [py, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=BASE_DIR,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    all_summaries = []
    overall_rc = 0
    try:
        deadline = time.time() + 20
        while time.time() < deadline:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                    break
            except OSError:
                time.sleep(0.25)

        for cfg in RUNS:
            summary_json = REPORTS_DIR / f"k6-{cfg['name']}-summary.json"
            output_txt = REPORTS_DIR / f"k6-{cfg['name']}.txt"
            res = subprocess.run(
                [
                    k6_exe,
                    "run",
                    "--env",
                    f"BASE_URL={base_url}",
                    "--env",
                    f"VUS={cfg['vus']}",
                    "--env",
                    f"DURATION={cfg['duration']}",
                    "--summary-export",
                    str(summary_json),
                    str(BASE_DIR / "tests" / "team" / "perf" / "load_test.js"),
                ],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
            )
            output_txt.write_text((res.stdout or "") + "\n" + (res.stderr or ""), encoding="utf-8")
            if res.returncode != 0:
                overall_rc = res.returncode

            data = json.loads(summary_json.read_text(encoding="utf-8"))
            metrics = data.get("metrics", {})
            dur = metrics.get("http_req_duration", {})
            reqs = metrics.get("http_reqs", {})
            failed = metrics.get("http_req_failed", {})
            checks = metrics.get("checks", {})

            row = {
                "run": cfg["name"],
                "vus": cfg["vus"],
                "duration": cfg["duration"],
                "total_reqs": reqs.get("count", 0),
                "rps": round(reqs.get("rate", 0.0), 2),
                "avg_ms": round(dur.get("avg", 0.0), 2),
                "p95_ms": round(dur.get("p(95)", 0.0), 2),
                "fail_pct": round(failed.get("value", 0.0) * 100, 2),
                "checks_pass_pct": round(checks.get("value", 0.0) * 100, 2),
                "exit_code": res.returncode,
            }
            all_summaries.append(row)
            print(json.dumps(row))

        (REPORTS_DIR / "k6-runs-summary.json").write_text(
            json.dumps(all_summaries, indent=2), encoding="utf-8"
        )
        sys.exit(overall_rc)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
