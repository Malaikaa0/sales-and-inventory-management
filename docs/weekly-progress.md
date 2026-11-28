# Weekly Progress Report

**Lead:** Member 3  
**Reporting period:** Week ending 2026-11-28 (Sprint / Project Delivery Week)  
**Integration branch:** `area1-malaika` ([project-guide.md](project-guide.md))

---

## 1. Progress Against Test Plan Schedule ([test-plan.md](test-plan.md) §6)

| Schedule Window | Planned Milestones | Actual Progress | Schedule Status |
| --- | --- | --- | --- |
| **Fri 27 Nov** | Baseline, folder structure, setup guide, initial unit tests (`M1`) | Done on schedule: `baseline-v0`, `project-guide.md`, unit tests started (`N1`–`N3` spotted). | **On schedule** |
| **Sat 28 Nov** | OpenAPI spec, generator, API tests, regeneration demo, test plan (`M2`); scope, risk register, E2E, a11y, security, perf (`M1`, `M3`) | Done: M1 achieved 100% in-scope coverage (`222` unit tests), Cosmic Ray mutation (`97%`+), SonarQube scans, CI gate (`PR #10`, `#11`, `#17`, `#18`); M2 completed OpenAPI, generator, `143` API + `18` E2E tests, `N1`–`N8` + RCA + Pareto; M3 completed `5×5` risk register, `12` UC-M3 E2E + `6` Playwright RBAC tests, Lighthouse/axe across 3 screens + Dashboard fix, ZAP-via-Playwright, `pip-audit`, `4×65s` k6 + recovery. | **On schedule** |
| **Sun 29 Nov** | Traceability alignment to `scope.md`, GQM defect density & reopen rate (`M2`), completion report review, final PDF + submission ZIP (`Group`) | In progress: M3 completion report & weekly report updated; M2 re-mapping traceability/spec to `scope.md` IDs and adding GQM defect density & reopen rate via PR; final PDF & ZIP assembly next. | **On track for Sunday** |

---

## 2. Status Summary by Area

| Area | Owner | Status | Key Outputs Completed | Open / Control Actions |
| --- | --- | --- | --- | --- |
| **Area 1: White-box, Static, Mutation, CI** | Member 1 (Malaika) | Complete (PR checks pending on `main`) | `222` unit tests (**100%** in-scope coverage), [mcc-mcdc.md](mcc-mcdc.md), [cfg-complexity.md](cfg-complexity.md), [sonar-triage.md](sonar-triage.md) + screenshots, [mutation.md](mutation.md) (`sqe_operators.py`), CI workflow + PRs `#10`, `#11`, `#17`, `#18`. | Add M1 three-point estimates/actuals; merge integration branch to `main` so GitHub Actions executes live PR runs. |
| **Area 2: API, Generator, Defect Lead** | Member 2 (Rehan) | Complete (ID re-map & GQM PR in progress) | `openapi/openapi.yaml`, deterministic generator (`111` cases), `143` API tests, `18` M2 E2E tests (`16/18` pass, `N7`/`N8`), `N1`–`N8` + `DEF-01`–`DEF-06` in [defects/README.md](defects/README.md), RCA (`N2`, `N4`), Pareto. | Re-map `traceability.md`, `openapi.yaml` `x-rule`, and `UC-M2-*` to `scope.md` IDs (`FR1`–`FR10`); add GQM defect density & reopen rate to `test-completion-report.md`; fill actual hours. |
| **Area 3: Use Cases, Usability, Security, Perf & Risk Lead** | **Member 3 (Omama)** | **Complete** | [risk-register.md](risk-register.md) (1–5 × 1–5 + [5×5 PNG](../reports/risk-matrix-5x5.png) + `EC-1`–`EC-5`), [UC-M3-1](use-cases/UC-M3-1-make-sale-pos.md) & [UC-M3-2](use-cases/UC-M3-2-void-sale-recovery.md) (`12` Playwright tests covering every flow), Lighthouse + `axe-core` on Dashboard/Till/Void (Dashboard `95 → 100`), [access-matrix.md](access-matrix.md) (`6` Playwright + `35` Django checks), `pip-audit` (`0` CVEs), ZAP passive scan via Playwright proxy (`0` High), `4×65s` k6 runs + crash recovery, [test-completion-report.md](test-completion-report.md). | Open PR into `area1-malaika` for final integration; coordinate with M2 on GQM metrics PR and final PDF assembly. |

