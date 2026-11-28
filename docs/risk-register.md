# Risk register and exit criteria

**Owner:** Member 3 (Use cases, usability, security, performance).  
**Scope:** Two workflows sharing `Item.quantity` and `Customer.loyalty_points` — **W1 Make a sale** (`FR1`–`FR5`, `BR1`–`BR3`) and **W2 Void a sale** (`FR6`–`FR10`, `BR4`) as defined in [scope.md](scope.md).

## Scoring Scale (5 × 5 Matrix)

- **Likelihood (1–5):** `1` Rare · `2` Unlikely · `3` Possible · `4` Likely · `5` Almost Certain
- **Impact (1–5):** `1` Negligible · `2` Minor · `3` Moderate · `4` Major · `5` Critical
- **Risk Score (`L × I`, 1–25):**
  - **High (`15–25`):** Mandatory negative/boundary automation, transactional/RBAC checks, and release-gating exit criteria.
  - **Medium (`8–12`):** Automated functional + targeted security, accessibility, or load verification.
  - **Low (`1–6`):** Baseline smoke checks and monitoring.

![5x5 Risk Matrix](../reports/risk-matrix-5x5.png)

*(Generated via [tools/make_risk_matrix.py](../tools/make_risk_matrix.py).)*

---

## 1. Product risks (8)

| ID | Risk | Area / Workflow | L (1–5) | I (1–5) | Score | Level | Test technique & mitigation | Linked IDs / Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **PR-01** | **Stock corruption across shared workflows or retries:** Concurrent sales, overselling, voiding a sale twice, or double-posting a sale leaves `Item.quantity` inaccurate. | W1, W2 (`Item.quantity`) | 3 | 5 | **15** | **High** | Atomic transactions with `select_for_update()`, 100% in-scope unit branch coverage, API stock read-back after every valid/invalid call (`test_repeats.py`, `test_flow.py`), E2E stock read-back, crash recovery check. | FR2, FR3, FR6, FR9, BR1, BR4; `N2`, `N4` |
| **PR-02** | **Server-side pricing, tax, or loyalty point miscalculation:** Rounding errors, clamping 150% tax silently, negative balances on void, or client-tampered totals corrupt ledger/sale values. | W1, W2 (`Customer.loyalty_points`) | 3 | 5 | **15** | **High** | 100% statement/branch unit coverage on `transactions/services.py` and `loyalty.py`, MCC/MC-DC test pairs, Cosmic Ray mutation analysis (M1), API/E2E verification of server-computed totals and point reversals. | FR1, FR4, FR5, FR7, BR2, BR3; `docs/mcc-mcdc.md`, `N7` |
| **PR-03** | **Unauthorised access to void, exports, or admin actions:** Operatives (`cashier`), inactive users, or anonymous callers reach manager/admin views (`void`, `purchases`, `staff`, Excel exports) via direct URL or CSRF/session bypass. | W2 & RBAC (`accounts/permissions.py`) | 3 | 5 | **15** | **High** | Full role-by-endpoint access matrix; automated security tests (Django `Client` + Playwright browser access checks) covering `302`, `403`, inactive profile logout, and OWASP ZAP passive scan. | FR10, BR4; `tests/team/security/`, `reports/security/` |
| **PR-04** | **Invalid boundary or malformed input accepted or misreported:** Quantities outside `1..100000`, line counts > 200, tax outside `0..100`, booleans, or huge IDs cause misleading messages or 500 errors. | W1, W2 | 4 | 4 | **16** | **High** | OpenAPI 3-point BVA & EP test generation (M2, 111 generated cases), E2E rejected-value flows in POS and Void forms, unit boundary tests, defect logging (`N1`, `N2`, `N3`, `N5`, `N6`). | FR3, BR1, BR3, BR4; `tests/team/api/`, `tests/team/e2e/` |
| **PR-05** | **Keyboard and screen-reader accessibility barriers on core screens:** Missing table headers (`<th>`), low color contrast, or missing landmarks block keyboard-only cashiers or assistive technology users. | UI / Usability (`dashboard`, `sale_create`, `saledelete`, `login`) | 4 | 3 | **12** | **Medium** | Lighthouse + `axe-core` audits across Dashboard, New Sale (till), and Void pages; Playwright keyboard-only navigation tests; fix Dashboard defects (`DEF-01`–`DEF-03`) with before/after evidence. | `DEF-01`–`DEF-03`, `DEF-05`, `DEF-06`; `reports/accessibility/` |
| **PR-06** | **Performance degradation or lock contention under load:** Slow queries or SQLite file-level write locking under multi-cashier traffic elevate p95 latency or fail concurrent POSTs. | W1, Dashboard, Catalog search | 3 | 3 | **9** | **Medium** | k6 steady-state load runs (1 VU × 2 and 5 VUs × 2, `65s` each) measuring p95, RPS, and failure %, plus crash failure-and-recovery consistency test. | `DEF-04`; `tests/team/perf/`, `reports/perf/` |
| **PR-07** | **Security misconfiguration or vulnerable third-party packages:** Missing HTTP security headers (`CSP`, `X-Frame-Options`, `HttpOnly` cookies) or known CVEs in `requirements.txt` expose the deployment. | Platform / Dependencies | 2 | 4 | **8** | **Medium** | OWASP ZAP passive scan routed through Playwright workflow traffic (`reports/security/`), automated header/cookie checks, and `pip-audit` dependency vulnerability scan. | `InventoryMS/middleware.py`, `requirements.txt`; `reports/security/` |
| **PR-08** | **UI/UX friction or silent errors during checkout or void cancellation:** Unclear inline feedback, expired sessions returning confusing errors (`N8`), or stale cart state causes cashiers to double-submit or abandon sales. | W1, W2 UI | 2 | 3 | **6** | **Low** | End-to-end Playwright walkthroughs covering every main, alternative, and exception flow (including rejected values, cancellation, and post-void status checks) + Lighthouse Best Practices. | `docs/use-cases/UC-M3-*`, `N8`; `tests/team/e2e/` |

