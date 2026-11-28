# Member 3 — Use Cases, Usability, Security, Performance & Risk Lead

Working notes and deliverable index for **Member 3 (Omama)**, following [project-guide.md](project-guide.md).

## Deliverables Checklist

- [x] **5×5 Risk register & numeric exit criteria** → [risk-register.md](risk-register.md), [reports/risk-matrix-5x5.png](../reports/risk-matrix-5x5.png) (8 product risks + 2 project risks scored 1–5 × 1–5)
- [x] **Two use case specifications** (every Main, Alternative & Exception flow automated in Playwright) → [UC-M3-1-make-sale-pos.md](use-cases/UC-M3-1-make-sale-pos.md), [UC-M3-2-void-sale-recovery.md](use-cases/UC-M3-2-void-sale-recovery.md)
- [x] **Playwright E2E automation (12 tests)** → [tests/team/e2e/test_e2e_workflows.py](../tests/team/e2e/test_e2e_workflows.py), [reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt), [results-m3.xml](../reports/e2e/results-m3.xml)
- [x] **Lighthouse & axe-core audits across Dashboard, Till & Void + Dashboard fix** → [accessibility-report.md](accessibility-report.md), [reports/accessibility/](../reports/accessibility/)
- [x] **Access matrix + 6 Playwright RBAC checks + 35 Django security checks** → [access-matrix.md](access-matrix.md), [test_playwright_access.py](../tests/team/security/test_playwright_access.py), [test_access_matrix.py](../tests/team/security/test_access_matrix.py)
- [x] **Dependency audit (`pip-audit`) & OWASP ZAP passive scan via Playwright proxy** → [security-report.md](security-report.md), [reports/security/](../reports/security/)
- [x] **k6 steady-state runs (1 VU ×2, 5 VUs ×2, 65s each) + crash failure-and-recovery test** → [performance-report.md](performance-report.md), [tests/team/perf/](../tests/team/perf/)
- [x] **Weekly progress, GQM hook & test completion report** → [weekly-progress.md](weekly-progress.md), [test-completion-report.md](test-completion-report.md)

## Quick Re-Run Commands (Windows PowerShell)

```powershell
$env:DEBUG="True"
# Member 3 Playwright E2E + Playwright RBAC access checks (18 tests)
.\.venv\Scripts\python.exe -m pytest tests/team/e2e/test_e2e_workflows.py tests/team/security/test_playwright_access.py -v

# Django RBAC, CSRF, security headers & login lockout (35 tests)
.\.venv\Scripts\python.exe -m pytest tests/team/security/test_access_matrix.py -v

# Accessibility audit (Lighthouse + axe-core across Dashboard, Till, Void)
.\.venv\Scripts\python.exe tools/run_accessibility_audit.py after

# k6 4x 65s load runs (1 VU x2, 5 VUs x2) & crash failure/recovery test
.\.venv\Scripts\python.exe tools/run_k6_load.py
.\.venv\Scripts\python.exe tests/team/perf/recovery_test.py

# OWASP ZAP 2.17.0 passive scan while Playwright tests run through proxy
.\.venv\Scripts\python.exe tools/run_zap_passive.py

# Dependency vulnerability audit
.\.venv\Scripts\python.exe -m pip_audit --local

# Regenerate 5x5 risk matrix PNG
.\.venv\Scripts\python.exe tools/make_risk_matrix.py
```