---

## 3. Control Actions Taken During the Week

1. **Audit-driven gap closure (Sat 28 Nov):** After Member 2's audit ([audit-2026-11-28.md](audit-2026-11-28.md)) flagged missing 1–5 risk scoring, single-run 25s k6, single-screen Lighthouse, and partial UC-M3 flow automation, expanded Member 3's scope immediately to 4 × 65s steady-state k6 runs, 5×5 matrix visualization, 3-screen Lighthouse, 12 UC-M3 + 6 RBAC Playwright tests, and ZAP-via-Playwright proxy capture.
2. **Playwright-through-ZAP TLS bypass control:** Routing Chromium through ZAP initially blocked HTTPS CDN scripts (Select2/jQuery); resolved via `--proxy-bypass-list=<-loopback>,cdn.jsdelivr.net,code.jquery.com,cdnjs.cloudflare.com` so 100% of `127.0.0.1` app traffic still hits ZAP while CDNs load cleanly.
3. **Lighthouse headless stability:** Resolved intermittent `NO_NAVSTART` Chrome trace failures by giving each Lighthouse invocation an isolated `--user-data-dir` and 3-attempt retry in [run_accessibility_audit.py](../tools/run_accessibility_audit.py).
4. **Shared-record & defect triage alignment:** Linked Member 3 defects `DEF-01`–`DEF-06` into Member 2's master defect log ([defects/README.md](defects/README.md)) as GitHub Issues `#12`–`#16` and `#19`, closing `DEF-01`–`DEF-03`.

**GQM metrics (brief):**

- **GQM (computed by Member 2, 28 Nov):** defect density **4.0 defects/KLOC** (6 server-side defects, 1,502 lines of code); requirements coverage **100% tested**, **71.4% passing** with no open defect (10/14, after the N1 fix; it was 64.3% before); reopen rate **0/4 = 0%**. See [test-completion-report.md §2.1](test-completion-report.md#21-brief-gqm-metrics-defect-density-requirements-coverage-reopen-rate).

---

## 4. Effort Tracking (Member 3 — Hours)

Three-point estimate formula: `E = (O + 4M + P) / 6`.

| Task | O | M | P | E (hrs) | Actual (hrs) | Variance |
| --- | --- | --- | --- | --- | --- | --- |
| Risk register (1–5 × 1–5, 5×5 PNG) & numeric exit criteria | 1.0 | 1.5 | 3.0 | 1.67 | 1.75 | +0.08 |
| Two use cases (W1, W2) + 12 Playwright flow tests | 2.5 | 4.0 | 7.0 | 4.25 | 4.50 | +0.25 |
| Lighthouse + axe-core (Dashboard, Till, Void) & Dashboard fix | 1.5 | 2.5 | 4.5 | 2.67 | 3.00 | +0.33 |
| Access matrix + 6 Playwright + 35 Django checks + ZAP-via-PW + `pip-audit` | 2.0 | 3.5 | 6.0 | 3.67 | 4.00 | +0.33 |
| 4 × 65s k6 load runs + crash failure-and-recovery test | 1.5 | 3.0 | 5.0 | 3.08 | 3.00 | -0.08 |
| Weekly progress, completion report & audit remediation | 1.0 | 2.0 | 3.5 | 2.08 | 2.25 | +0.17 |
| **Total (Member 3)** | **9.5** | **16.5** | **29.0** | **17.42** | **18.50** | **+1.08** |
