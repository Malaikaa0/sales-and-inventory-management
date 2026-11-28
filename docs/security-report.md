# Security Testing Report

**Owner:** Member 3  
**Scope:** Role-based access control (`accounts/permissions.py`), session/CSRF/header middleware (`accounts/middleware.py`, `InventoryMS/middleware.py`), dependency vulnerabilities (`requirements.txt`), and OWASP ZAP 2.17.0 passive scanning during live Playwright execution.  
**Evidence:** [access-matrix.md](access-matrix.md), [test_access_matrix.py](../tests/team/security/test_access_matrix.py), [test_playwright_access.py](../tests/team/security/test_playwright_access.py), [reports/security/](../reports/security/)

---

## 1. Automated Access Control & Hardening Checks

### 1.1 Playwright Browser Access Checks (6 / 6 PASSED)
Executed via `pytest tests/team/security/test_playwright_access.py -v` ([reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt)):
- See the 6-row decision table (`PW-AC-1` through `PW-AC-6`) in [access-matrix.md](access-matrix.md#automated-playwright-browser-access-checks-6-decisions), verifying Anonymous (`302`), Operative allowed (`200` till) & denied (`403` void, purchases, exports), and Executive allowed (`200` void, purchases) & denied (`403` staff directory).

### 1.2 Django Test Client RBAC, CSRF, Headers & Lockout Suite (35 / 35 PASSED)
Executed via `pytest tests/team/security/test_access_matrix.py -v`:
- Anonymous isolation (12 checks), `PEN`/`INA` forced logout via `ActiveProfileMiddleware` (2 checks), Operative `403` checks (14 checks), Executive `403` staff-admin checks (3 checks), Admin access (1 check), CSRF enforcement on `POST /transactions/new-sale/` & `/void/` (1 check), security headers check (1 check), and brute-force login lockout after `LOGIN_MAX_ATTEMPTS` (1 check).

---

## 2. Dependency Vulnerability Audit (`pip-audit`)

Command:
```powershell
.\.venv\Scripts\python.exe -m pip_audit --local --format json -o reports/security/pip-audit.json
```

**Packages audited & key versions:** Django `5.2.19`, WeasyPrint `70.0`, Pillow `13.0.0`, openpyxl `3.1.5`, whitenoise `6.12.0`, psycopg2-binary `2.9.13`, django-crispy-forms `2.7`, crispy-bootstrap5 `2026.9`, django-filter `26.2`, django-tables2 `3.0.1`, phonenumbers `9.0.44`, requests `2.34.2`.  
**Result:** **No known vulnerabilities found** (0 CVEs across all installed packages).  
**Observations:** All production packages are pinned in [requirements.txt](../requirements.txt) to recent patched releases; periodic `pip-audit` runs should remain part of release verification (`PR-07`).  
Evidence: [reports/security/pip-audit.json](../reports/security/pip-audit.json), [reports/security/pip-audit.txt](../reports/security/pip-audit.txt).

---

## 3. OWASP ZAP 2.17.0 Passive Scan (Via Playwright Proxy Traffic)

Executed [tools/run_zap_passive.py](../tools/run_zap_passive.py), which launched OWASP ZAP 2.17.0 in daemon mode and routed **all 18 Playwright E2E workflow tests (`test_e2e_workflows.py`) and Playwright RBAC tests (`test_playwright_access.py`)** directly through the ZAP HTTP proxy (`--proxy-bypass-list=<-loopback>,...`, 18 / 18 passed in `46.67s` in [zap-playwright-run.txt](../reports/security/zap-playwright-run.txt)).

- **Captured URLs:** `63`
- **Total passive alert instances:** `80`

### Summary (`reports/security/zap-passive-summary.json`)

| Risk | Unique Alerts | Instances | Triage & Corroboration |
| --- | --- | --- | --- |
| **High** | **0** | **0** | None |
| **Medium** | **1** | **5** | `Content Security Policy (CSP) Header Not Set` (CWE-693) — occurred **only on the 5 `403 Forbidden` responses** triggered by Playwright RBAC negative tests (`/transactions/sale/123/void/`, `/sale/1/void/`, `/purchases/`, `/sales/export/`, `/accounts/profiles/`) because `InventoryMS/middleware.py:32` intentionally omits CSP when `settings.DEBUG and response.status_code >= 400`. All `200` HTML responses carried strict CSP. |
| **Low** | **2** | **45** | 1) `Server Leaks Version Information` (38 instances, CWE-497) — Django dev `WSGIServer/0.2` header; mitigated in production by `gunicorn` + reverse proxy.<br>2) `X-Content-Type-Options Header Missing` (7 instances, CWE-693) — Django `DEBUG=True` static file view; mitigated in production by `WhiteNoise` + `SecurityMiddleware`. |
| **Informational** | **5** | **30** | Session management (`25`), auth request (`2`), comment in `dashboard.js` (`1`), modern web app (`1`), controllable attribute (`1` on login `?next=`). |

---

## 4. Security Controls Reviewed & Corroborated in Source

1. **Content Security Policy & Browser Hardening Headers (`InventoryMS/middleware.py` & `InventoryMS/settings.py:271-285`):**
   - `SecurityHeadersMiddleware` sets `Content-Security-Policy` (`default-src 'self'`, pinned CDN script/style hashes, `object-src 'none'`, `frame-ancestors 'none'`), `Permissions-Policy`, `Cross-Origin-Embedder-Policy: require-corp`, and `Cross-Origin-Resource-Policy: same-origin` on HTML responses, paired with `XFrameOptionsMiddleware` (`X-Frame-Options: DENY`).
   - **Corroborated by ZAP & `test_access_matrix.py`:** Zero CSP warnings on any `200` HTML page; only `DEBUG=True` `403` error pages omitted CSP per `InventoryMS/middleware.py:32`.
2. **Cookie Hardening & CSRF Enforcement (`InventoryMS/settings.py:262-264`, `transactions/views.py`, `static/js/pos.js:260`):**
   - `SESSION_COOKIE_HTTPONLY = True` and `CSRF_COOKIE_HTTPONLY = True` prevent client-side script exfiltration of session or CSRF tokens; POS reads the CSRF token from the DOM form field and sends `X-CSRFToken`.
   - **Corroborated by ZAP & `test_access_matrix.py`:** `test_csrf_enforced_on_sale_and_void_posts` confirms `403` when CSRF is absent, and ZAP recorded `HttpOnly` session cookies with zero CSRF-missing alerts on state-changing forms.
3. **RBAC + Immediate Profile Revocation (`accounts/permissions.py`, `accounts/middleware.py:8-27`):**
   - `RoleRequiredMixin`, `ManagerRequiredMixin`, `@role_required`, and `@capability_required` enforce least privilege across W1 (`OPERATIVE`), W2 void (`EXECUTIVE`), and staff admin (`ADMIN`). `ActiveProfileMiddleware` immediately logs out any authenticated session whose profile is no longer Active (`PEN` / `INA`).
   - **Corroborated by Playwright & Django suites:** 6/6 Playwright RBAC tests + 35/35 Django security tests passed.

Evidence: [reports/security/zap-passive-report.html](../reports/security/zap-passive-report.html), [zap-passive-alerts.json](../reports/security/zap-passive-alerts.json), [zap-passive-summary.json](../reports/security/zap-passive-summary.json), [zap-playwright-run.txt](../reports/security/zap-playwright-run.txt).