---

## 2. Project risks (2)

| ID | Risk | L (1–5) | I (1–5) | Score | Level | Mitigation & contingency |
| --- | --- | --- | --- | --- | --- | --- |
| **PJ-01** | **Cross-member integration & requirement ID drift across parallel branches:** Concurrent work across `area1-malaika`, `area2-Rehan`, and feature branches initially used mismatched draft vs. `scope.md` IDs and overlapping management docs. | 4 | 3 | **12** | **Medium** | Standardize all traceability, specs, and completion reports on [scope.md](scope.md) (`FR1`–`FR10`, `BR1`–`BR4`), keep member tests/reports in separate namespaces, and integrate via PRs into `area1-malaika`. |
| **PJ-02** | **Environment & database parity differences (Windows/Linux, SQLite vs. PostgreSQL):** Local testing runs on SQLite where `int32` overflow (`N2`) and write-lock contention (`DEF-04`) behave differently than production PostgreSQL. | 3 | 3 | **9** | **Medium** | Pin Python/Node/k6/ZAP tool versions, run isolated temp SQLite databases (`SQLITE_PATH`), verify `manage.py check` + CI on Linux (`ubuntu-latest`), and record PostgreSQL implications explicitly in defect RCAs. |

---

## 3. Exit criteria (release gate)

Owned by **Member 3** and referenced by [test-plan.md](test-plan.md). Release readiness is evaluated in [test-completion-report.md](test-completion-report.md) against these measurable criteria:

| Criterion ID | Target (Single Numeric Measure) | Linked Risk IDs |
| --- | --- | --- |
| **EC-1** | In-scope unit statement coverage = **100%** and branch coverage = **100%**, with Cosmic Ray mutation kill rate ≥ **95%** per module. | `PR-01`, `PR-02` |
| **EC-2** | Automated RBAC & security suite pass rate = **100%** (Django + Playwright access checks), OWASP ZAP High alerts = **0**, Critical/High `pip-audit` CVEs = **0**, and requirement traceability coverage = **100%**. | `PR-03`, `PR-04`, `PR-07` |
| **EC-3** | Playwright E2E use-case flow pass rate = **100%** across `UC-M3-1` & `UC-M3-2`, and fixed Dashboard screen Lighthouse Accessibility score = **100** with **0** `axe-core` violations. | `PR-05`, `PR-08` |
| **EC-4** | `k6` steady-state runs (1 VU × 2, 5 VUs × 2, ≥ 60s each) achieve `p(95)` ≤ **1500 ms** and HTTP failure rate ≤ **2.0%**, and crash recovery yields **0** orphan sales with **100%** stock reconciliation. | `PR-06`, `PR-01` |
| **EC-5** | Open **Critical** defects = **0**, and open unmitigated **Major** stock/financial integrity defects = **0** (any open Major defect such as `N2`, `N4`, or `N7` triggers **HOLD**). | `PR-01`, `PR-02`, `PR-04` |

**Release / Hold decision rule:** **GO (Release)** only when `EC-1` through `EC-5` all meet their numeric targets; otherwise **NO-GO (HOLD)**.
