# Test Completion Report

**Lead:** Member 3  
**Date:** 2026-11-28  
**System under test:** Sales and Inventory Management System (`InventoryMS`, baseline `baseline-v0`, integration branch `area1-malaika`)  
**Scope:** Workflows **W1 Make a sale** (`FR1`–`FR5`, `BR1`–`BR3`) and **W2 Void a sale** (`FR6`–`FR10`, `BR4`) sharing `Item.quantity` and `Customer.loyalty_points` ([scope.md](scope.md)).

---

## 1. Tested vs. Not Tested Summary

### 1.1 Executed Test Suites & Audits

| Suite / Activity | Owner | Executed | Passed | Failed | Evidence |
| --- | --- | --- | --- | --- | --- |
| Unit & white-box tests (`tests/team/unit`) | M1 | 222 | 222 | 0 | [test-plan.md](test-plan.md) §10, [mcc-mcdc.md](mcc-mcdc.md) |
| Static analysis (`SonarQube`) | M1 | 2 scans | Quality Gate `OK` (scoped) | 0 | [sonar-triage.md](sonar-triage.md) |
| Mutation testing (`Cosmic Ray`, 2 custom operators) | M1 | Final session | ≥ 97% kill rate | 17 equiv. remain | [mutation.md](mutation.md) |
| API & generated BVA/EP tests (`tests/team/api`) | M2 | 143 | 137 | 6* | [reports/api/run-baseline.txt](../reports/api/run-baseline.txt) |
| Playwright E2E — M2 use cases (`test_e2e_m2_use_cases.py`) | M2 | 18 | 16 | 2† | [reports/e2e/run-m2.txt](../reports/e2e/run-m2.txt) |
| Playwright E2E — M3 all UC flows (`test_e2e_workflows.py`) | **M3** | 12 | 12 | 0 | [reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt), [results-m3.xml](../reports/e2e/results-m3.xml) |
| Playwright RBAC checks (`test_playwright_access.py`) | **M3** | 6 | 6 | 0 | [access-matrix.md](access-matrix.md), [reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt) |
| Django RBAC, CSRF, header & lockout (`test_access_matrix.py`) | **M3** | 35 | 35 | 0 | [security-report.md](security-report.md) |
| `pip-audit` + OWASP ZAP 2.17.0 passive (via Playwright proxy) | **M3** | 2 scans | 0 CVEs / 0 High | 0 | [reports/security/](../reports/security/) |
| Lighthouse & `axe-core` (Dashboard before/after, Till, Void) | **M3** | 3 screens | Dashboard **100** / Void **100** | Till `96` (`DEF-06`) | [accessibility-report.md](accessibility-report.md) |
| `k6` steady load (1 VU ×2, 5 VUs ×2, 65s each) + crash recovery | **M3** | 4 + 1 | All thresholds & recovery PASS | 0 (1VU) / ≤1.35% (5VU) | [performance-report.md](performance-report.md) |

