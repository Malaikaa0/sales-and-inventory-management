"""
Run axe-core (via Playwright) and Google Lighthouse accessibility/usability audits
against an isolated seeded InventoryMS server across the key workflow screens:
  - Dashboard (`/`)
  - Point of Sale / Till (`/transactions/new-sale/`)
  - Void Sale Confirmation (`/transactions/sale/<completed_pk>/void/`)
  - Plus axe-core on `/accounts/login/` and `/transactions/sales/`

Usage:
    python tools/run_accessibility_audit.py before
    python tools/run_accessibility_audit.py after
"""
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import requests
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = BASE_DIR / "reports" / "accessibility"


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start_server():
    tmp_dir = Path(tempfile.mkdtemp(prefix="a11y_db_"))
    db_path = tmp_dir / "a11y.sqlite3"
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()
    env["DEBUG"] = "True"
    env["LOGIN_MAX_ATTEMPTS"] = "1000"
    env["SQLITE_PATH"] = str(db_path)

    py = sys.executable
    subprocess.run([py, "manage.py", "migrate", "--noinput"], cwd=BASE_DIR, env=env, check=True)
    subprocess.run([py, "manage.py", "seed_demo"], cwd=BASE_DIR, env=env, check=True)

    # Pick a Completed sale pk for auditing the Void confirmation screen
    conn = sqlite3.connect(db_path)
    completed_pk = conn.execute("SELECT id FROM sales WHERE status = 'C' ORDER BY id DESC LIMIT 1").fetchone()[0]
    conn.close()

    proc = subprocess.Popen(
        [py, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=BASE_DIR,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return base_url, proc, tmp_dir, completed_pk
        except OSError:
            time.sleep(0.25)
    proc.kill()
    raise RuntimeError("Django server failed to start for accessibility audit.")


def _login_session_cookie(base_url, username="manager"):
    sess = requests.Session()
    r = sess.get(f"{base_url}/accounts/login/", timeout=10)
    m = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', r.text)
    if not m:
        raise RuntimeError("Could not find CSRF token on login page")
    resp = sess.post(
        f"{base_url}/accounts/login/",
        data={"username": username, "password": "demo-pass-123", "csrfmiddlewaretoken": m.group(1)},
        headers={"Referer": f"{base_url}/accounts/login/"},
        timeout=10,
    )
    resp.raise_for_status()
    sessionid = sess.cookies.get("sessionid")
    if not sessionid:
        raise RuntimeError("Login failed: no sessionid cookie")
    return sessionid


def run_axe(base_url, phase, completed_pk):
    screens = [
        ("login", "/accounts/login/", False),
        ("dashboard", "/", True),
        ("new-sale", "/transactions/new-sale/", True),
        ("void-sale", f"/transactions/sale/{completed_pk}/void/", True),
        ("sales-list", "/transactions/sales/", True),
    ]
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()

        logged_in = False
        axe = Axe()
        for name, path, needs_auth in screens:
            if needs_auth and not logged_in:
                page.goto(f"{base_url}/accounts/login/", wait_until="domcontentloaded")
                page.locator("#id_username").fill("manager")
                page.locator("#id_password").fill("demo-pass-123")
                page.locator("button[type='submit']").click()
                page.wait_for_url(f"{base_url}/**")
                logged_in = True
            page.goto(f"{base_url}{path}", wait_until="networkidle")
            res = axe.run(page)
            raw = res.response
            results[name] = {
                "url": path,
                "violations_count": len(raw.get("violations", [])),
                "passes_count": len(raw.get("passes", [])),
                "incomplete_count": len(raw.get("incomplete", [])),
                "violations": [
                    {
                        "id": v["id"],
                        "impact": v.get("impact"),
                        "description": v.get("description"),
                        "help": v.get("help"),
                        "nodes": [
                            {"target": n.get("target"), "html": n.get("html"), "failureSummary": n.get("failureSummary")}
                            for n in v.get("nodes", [])
                        ],
                    }
                    for v in raw.get("violations", [])
                ],
            }
        context.close()
        browser.close()

    out_path = REPORTS_DIR / f"axe-{phase}.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def _run_lighthouse_page(lh_cmd, env, url, out_prefix, headers_file):
    for attempt in range(3):
        chrome_profile = Path(tempfile.mkdtemp(prefix="lh_prof_"))
        chrome_flags = (
            "--headless --no-sandbox --disable-gpu --no-first-run "
            f"--disable-extensions --user-data-dir={chrome_profile}"
        )
        cmd = [
            lh_cmd,
            url,
            "--only-categories=accessibility,best-practices,performance,seo",
            "--output=json",
            "--output=html",
            f"--output-path={out_prefix}",
            f"--extra-headers={headers_file}",
            "--max-wait-for-load=45000",
            f"--chrome-flags={chrome_flags}",
            "--quiet",
        ]
        res = subprocess.run(cmd, env=env)
        shutil.rmtree(chrome_profile, ignore_errors=True)
        if res.returncode == 0:
            break
        if attempt == 2:
            raise subprocess.CalledProcessError(res.returncode, cmd)
        time.sleep(2.0)
    json_path = Path(f"{out_prefix}.report.json")
    data = json.loads(json_path.read_text(encoding="utf-8"))
    cats = data.get("categories", {})
    summary = {
        k: {
            "title": v.get("title"),
            "score": round((v.get("score") or 0) * 100),
        }
        for k, v in cats.items()
    }
    failing_a11y = [
        {
            "id": ref.get("id"),
            "title": data["audits"][ref["id"]].get("title"),
            "score": data["audits"][ref["id"]].get("score"),
        }
        for ref in cats.get("accessibility", {}).get("auditRefs", [])
        if ref.get("id") and data["audits"].get(ref["id"], {}).get("score") == 0
    ]
    return {"scores": summary, "failing_accessibility_audits": failing_a11y}


def run_lighthouse(base_url, sessionid, phase, completed_pk):
    lh_cmd = shutil.which("lighthouse") or shutil.which("lighthouse.cmd")
    if not lh_cmd:
        npm_bin = Path(os.environ.get("APPDATA", "")) / "npm" / "lighthouse.cmd"
        if npm_bin.exists():
            lh_cmd = str(npm_bin)
        else:
            raise RuntimeError("lighthouse CLI not found on PATH")

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    env = os.environ.copy()
    if Path(chrome_path).exists():
        env["CHROME_PATH"] = chrome_path

    headers_file = REPORTS_DIR / f"_lh_headers_{phase}.json"
    headers_file.write_text(json.dumps({"Cookie": f"sessionid={sessionid}"}), encoding="utf-8")

    pages = [
        ("dashboard", f"{base_url}/", REPORTS_DIR / f"lighthouse-dashboard-{phase}"),
        ("new-sale", f"{base_url}/transactions/new-sale/", REPORTS_DIR / f"lighthouse-new-sale-{phase}"),
        ("void-sale", f"{base_url}/transactions/sale/{completed_pk}/void/", REPORTS_DIR / f"lighthouse-void-{phase}"),
    ]
    lh_results = {}
    try:
        for name, url, prefix in pages:
            lh_results[name] = _run_lighthouse_page(lh_cmd, env, url, prefix, headers_file)
    finally:
        if headers_file.exists():
            headers_file.unlink()
    return lh_results


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("before", "after"):
        print("Usage: python tools/run_accessibility_audit.py <before|after>")
        sys.exit(2)
    phase = sys.argv[1]
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    base_url, proc, tmp_dir, completed_pk = _start_server()
    try:
        sessionid = _login_session_cookie(base_url, username="manager")
        axe_res = run_axe(base_url, phase, completed_pk)
        lh_res = run_lighthouse(base_url, sessionid, phase, completed_pk)
        summary = {"phase": phase, "axe": axe_res, "lighthouse": lh_res}
        (REPORTS_DIR / f"summary-{phase}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(
            json.dumps(
                {
                    "phase": phase,
                    "lighthouse": lh_res,
                    "axe_counts": {k: v["violations_count"] for k, v in axe_res.items()},
                },
                indent=2,
            )
        )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