*\*M2 API failures correspond to logged defects `N1`, `N4`, `N5`, `N6` (`N1` fixed on PR `#11`).*  
*†M2 E2E failures correspond to logged defects `N7` (#8) and `N8` (#9).*

### 1.2 Explicitly Out of Scope (Not Tested Functionally)
- Receipt/invoice PDF rendering (`InventoryMS/pdf.py`), bills/invoice CRUD business calculations, Excel workbook formatting, and Azure/Terraform deployment (`docker`/`terraform`).

---

## 2. GQM Metrics

*(Note: Member 2 is completing defect density, requirements coverage over re-mapped `scope.md` IDs, and reopen rate via PR into this section.)*

| Goal | Metric | Target | Measured / Status |
| --- | --- | --- | --- |
| **G1: Workflow & logic correctness** | In-scope unit statement & branch coverage; mutation kill rate | 100% stmt/branch; ≥ 95% kill rate | **100%** stmt (`1031/1031`) & **100%** branch (`120/120`); **97%+** mutation kill rate |
| **G2: Requirements & defect quality** | Requirements coverage (`scope.md`); defect density; reopen rate | 100% mapped; tracked per KLOC; 0% reopen | **14** logged defects (`3` Major, `11` Minor, `0` Critical); **0** reopened; *M2 re-mapped coverage & defect density pending PR* |
| **G3: Usability & accessibility** | Fixed screen Lighthouse Accessibility & `axe-core` violations; UC flow pass rate | Lighthouse = 100, axe = 0 on fixed screen; 100% M3 E2E pass | Dashboard **95 → 100**, axe **1 → 0**; Void **100** / axe **0**; Till **96** (`DEF-06` open); **12/12** M3 E2E flows pass |
| **G4: Security assurance** | RBAC pass rate (Playwright + Django); ZAP High alerts; `pip-audit` CVEs | 100% pass; 0 High; 0 Critical/High CVEs | **6/6** Playwright + **35/35** Django security pass; **0** ZAP High alerts; **0** CVEs |
| **G5: Performance & resilience** | `k6` 1-VU & 5-VU `p(95)` and `fail %`; post-crash orphan sales | `p(95)` ≤ 1500 ms, `fail %` ≤ 2.0%; 0 orphan sales | 1 VU: `31.85–51.18 ms`, `0%` fail; 5 VU: `197.90–211.85 ms`, `0.71–1.35%` fail; recovery `2.49 s`, **0** orphans |

---

## 3. Open Defects & Deviations

From the master defect log ([defects/README.md](defects/README.md)): **14 logged defects** (`0` Critical, **3 Major**, `11` Minor):
- **Closed / Fixed (3):** `DEF-01` (#12), `DEF-02` (#13), `DEF-03` (#14) — fixed on `area1-malaika` (`6052421`).
- **Accepted (1):** `DEF-04` (#15) — SQLite write-lock contention under concurrent `5-VU` load (`1.35%` max fail); production uses PostgreSQL.
- **Open Major (3):**
  - **N2 (#2):** Purchase quantity accepts `2,147,483,648` (no `MaxValueValidator`, risks PostgreSQL `int32` overflow).
  - **N4 (#4):** Repeated identical `POST /transactions/new-sale/` creates duplicate sales and deducts stock twice (no idempotency key).
  - **N7 (#8):** POS till silently clamps 150% tax to 100% in `pos.js` instead of showing a validation error.
- **Open Minor (7):** `N1` (#1, fix in PR `#11`), `N3` (#3, deferred), `N5` (#5), `N6` (#6), `N8` (#9), `DEF-05` (#16), `DEF-06` (#19, Till placeholder/note contrast `3.16:1`/`3.28:1`).
- **Deviation:** `tests/team/perf/recovery_test.py` kills the Django process rather than injecting a database dependency test double, and production PostgreSQL overflow (`N2`) is reasoned from code rather than executed against a live Postgres server.

---

## 4. Residual Risk per Risk ID ([risk-register.md](risk-register.md))

| Risk ID | Initial Level (Score) | Mitigations Executed | Residual Risk | Status / Notes |
| --- | --- | --- | --- | --- |
| **PR-01** | High (15) | Atomic stock locks (`services.py`), 100% unit branches, M2 stock read-back, M3 crash recovery (`0` orphans) | **High** | **N2** (#2) and **N4** (#4) remain open and unfixed |
| **PR-02** | High (15) | 100% unit coverage + MC/DC + Cosmic Ray mutation (`97%`+) | **High** | **N7** (#8, silent 150% tax clamp in till) remains open |
| **PR-03** | High (15) | Access matrix, `6/6` Playwright RBAC, `35/35` Django checks, ZAP passive scan | **Low** | All role boundaries verified (`0` bypasses found) |
| **PR-04** | High (16) | 111 generated BVA/EP API tests, unit boundary tests, E2E rejected-value tests | **Medium** | `N1` fix in PR `#11`; `N5` (#5) and `N6` (#6) remain open (Minor) |
| **PR-05** | Medium (12) | Dashboard fixed (`DEF-01`–`DEF-03`, Lighthouse `100`); Void `100`; Till `96` | **Low–Medium** | `DEF-06` (#19, Till contrast) and `DEF-05` (#16, Login landmark) remain open |
| **PR-06** | Medium (9) | 4 × 65s `k6` runs (`p95 <= 211.85 ms`, `fail <= 1.35%`) + recovery (`2.49 s`) | **Low** | `DEF-04` (#15) accepted for SQLite; PostgreSQL used in prod |
| **PR-07** | Medium (8) | `pip-audit` (`0` CVEs), ZAP-via-Playwright (`0` High), header/cookie checks | **Low** | 5 Medium CSP alerts occur only on `DEBUG=True` 4xx pages |
| **PR-08** | Low (6) | 12/12 M3 + 16/18 M2 Playwright use-case flows passed | **Low** | `N8` (#9, logged-out till error message) remains open (Minor) |
| **PJ-01** | Medium (12) | `area1-malaika` integrated M1/M2/M3; ID alignment PR in progress by M2 | **Low** | Rehan's ID re-map & GQM PR remaining |
| **PJ-02** | Medium (9) | Pinned tooling, `SQLITE_PATH` isolation, CI workflow on `ubuntu-latest` | **Low** | Postgres overflow (`N2`) documented in RCA |

---

## 5. Exit Criteria Evaluation & Release / Hold Decision

### Decision: **HOLD (NO-GO for Production Release)**

Evaluated against the numeric exit criteria (`EC-1`–`EC-5`) defined in [risk-register.md](risk-register.md#3-exit-criteria-release-gate):

| Criterion | Linked Risks | Target | Actual | Met? |
| --- | --- | --- | --- | --- |
| **EC-1** | `PR-01`, `PR-02` | In-scope unit stmt/branch = **100%**; mutation kill rate ≥ **95%** | Stmt = **100%**, Branch = **100%**, Mutation ≥ **97%** | **PASS** |
| **EC-2** | `PR-03`, `PR-04`, `PR-07` | RBAC pass = **100%**; ZAP High = **0**; Crit/High CVEs = **0**; Traceability = **100%** | Playwright `6/6` + Django `35/35` (**100%**); ZAP High = **0**; CVEs = **0**; Traceability = **100%** | **PASS** |
| **EC-3** | `PR-05`, `PR-08` | UC-M3 E2E pass = **100%**; fixed screen Lighthouse Accessibility = **100** & axe = **0** | UC-M3 E2E = **12/12 (100%)**; Dashboard Lighthouse = **100**, axe = **0** | **PASS** |
| **EC-4** | `PR-06`, `PR-01` | 1-VU & 5-VU `k6` (≥60s) `p(95)` ≤ **1500 ms**, `fail %` ≤ **2.0%**; **0** orphan sales on crash | Max `p(95)` = **211.85 ms**, Max `fail %` = **1.35%**; Crash recovery = **0** orphans, **100%** stock match | **PASS** |
| **EC-5** | `PR-01`, `PR-02`, `PR-04` | Open Critical = **0**; Open unmitigated **Major** stock/financial integrity defects = **0** | Open Critical = **0**; **3 Major integrity defects remain open (`N2`, `N4`, `N7`)** | **FAIL (HOLD)** |

### Rationale & Conditions to Lift Hold
While unit coverage, mutation kill rate, RBAC security, accessibility remediation, and load/recovery performance all pass their numeric targets (`EC-1`–`EC-4`), **`EC-5` fails** because three Major defects affecting stock and financial integrity remain open (`N2` purchase `int32` overflow, `N4` duplicate sale on retry, and `N7` silent 150% tax clamp in the till).

**Required before shifting to GO:**
1. Fix Major defects **`N2`** (#2), **`N4`** (#4), and **`N7`** (#8) via tested PRs and confirm regression passes.
2. Complete Member 2's traceability re-map + GQM PR and merge the integration branch to `main` with active CI checks.
