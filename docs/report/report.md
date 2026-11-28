<div class="title-page" markdown="1">

# Software Quality Engineering Final Project

**SE3002 Software Quality Engineering, Final Project, Fall 2026**

**Section BSE-5A**

| Member | Roll number | Area |
| --- | --- | --- |
| Malaika | i243098 | Member 1: static analysis, white-box testing, mutation, CI |
| Rehan | i243012 | Member 2: API testing, test data generation, test management lead |
| Omama | i243007 | Member 3: use cases, usability, accessibility, security, performance |

**Date:** 29 November 2026

**Repository:** <https://github.com/Malaikaa0/sales-and-inventory-management>

System under test: Django Sales and Inventory Management System. Workflows: **Sale** and **Void sale**.

</div>

<div class="toc-placeholder"></div>


# 1. System and scope

**Status: agreed by all three members on 29 Nov 2026. Repository registered in the shared sheet (instructor-approved change to munuhee/sales-and-inventory-management).** Written from the source code and README by Member 1; status finalised by Member 2 on behalf of Member 1.

| | |
| --- | --- |
| System | Django Sales and Inventory Management System |
| Upstream | https://github.com/munuhee/sales-and-inventory-management |
| Team repository | https://github.com/Malaikaa0/sales-and-inventory-management |
| Licence | MIT |
| Baseline tag | `baseline-v0` |
| Baseline commit | `0733e7216e88168fe235cd29e3a37840be2ad3fe` |

The repository change to `munuhee/sales-and-inventory-management` was approved by the instructor; it is registered in the section's shared sheet ([scope.md](../scope.md)).

## 1.1 Workflows and shared records

| Workflow | Starting condition | User action | Expected outcome |
| --- | --- | --- | --- |
| W1 Make a sale | A signed-in Operative or higher, an existing customer, an item in stock | Choose the customer and items, enter tax, amount paid and optional points, submit | A Completed sale is saved, stock goes down, loyalty points change |
| W2 Void a sale | A signed-in Executive or higher, a Completed sale | Open the sale, enter a reason, confirm | The sale becomes Voided, stock and points are reversed |

| Record | W1 make sale | W2 void sale |
| --- | --- | --- |
| `Sale`, `SaleDetail` | Creates | Reads the lines, changes the status |
| `Item.quantity` | Reads and decreases | Increases |
| `Customer.loyalty_points` | Reads and changes | Reads and changes |
| `LoyaltyTransaction` | Adds earn and redeem rows | Adds a reversal row |

## 1.2 Functional requirements (scope.md)

| ID | Workflow | Requirement |
| --- | --- | --- |
| FR1 | W1 | The server works out prices, totals, tax and change from its own data. |
| FR2 | W1 | A completed sale reduces the stock of each item by the quantity sold. |
| FR3 | W1 | A sale for more than the available stock is rejected and nothing is saved. |
| FR4 | W1 | A customer can redeem loyalty points as a discount before tax. |
| FR5 | W1 | A sale earns loyalty points on the amount after discount and before tax. |
| FR6 | W2 | Voiding a sale returns its items to stock. |
| FR7 | W2 | Voiding a sale reverses its loyalty points, without taking the balance below zero. |
| FR8 | W2 | A voided sale is kept, with the time, user and reason. |
| FR9 | W2 | A sale cannot be voided twice. |
| FR10 | W2 | Only an Executive or Admin can void a sale. |

## 1.3 Business rules

| ID | Type | Rule |
| --- | --- | --- |
| BR1 | Boundary | A sale has 1 to 200 lines. Each line quantity is 1 to 100,000. The quantity of an item cannot exceed its stock. |
| BR2 | Decision | A redemption of R > 0 points is accepted only if loyalty is enabled, R is at least the minimum, R is within the balance and R is within the redeemable maximum. |
| BR3 | Boundary | Tax is 0 to 100 percent. The amount paid is not negative and is at least the grand total. |
| BR4 | State change | A sale goes from Completed to Voided only once. The request needs an Executive or Admin and a reason of 1 to 200 characters. |

## 1.4 Roles

| Role | Make a sale | Void a sale |
| --- | --- | --- |
| Operative | Allowed | Denied |
| Executive | Allowed | Allowed |

## 1.5 Setup, seed and reset

From the repository [README](../../README.md#setup-seed-and-reset) (test tools: `requirements-dev.txt` and `tools/generator/requirements.txt`; full steps in [project-guide.md](../project-guide.md) §1):

Windows PowerShell, from the project folder. `DEBUG` stays set only in the current window.

```powershell
$env:DEBUG="True"
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

To reset the SQLite database to fresh demo data, stop the server, then run:

```powershell
Remove-Item db.sqlite3
python manage.py migrate
python manage.py seed_demo
```

## 1.6 Tool versions (as recorded in the repository)

| Tool | Version | Source |
| --- | --- | --- |
| Python (CI) | 3.12 | `.github/workflows/ci.yml` |
| Django / weasyprint | 5.2.19 / 70.0 | `requirements.txt` |
| pytest / pytest-django / coverage / playwright / requests | 9.2.0 / 4.14.0 / 7.17.5 / 1.65.2 / 2.34.2 | `requirements-dev.txt` |
| PyYAML / requests / openapi-spec-validator / matplotlib / pytest-playwright / playwright | 6.0.4 / 2.34.2 / 0.9.0 / 3.11.2 / 0.10.0 / 1.65.2 | `tools/generator/requirements.txt` |
| SonarQube server | 26.11.0.134175 | `reports/sonar/server.json` |
| Cosmic Ray | 8.9.0 | `docs/mutation.md` |
| Lighthouse | 13.6.0 | `reports/accessibility/lighthouse-dashboard-after.report.json` |
| axe-core | **NOT AVAILABLE** (axe-core version is not recorded in the reports) | – |
| OWASP ZAP | 2.17.0 | `docs/security-report.md` |
| Grafana k6 | 2.4.0 | `docs/performance-report.md` |


# 2. Test plan, estimates, risks and exit criteria

The full test plan is [docs/test-plan.md](../test-plan.md) (lead: Member 2). It covers scope, the risk-based approach, roles, environment, test data, the schedule, entry, exit, suspension and resumption criteria, and project risks. The approach by risk level:

| Risk area | Level | Technique | Area |
| --- | --- | --- | --- |
| Stock corrupted by sale, void or repeats (shared record) | High | Integration tests with stock read back after every request; state transitions; repeated requests | API (M2) |
| Totals, tax, change and points wrong | High | Unit tests with 100% statement and branch coverage, MC/DC, mutation | Unit (M1) |
| Bad input accepted at the boundaries | High | EP + 3-point BVA generated from the OpenAPI spec | API (M2) |
| Unauthorised void or sale | High | Access matrix and automated access checks; ZAP passive scan | Security (M3), API (M2) |
| Cashier cannot complete or correct a sale | Medium | Use cases automated in Playwright, including a rejected value and keyboard navigation | E2E (M3, everyone) |
| Slow or failing under load | Medium | k6 load runs, one failure-and-recovery test | Performance (M3) |
| Hidden code defects | Medium | SonarQube metrics, cyclomatic complexity, CI quality gate | Static (M1) |

## 2.1 Entry, exit, suspension and resumption criteria

**Entry**
- The app installs from `requirements.txt`, migrates and seeds on a clean clone.
- The spec validates with openapi-spec-validator.
- The workflows and requirement IDs are agreed.

**Exit**
- Owned by Member 3; see the exit criteria in the [risk register](../risk-register.md) and the [test completion report](../test-completion-report.md).
- This plan expects at least these:
  - All planned API tests are run.
  - Every High risk has at least one passing or defect-linked test.
  - No open Critical defects.
  - All Major defects are triaged.

**Suspension**
- The server can't start, or the seed fails.
- More than 30% of a run fails for one cause that blocks further testing, such as login, CSRF or a fixture.
- A defect corrupts the test database.

**Resumption**
- The blocking cause is fixed or worked around.
- The database is reset.
- A smoke run passes: log in, one sale, one void.

## 2.2 Three-point estimates against actual effort

E = (O + 4M + P) / 6, in hours.

**Member 1 (Malaika):** **NOT AVAILABLE** (Member 1 three-point estimates and actual effort: none recorded; docs/area1-checklist.md lists the effort log as Missing)

**Member 2 (Rehan)**, [test-plan.md](../test-plan.md) §9:

| Task | O | M | P | E | Actual |
| --- | --- | --- | --- | --- | --- |
| OpenAPI specification | 1.5 | 3 | 5 | 3.08 | 0.75 |
| Generator (EP + 3-point BVA) | 2 | 4 | 7 | 4.17 | 1.25 |
| Regeneration demo (two constraints) | 0.5 | 1 | 2 | 1.08 | 0.6 |
| API and integration tests | 4 | 7 | 12 | 7.33 | 2.5 |
| Defects: rerun, log, triage | 1 | 2 | 4 | 2.17 | 1.25 |
| RCA for 2 major defects + Pareto chart | 1.5 | 3 | 5 | 3.08 | 0.75 |
| API coverage measurement | 0.5 | 1.5 | 3 | 1.58 | 0.5 |
| Test plan | 1 | 2 | 3.5 | 2.08 | 0.5 |
| Traceability matrix | 1 | 2 | 4 | 2.17 | 0.75 |
| Two use cases + Playwright automation | 3 | 5 | 9 | 5.33 | 1.5 |
| **Total** | **16** | **30.5** | **54.5** | **32.08** | **10.35** |

Actual effort is well below the estimate because the work was done with AI assistance (Claude Code). See [ai-use-record.md](../ai-use-record.md).

**Member 3 (Omama)**, [weekly-progress.md](../weekly-progress.md) §4:

| Task | O | M | P | E (hrs) | Actual (hrs) | Variance |
| --- | --- | --- | --- | --- | --- | --- |
| Risk register (1–5 × 1–5, 5×5 PNG) & numeric exit criteria | 1.0 | 1.5 | 3.0 | 1.67 | 1.75 | +0.08 |
| Two use cases (W1, W2) + 12 Playwright flow tests | 2.5 | 4.0 | 7.0 | 4.25 | 4.50 | +0.25 |
| Lighthouse + axe-core (Dashboard, Till, Void) & Dashboard fix | 1.5 | 2.5 | 4.5 | 2.67 | 3.00 | +0.33 |
| Access matrix + 6 Playwright + 35 Django checks + ZAP-via-PW + `pip-audit` | 2.0 | 3.5 | 6.0 | 3.67 | 4.00 | +0.33 |
| 4 × 65s k6 load runs + crash failure-and-recovery test | 1.5 | 3.0 | 5.0 | 3.08 | 3.00 | -0.08 |
| Weekly progress, completion report & audit remediation | 1.0 | 2.0 | 3.5 | 2.08 | 2.25 | +0.17 |
| **Total (Member 3)** | **9.5** | **16.5** | **29.0** | **17.42** | **18.50** | **+1.08** |

## 2.3 Risk register (Member 3)

Scored on a 1–5 likelihood × 1–5 impact scale. Full descriptions, techniques and depth: [risk-register.md](../risk-register.md).

![5 × 5 risk matrix](../../reports/risk-matrix-5x5.png)

**Product risks**

| ID | Risk | L | I | Score | Level |
| --- | --- | --- | --- | --- | --- |
| **PR-01** | Stock corruption across shared workflows or retries | 3 | 5 | **15** | **High** |
| **PR-02** | Server-side pricing, tax, or loyalty point miscalculation | 3 | 5 | **15** | **High** |
| **PR-03** | Unauthorised access to void, exports, or admin actions | 3 | 5 | **15** | **High** |
| **PR-04** | Invalid boundary or malformed input accepted or misreported | 4 | 4 | **16** | **High** |
| **PR-05** | Keyboard and screen-reader accessibility barriers on core screens | 4 | 3 | **12** | **Medium** |
| **PR-06** | Performance degradation or lock contention under load | 3 | 3 | **9** | **Medium** |
| **PR-07** | Security misconfiguration or vulnerable third-party packages | 2 | 4 | **8** | **Medium** |
| **PR-08** | UI/UX friction or silent errors during checkout or void cancellation | 2 | 3 | **6** | **Low** |

**Project risks**

| ID | Risk | L | I | Score | Level |
| --- | --- | --- | --- | --- | --- |
| **PJ-01** | Cross-member integration & requirement ID drift across parallel branches | 4 | 3 | **12** | **Medium** |
| **PJ-02** | Environment & database parity differences (Windows/Linux, SQLite vs. PostgreSQL) | 3 | 3 | **9** | **Medium** |

## 2.4 Exit criteria (release gate)

Owned by **Member 3** and referenced by [test-plan.md](../test-plan.md). Release readiness is evaluated in [test-completion-report.md](../test-completion-report.md) against these measurable criteria:

| Criterion ID | Target (Single Numeric Measure) | Linked Risk IDs |
| --- | --- | --- |
| **EC-1** | In-scope unit statement coverage = **100%** and branch coverage = **100%**, with Cosmic Ray mutation kill rate ≥ **95%** per module. | `PR-01`, `PR-02` |
| **EC-2** | Automated RBAC & security suite pass rate = **100%** (Django + Playwright access checks), OWASP ZAP High alerts = **0**, Critical/High `pip-audit` CVEs = **0**, and requirement traceability coverage = **100%**. | `PR-03`, `PR-04`, `PR-07` |
| **EC-3** | Playwright E2E use-case flow pass rate = **100%** across `UC-M3-1` & `UC-M3-2`, and fixed Dashboard screen Lighthouse Accessibility score = **100** with **0** `axe-core` violations. | `PR-05`, `PR-08` |
| **EC-4** | `k6` steady-state runs (1 VU × 2, 5 VUs × 2, ≥ 60s each) achieve `p(95)` ≤ **1500 ms** and HTTP failure rate ≤ **2.0%**, and crash recovery yields **0** orphan sales with **100%** stock reconciliation. | `PR-06`, `PR-01` |
| **EC-5** | Open **Critical** defects = **0**, and open unmitigated **Major** stock/financial integrity defects = **0** (any open Major defect such as `N2`, `N4`, or `N7` triggers **HOLD**). | `PR-01`, `PR-02`, `PR-04` |

**Release / Hold decision rule:** **GO (Release)** only when `EC-1` through `EC-5` all meet their numeric targets; otherwise **NO-GO (HOLD)**.


# 3. Traceability and requirements coverage

Full matrix with unit (M1), API (M2) and E2E (M2, M3) test names: [traceability.md](../traceability.md). Summary:

| ID | Requirement | Result | Defect |
| --- | --- | --- | --- |
| FR1 | The server works out prices, totals, tax and change from its own data | Pass | – |
| FR2 | A completed sale reduces the stock of each item by the quantity sold | **Fail** (API repeat) / E2E Pass | [N4](https://github.com/Malaikaa0/sales-and-inventory-management/issues/4) |
| FR3 | A sale for more than the available stock is rejected and nothing is saved | Pass, defect open | [N6](https://github.com/Malaikaa0/sales-and-inventory-management/issues/6) |
| FR4 | A customer can redeem loyalty points as a discount before tax | Pass | – |
| FR5 | A sale earns loyalty points on the amount after discount and before tax | Pass | – |
| FR6 | Voiding a sale returns its items to stock | Pass | – |
| FR7 | Voiding reverses loyalty points, without taking the balance below zero | Pass | – |
| FR8 | A voided sale is kept, with the time, user and reason | Pass (time/user/reason asserted only at unit level) | – |
| FR9 | A sale cannot be voided twice | Pass (W1: 302 + message, not 4xx) | – |
| FR10 | Only an Executive or Admin can void a sale | Pass | – |
| BR1 | Boundary: 1–200 lines, quantity 1–100,000, quantity ≤ stock | Pass (N1 fixed by PR #11; `run-after-fix.txt`) | [N1](https://github.com/Malaikaa0/sales-and-inventory-management/issues/1), closed |
| BR2 | Decision: redemption accepted only if enabled AND ≥ minimum AND ≤ balance AND ≤ redeemable maximum | **Fail** | [N5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5) |
| BR3 | Boundary: tax 0–100%; amount paid ≥ 0 and ≥ grand total | **Fail** (API and E2E) | [N5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5), [N7](https://github.com/Malaikaa0/sales-and-inventory-management/issues/8) |
| BR4 | State change: Completed → Voided only once; needs an Executive or Admin and a reason of 1–200 characters | Pass | – |

| Measure | Value |
| --- | --- |
| Requirements and rules (FR1–FR10, BR1–BR4) | 14 |
| Covered by at least one test | 14 / 14 = **100%** |
| Covered by unit, API and E2E tests | 14 / 14 = 100% |
| Passing with no open defect | **10 / 14 = 71.4%** after the N1 fix (FR2, BR2 and BR3 fail; FR3 passes with [N6](https://github.com/Malaikaa0/sales-and-inventory-management/issues/6) open). Before the fix: 9 / 14 = 64.3% |
| Roles check (not counted in the 14) | Fails E2E (N8) |

**Before and after the N1 fix.**

- Before the fix (`reports/api/run-baseline.txt`): 9 of 14 requirements passed with no open defect (64.3%).
- After PR [#11](https://github.com/Malaikaa0/sales-and-inventory-management/pull/11) (`reports/api/run-after-fix.txt`, on `main`): 10 of 14 (71.4%).
- Tested coverage stays at 14 of 14 (100%).


# 4. Member 1: static analysis, white-box testing, mutation and CI

## 4.1 SonarQube ([sonar-triage.md](../sonar-triage.md))

Scoped analysis of `accounts`, `store` and `transactions`; a whole-repository analysis is compared in the same document.

| Metric | Value | What it means | What it shows here |
| --- | --- | --- | --- |
| Lines of code | 4208 | Lines that are not blank or comments, all languages | The size the other figures refer to |
| Bugs | 6 | Code Sonar expects to behave wrongly | All are tables without headers in templates, not logic errors |
| Vulnerabilities | 13 | Code an attacker might exploit | All are the random generator in the demo data loader |
| Security hotspots | 0 | Sensitive code a person should review | None raised |
| Code smells | 1 | Code that is harder to maintain | Very few |
| Coverage | 100.0% | Lines and branches run by tests (1031 lines, 120 conditions) | Only for files in the [coverage scope](../scope.md#unit-coverage-scope) |
| Duplicated lines | 0.0% (0 blocks) | Share of lines repeated elsewhere | No duplicated blocks detected |
| Technical debt | 5 min | Estimated time to fix the code smells only | Bug fixes (12 min) and vulnerability fixes (130 min) are not part of it |
| Debt ratio | 0.0% | Debt compared with the estimated cost of writing the code | Negligible |
| Cyclomatic complexity | 446 | Number of independent paths, added up over the analysed code | A rough count of the test cases the logic needs |
| Cognitive complexity | 301 | How hard the code is to follow; nesting costs more | Compare functions rather than the total |

| Rating | Value | What decides it |
| --- | --- | --- |
| Reliability | C | The most severe bug: at least one Major |
| Security | C | The most severe vulnerability: at least one Major |
| Maintainability | A | The debt ratio |
| Security review | A | Share of hotspots reviewed; there are none to review |

Quality gate:

| Condition | Rule | Actual | Status |
| --- | --- | --- | --- |
| New bugs | above 0 fails | 0 | OK |
| New vulnerabilities | above 0 fails | 0 | OK |
| Coverage | below 90 fails | 100.0 | OK |
| Duplicated lines | above 3 fails | 0.0 | OK |
| Maintainability rating | worse than A fails | A | OK |

![SonarQube overview after the fixes](../../reports/sonar/screenshots/after-overview.png)

![SonarQube quality gate](../../reports/sonar/screenshots/after-quality-gate.png)

## 4.2 Control flow graphs and cyclomatic complexity ([cfg-complexity.md](../cfg-complexity.md))

| Function | Hand V(G) | Sonar cyclomatic | Sonar cognitive |
| --- | --- | --- | --- |
| `void_sale` | 6 | 9 | 8 |
| `create_sale` | 19 | 24 | 28 |
| `parse_lines` | not drawn | 10 | 10 |

> **Checked by Member 2 on behalf of Member 1** (Member 1 was ill), 28 Nov 2026, against `transactions/services.py` on `main` (after the D1 fix, `bccb9fe`). The decision points were recounted from the code with a Python `ast` script, using this document's own rule: one node per `if`, `for`, `except` and conditional expression, with an `and`/`or` condition kept in one node.
>
> | Function | Decisions in code (lines on `main`) | V(G) recomputed | Documented V(G) | Result |
> | --- | --- | --- | --- | --- |
> | `void_sale` | 5: `if` 179, `for` 182, `if` 187, `if` 191, conditional expression 199 | **6** | 6 | Matches |
> | `create_sale` | 18: `if` 77, 80, 83; `except` 89; `if` 98; `for` 103; `if` 105, 116, 117, 119, 121, 125; conditional expression 127; `if` 132; conditional expression 141; `for` 156; `if` 159, 164 | **19** | 19 | Matches |
>
> Differences found, not changed in the graphs below:
>
> 1. **Line numbers.** The D1 fix added 2 lines to `parse_lines`. Every line number in the node tables below is 2 lower than on `main`. For example, node 1 of `void_sale` (175–177) is now 177–179, and `create_sale` runs from line 69 to 169.
> 2. **Counting every boolean operand** (not part of this document's rule) gives `void_sale` 9 and `create_sale` 28, or 24 without the 4 comprehension loops. These equal SonarQube's 9 and 24, which supports the explanation under [Why the cyclomatic values differ](#why-the-cyclomatic-values-differ).
> 3. **Splitting the two compound conditions** (`net_points < 0 and …`, `tax_pct < 0 or tax_pct > 100`) into separate nodes would give 7 and 20. The document's choice of one node per condition is stated above and applied consistently.
>
> The graph drawings (nodes and edges) were compared with the code decision by decision. The independent paths were not re-executed.

## 4.3 Unit coverage

| | In scope | Whole project |
| --- | --- | --- |
| Statements | 1033 of 1033 (100%) | 1573 of 2082 (75.6%) |
| Branches | 122 of 122 (100%) | 142 of 306 (46.4%) |
| Combined, as `coverage.py` reports it | 100% | 71.8% |

Uncovered code in scope: none. Exclusions are justified in [scope.md](../scope.md#unit-coverage-scope).

## 4.4 MCC and MC/DC ([mcc-mcdc.md](../mcc-mcdc.md))

Critical decision: loyalty redemption (BR2).


| Condition | Meaning |
| --- | --- |
| C1 | Loyalty is enabled |
| C2 | R >= `min_redeem` |
| C3 | R <= customer balance |
| C4 | R <= `max_redeemable(balance, sub_total)` |


| Row | C1 | C2 | C3 | C4 | Enabled | Min | Balance | Bill | Expected result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | T | T | T | T | Yes | 10 | 100 | 100 | Accepted |
| R2 | T | F | T | T | Yes | 60 | 100 | 100 | Rejected: below minimum |
| R3 | T | T | T | F | Yes | 10 | 100 | 20 | Rejected: exceeds the bill |
| R4 | T | T | F | F | Yes | 10 | 30 | 100 | Rejected: not enough points |
| R5 | T | F | T | F | Yes | 60 | 100 | 20 | Rejected: below minimum |
| R6 | T | F | F | F | Yes | 60 | 30 | 100 | Rejected: below minimum |
| R7 | F | T | T | F | No | 10 | 100 | 100 | Rejected: not enabled |
| R8 | F | T | F | F | No | 10 | 30 | 100 | Rejected: not enabled |
| R9 | F | F | T | F | No | 60 | 100 | 100 | Rejected: not enabled |
| R10 | F | F | F | F | No | 60 | 30 | 100 | Rejected: not enabled |


| Condition | Pair | What changes | Outcome |
| --- | --- | --- | --- |
| C2 | R1 (TTTT) and R2 (TFTT) | Only C2 | Accepted to rejected |
| C4 | R1 (TTTT) and R3 (TTTF) | Only C4 | Accepted to rejected |
| C1 | None | | |
| C3 | None | | |


Decision tables DT1–DT6 for BR1–BR4 are in the same document.

## 4.5 Mutation testing ([mutation.md](../mutation.md))

| Session | Mutants | Killed | Survived | Kill rate | Raw results |
| --- | --- | --- | --- | --- | --- |
| Before the new tests | 608 | 494 | 114 | 81.2% | [before.summary.txt](../reports/mutation/before.summary.txt) |
| After the first new tests | 608 | 588 | 20 | 96.7% | [after.summary.txt](../reports/mutation/after.summary.txt) |
| Final | 608 | 591 | 17 | 97.2% | [final.summary.txt](../reports/mutation/final.summary.txt) |

| Module or operator | Killed | Kill rate | Survived |
| --- | --- | --- | --- |
| `accounts/permissions.py` | 79 of 83 | 95.2% | 4 |
| `store/models.py` | 85 of 86 | 98.8% | 1 |
| `transactions/loyalty.py` | 114 of 119 | 95.8% | 5 |
| `transactions/services.py` | 313 of 320 | 97.8% | 7 |
| `sqe/break-stock-rule` | 15 of 18 | 83.3% | 3 |
| `sqe/shift-business-limit` | 10 of 10 | 100.0% | 0 |

Custom operators:

| Operator | What it does | Business rule |
| --- | --- | --- |
| `shift-business-limit` | Moves `MAX_LINES`, `MAX_QTY_PER_LINE`, the tax limits 0 and 100, and `min_redeem` by +1 and -1 | BR1, BR2, BR3 |
| `break-stock-rule` | Drops one operand from an `and` chain, or flips the sign of an `adjust_stock` quantity | BR2, BR4, stock |

114 surviving mutants from the first session were analysed in groups. The killable ones were killed by `tests/team/unit/test_mutation_gaps.py`, and the 17 final survivors are argued equivalent in [mutation.md](../mutation.md).

## 4.6 CI quality gate ([ci.md](../ci.md), `.github/workflows/ci.yml`)

There are four required checks on every pull request: Lint, Tests and coverage, SonarQube quality gate, and Mutation testing. No step uses `continue-on-error` or `|| true`.

| Threshold | Value | Reason |
| --- | --- | --- |
| In-scope statement coverage | 100% | Measured 100%. The assignment asks for full statement coverage of business logic |
| In-scope branch coverage | 99% | Measured 100%. One branch of slack: 1 of 122 missed is 99.18% |
| Bugs, vulnerabilities (analysed folders, after the suppressions below) | 0 | A known bug or vulnerability should block a release until fixed or formally triaged |
| Sonar coverage | at least 90% | Floor for the same files; the stricter figure is checked by the test job |
| Duplicated lines | at most 3% | SonarQube's usual limit; measured 0% |
| Mutation kill rate, pull requests | at least 95% | Lowest per-file rate measured (95.2%, `permissions.py`), rounded down, so a change to any one file is judged fairly |
| Mutation kill rate, full run | at least 97% | Measured overall rate (97.2%), rounded down |

Runs on GitHub, including the fix PR [#11](https://github.com/Malaikaa0/sales-and-inventory-management/pull/11) going red then green and the blocked PR [#17](https://github.com/Malaikaa0/sales-and-inventory-management/pull/17):

| What | Commit | Conclusion | Run |
| --- | --- | --- | --- |
| #11, test only: the red run | `e2d1f1d` | failure. Tests and coverage, SonarQube failed; Lint, Mutation passed | [46158578375](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158578375) |
| #11, with the fix: the green run | `bccb9fe` | success, all four | [46158779876](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158779876) |
| #17, blocked change | `c482ada` | failure. Tests and coverage, Mutation failed; Lint, SonarQube passed | [46158780829](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158780829) |
| #17 after **Update branch** onto the new `main` | `343adbd` | failure. Tests and coverage (99.81% statements, 98.41% branches), Mutation (330 of 426, 77.5%) failed; Lint, SonarQube passed | [46162699895](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46162699895) |
| #10, last head before merging | `acbfefc` | success, all four | [46159501791](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46159501791) |
| #18, last head before merging | `78ea31a` | success, all four | [46159730536](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46159730536) |
| `main` after merging #10 | `49128aa` | success; full mutation 591 of 608 (97.2%) | [46160780007](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160780007) |
| `main` after merging #11 | `6755743` | success; full mutation 591 of 608 | [46160805452](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160805452) |
| `main` after merging #18 | `086d916` | success; full mutation 591 of 608 | [46160834242](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160834242) |

![PR #11 red: failing test first](../../reports/ci/pr11-red-failing-test.png)

![PR #11 green after the fix](../../reports/ci/pr11-green-after-fix.png)

![Blocked merge (required checks failing)](../../reports/ci/blocked-merge.png)

**Branch protection.** Branch protection on `main` is enabled (confirmed protected via the GitHub API on 29 Nov; settings read by Member 1 via the API on 28 Nov: 4 required checks, PR required, no approvals, no bypass, force pushes blocked). Current-settings screenshot not available because Member 1 was in hospital; `reports/ci/rule-with-approvals-earlier.png` shows an earlier version.

Screenshot of the current branch rule: **NOT AVAILABLE** (current branch-protection settings screenshot (Member 1 was in hospital; only reports/ci/rule-with-approvals-earlier.png, an earlier version, exists))


# 5. Member 2: API testing, test data generation and E2E

## 5.1 OpenAPI specification

[openapi/openapi.yaml](../../openapi/openapi.yaml) (OpenAPI 3.0.3) covers `POST /transactions/new-sale/`, `POST|GET /transactions/sale/{pk}/void/` and the supporting endpoints. It validates with openapi-spec-validator. `x-` extensions record the code's real behaviour, for example defaults, accepted forms, error messages and void outcomes, together with the requirement IDs from scope.md. Expected results follow the requirements and the agreed assumptions A1, A3, A4 and A5, not the code.

## 5.2 Generator (EP + 3-point BVA)

[tools/generator/generate.py](../../tools/generator/generate.py) reads the spec and writes [tools/generator/out/cases.json](../../tools/generator/out/cases.json): 111 deterministic cases (BVA min−δ, min, min+δ, max−δ, max, max+δ and nominal; EP classes one invalid value at a time).

| Endpoint | Technique | Cases |
| --- | --- | --- |
| `/transactions/new-sale/` | BVA | 29 |
| `/transactions/new-sale/` | EP | 67 |
| `/transactions/sale/{pk}/void/` | BVA | 8 |
| `/transactions/sale/{pk}/void/` | EP | 7 |

## 5.3 Regeneration demo (two constraints changed)

On branch `area2-Rehan-regen`, the quantity maximum changed from 100000 to 500 and the tax maximum from 100 to 50. The case IDs stay the same and 8 cases change value. Against the unchanged app, the two new `max+d` cases (501 and 50.01) fail as predicted. Evidence: `reports/api/regen-diff.txt` and `reports/api/run-regen.txt` on [area2-Rehan-regen](https://github.com/Malaikaa0/sales-and-inventory-management/tree/area2-Rehan-regen/reports/api).

## 5.4 API and integration tests (`tests/team/api/`)

These cover generated EP/BVA cases, rule rejections, invalid transitions (second void), repeated requests (no duplicates), read-back of the shared stock record after every success and rejection, and a cross-workflow flow (10 → sell 4 → 6 → reject 7 → void → 10).

| Run | Result | Evidence |
| --- | --- | --- |
| Baseline (before fixes, no xfail markers) | 6 failed, 137 passed in 92.46s (0:01:32) | `reports/api/run-baseline.txt` |
| After the N1 fix, on `main` (open defects marked strict xfail) | 138 passed, 5 xfailed in 114.73s (0:01:54) | `reports/api/run-after-fix.txt` |

## 5.5 API coverage ([api-coverage.md](../api-coverage.md))

| Criterion | Before (first measurement) | Now | % now |
| --- | --- | --- | --- |
| Paths | 6 / 6 | 6 / 6 | 100% |
| Operations | 7 / 8 | 8 / 8 | 100% |
| Parameters (path and query) | 4 / 5 | 5 / 5 | 100% |
| Request body fields sent | 12 / 12 | 12 / 12 | 100% |
| Request body fields partitioned (EP/BVA or valid/invalid) | 8 / 12 | 10 / 12 | 83% |
| Parameter values: generated EP/BVA cases run | 111 / 111 | 111 / 111 | 100% |
| Enum values asserted | 2 / 3 | 3 / 3 | 100% |
| Status codes per operation, asserted | 8 / 27 | 24 / 27 | 89% (100% of reachable) |
| Request content types | 3 / 3 | 3 / 3, plus a wrong type rejected | 100% |
| Response content types asserted | 5 / 8 | 8 / 8 | 100% |
| Response properties asserted | 11 / 25 | 25 / 25 | 100% |

## 5.6 Endpoint weaknesses (root cause, severity, fix)

| # | Weakness | Root cause | Severity | Fix |
| --- | --- | --- | --- | --- |
| N1 | Quantity above 100000 gets the "at least 1" message | Two bounds share one condition and one message (`services.py:61-62`) | Minor | Separate check and message for the upper bound |
| N2 | Purchase quantity has no upper limit; 2,147,483,648 accepted | `Purchase.quantity` has only `MinValueValidator(1)`. The 32-bit column limit on PostgreSQL was not considered | Major | `MaxValueValidator(100000)` on the model and form |
| N3 | Purchase form failure returns 200 | Standard Django `CreateView` re-renders the invalid form | Minor | Return 400 from `form_invalid` (or a JSON API) if API clients must use it |
| N4 | The same sale sent twice is recorded twice | No idempotency key or duplicate check; every POST creates a sale | Major | Idempotency key per checkout, with a unique constraint on `Sale` |
| N5 | `false` accepted as 0 for tax, amount paid and points | `value or 0` treats every falsy value as missing (`services.py:74,77,80`) | Minor | Default only `None`/`""`; reject `bool` before conversion |
| N6 | Item id above 2**63−1 gives 500 | `_int` has no upper bound; `pk__in` overflows SQLite and the catch-all handler returns 500 | Minor | Bound ids in `_int`/`parse_lines` and return the normal 400 |
| W1 | Void never returns 4xx: an already-voided sale gives 302 with a flash message, and an invalid form gives 200 | HTML form view: errors are sent as messages or a re-rendered form (`views.py:268-277`) | Minor | Return 409 for an already-voided sale and 400 for an invalid form when the client asks for JSON. Stock is protected either way, so this is accepted for FR9 |

Each weakness is linked to the risk register in the [master defect log](../defects/README.md), in its Risk column.

## 5.7 E2E automation of UC-M2-1 and UC-M2-2

Use cases: [UC-M2-1 Void a sale](../use-cases/UC-M2-1-void-sale.md) and [UC-M2-2 Complete a sale, with rejections](../use-cases/UC-M2-2-sale-rejections.md). There is one Playwright test per flow (main, alternative and exception) in `tests/team/e2e/test_e2e_m2_use_cases.py`, asserting what the user sees and reading stock back.

Run on 28 Nov (Member 2 and Member 3 E2E tests together, before the xfail markers): **2 failed, 18 passed in 129.76s (0:02:09)** (`reports/e2e/run-m2.txt`). The 2 failures are defects N7 and N8.


# 6. Member 3: use cases, usability, accessibility, security and performance

## 6.1 Use cases and E2E

The use cases are [UC-M3-1 Make a sale at POS](../use-cases/UC-M3-1-make-sale-pos.md) and [UC-M3-2 Void a completed sale](../use-cases/UC-M3-2-void-sale-recovery.md). Every flow is automated in Playwright in `tests/team/e2e/test_e2e_workflows.py`, including the task tests with a rejected value and the keyboard-navigation test. Evidence: `reports/e2e/e2e-run.txt` (18 passed in 79.64s (0:01:19)) and `reports/e2e/results-m3.xml`.

Member 1's use cases: [UC-M1-1](../use-cases/UC-M1-1-redeem-points.md) and [UC-M1-2](../use-cases/UC-M1-2-void-and-reverse-points.md), automated in `tests/team/e2e/test_m1_use_cases.py`.

## 6.2 Lighthouse and axe-core ([accessibility-report.md](../accessibility-report.md))

The dashboard screen was fixed (DEF-01 to DEF-03), and both tools were rerun before and after.

| Screen | Phase | Performance | Accessibility | Best Practices | SEO | Failing Accessibility Audits |
| --- | --- | --- | --- | --- | --- | --- |
| **Dashboard (`/`)** | Before | 99 | **95** | 100 | 90 | `color-contrast`, `td-has-header` |
| **Dashboard (`/`)** | **After** | 96 | **100** | 100 | 90 | **None (0)** |
| **New Sale / Till (`/transactions/new-sale/`)** | After | 99 | **96** | 100 | 90 | `color-contrast` (`DEF-06`, [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19)) |
| **Void Sale (`/transactions/sale/<pk>/void/`)** | After | 98 | **100** | 100 | 90 | **None (0)** |

| Screen | URL | Violations (Before → After) | Rule / Element / Impact / Disposition |
| --- | --- | --- | --- |
| **Dashboard** | `/` | **1 (20 nodes) → 0** | `color-contrast` (serious) on 20 `.small.text-muted` cells (`#77867d`) — **Fixed (`DEF-03`, [#14](https://github.com/Malaikaa0/sales-and-inventory-management/issues/14))**. |
| **New Sale (Till)** | `/transactions/new-sale/` | 1 → **1 (3 nodes)** | `color-contrast` (serious) on `.select2-selection__placeholder` (`#87948c`, 3.16:1) and `.pos-secure-note` (`#849188`, 3.28:1) — **Open Issue [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19) (`DEF-06`)**. |
| **Void Sale** | `/transactions/sale/<pk>/void/` | **0** (after) | Clean: `0` violations (`29` checks passed). |
| **Login** | `/accounts/login/` | 2 → 2 | `landmark-one-main` (1 node), `region` (7 nodes) — **Open Issue [#16](https://github.com/Malaikaa0/sales-and-inventory-management/issues/16) (`DEF-05`)**. |
| **Sales List** | `/transactions/sales/` | 1 → 2 | `empty-table-header` (minor, empty action `<th></th>`, `DEF-07`) and `color-contrast` on manager `.export-format` (`XLSX` badge, `#738178` on `#f7f9f7`, 3.86:1); non-key-screen improvement note. |

Lighthouse reports (HTML/JSON) are in `reports/accessibility/`. Rendered Lighthouse screenshot: **NOT AVAILABLE** (no Lighthouse screenshot image in the repository; only the HTML/JSON reports)

## 6.3 Access matrix and security ([access-matrix.md](../access-matrix.md), [security-report.md](../security-report.md))

| Endpoint | Method | Workflow / Area | Anon | Inactive | Operative (`OP`) | Executive (`EX`) | Admin (`AD`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `/accounts/login/` | GET | Auth | 200 | 200 | 200 | 200 | 200 |
| `/` | GET | Dashboard | 302 | 302 | 200 | 200 | 200 |
| `/transactions/new-sale/` | GET / POST | W1 Make a sale | 302 | 302 | 200 / 200* | 200 / 200* | 200 / 200* |
| `/get-items/` | GET | W1 POS item search | 302 | 302 | 200 | 200 | 200 |
| `/accounts/get_customers/` | GET | W1 POS customer search | 302 | 302 | 200 | 200 | 200 |
| `/transactions/sales/` | GET | Sales list | 302 | 302 | 200 | 200 | 200 |
| `/transactions/sale/<pk>/` | GET | Sale detail | 302 | 302 | 200 | 200 | 200 |
| `/transactions/sale/<pk>/void/` | GET / POST | W2 Void a sale | 302 | 302 | **403** | 200 / 302 | 200 / 302 |
| `/transactions/sales/export/` | GET | Sales Excel export | 302 | 302 | **403** | 200 | 200 |
| `/transactions/purchases/` | GET | Purchase orders | 302 | 302 | **403** | 200 | 200 |
| `/transactions/new-purchase/` | GET | Create purchase | 302 | 302 | **403** | 200 | 200 |
| `/transactions/purchases/export/` | GET | Purchases Excel export | 302 | 302 | **403** | 200 | 200 |
| `/products/?_export=xlsx` | GET | Products table export | 302 | 302 | **403** | 200 | 200 |
| `/new-product/` | GET | Create product | 302 | 302 | **403** | 200 | 200 |
| `/accounts/customers/<pk>/loyalty/` | POST | Adjust customer loyalty | 302 | 302 | **403** | 302 / 200 | 302 / 200 |
| `/accounts/vendors/` | GET | Vendors list | 302 | 302 | **403** | 200 | 200 |
| `/bills/bills/` | GET | Bills list | 302 | 302 | **403** | 200 | 200 |
| `/invoice/new-invoice/` | GET | Create invoice | 302 | 302 | **403** | 200 | 200 |
| `/accounts/profiles/` | GET | Staff directory | 302 | 302 | **403** | **403** | 200 |
| `/accounts/new-profile/` | GET | Create staff | 302 | 302 | **403** | **403** | 200 |
| `/accounts/profile/<pk>/approve/` | POST | Approve staff | 302 | 302 | **403** | **403** | 302 |
| `/accounts/profile/<pk>/delete/` | GET | Delete staff | 302 | 302 | **403** | **403** | 200 |

**Playwright access checks:** Executed via `pytest tests/team/security/test_playwright_access.py -v` ([reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt)): (`tests/team/security/test_playwright_access.py`). **Django test-client checks:** 35/35 passed (`tests/team/security/test_access_matrix.py`).

OWASP ZAP passive scan, run while the Playwright tests drove both workflows:

| Risk | Unique Alerts | Instances | Triage & Corroboration |
| --- | --- | --- | --- |
| **High** | **0** | **0** | None |
| **Medium** | **1** | **5** | `Content Security Policy (CSP) Header Not Set` (CWE-693) — occurred **only on the 5 `403 Forbidden` responses** triggered by Playwright RBAC negative tests (`/transactions/sale/123/void/`, `/sale/1/void/`, `/purchases/`, `/sales/export/`, `/accounts/profiles/`) because `InventoryMS/middleware.py:32` intentionally omits CSP when `settings.DEBUG and response.status_code >= 400`. All `200` HTML responses carried strict CSP. |
| **Low** | **2** | **45** | 1) `Server Leaks Version Information` (38 instances, CWE-497) — Django dev `WSGIServer/0.2` header; mitigated in production by `gunicorn` + reverse proxy.<br>2) `X-Content-Type-Options Header Missing` (7 instances, CWE-693) — Django `DEBUG=True` static file view; mitigated in production by `WhiteNoise` + `SecurityMiddleware`. |
| **Informational** | **5** | **30** | Session management (`25`), auth request (`2`), comment in `dashboard.js` (`1`), modern web app (`1`), controllable attribute (`1` on login `?next=`). |

pip-audit: **No known vulnerabilities found** (0 CVEs across all installed packages). (`reports/security/pip-audit.json`).

## 6.4 Performance: k6, 1 VU and 5 VUs, each run twice ([performance-report.md](../performance-report.md))

Limits, set before testing:

| Threshold | Limit | Justification for Retail POS Operations |
| --- | --- | --- |
| `http_req_duration` | **`p(95) < 1500 ms`** | In-store retail checkout queues require sub-1.5s server round-trips so barcode scanning, item lookup, and receipt confirmation keep pace with customer handoff (per Nielsen's ~1s uninterrupted flow threshold). |
| `http_req_failed` | **`rate < 2.0%`** | Checkout writes lock stock atomically (`select_for_update()`). Under local SQLite test runs, transient lock contention must remain rare (`< 2%`) and never corrupt stock or produce partial sales. |
| Custom `errors` rate | **`rate < 2.0%`** | Ensures functional JSON/HTML response assertions (`status === "success"` on sales, `200` on reads) remain within the same reliability envelope. |

| Run | VUs | Steady Duration | Total Requests | Throughput (RPS) | Avg Latency | **p(95) Latency** | **Fail %** | Checks Pass % | Thresholds | Raw Output |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `1vu-run1` | 1 | 65s | 750 | **11.43 req/s** | 13.65 ms | **31.85 ms** | **0.00%** | 100.00% | **PASS** | [k6-1vu-run1.txt](../../reports/perf/k6-1vu-run1.txt) |
| `1vu-run2` | 1 | 65s | 710 | **10.84 req/s** | 18.34 ms | **51.18 ms** | **0.00%** | 100.00% | **PASS** | [k6-1vu-run2.txt](../../reports/perf/k6-1vu-run2.txt) |
| `5vu-run1` | 5 | 65s | 2,369 | **36.03 req/s** | 63.81 ms | **211.85 ms** | **1.35%** | 97.29% | **PASS** | [k6-5vu-run1.txt](../../reports/perf/k6-5vu-run1.txt) |
| `5vu-run2` | 5 | 65s | 2,406 | **36.57 req/s** | 62.09 ms | **197.90 ms** | **0.71%** | 98.58% | **PASS** | [k6-5vu-run2.txt](../../reports/perf/k6-5vu-run2.txt) |

## 6.5 Failure-and-recovery test

Executed [tests/team/perf/recovery_test.py](../../tests/team/perf/recovery_test.py) against an isolated seeded SQLite instance (`A4 paper ream`, initial stock set to `500`, initial `sales` count `115`):

1. **Pre-crash baseline:** `PRAGMA integrity_check = ok`, `stock = 500`, `orphan_sales = 0`, `sold_for_item = 16`.
2. **Phase 1 concurrent writes + forced crash (`proc.kill()`):** 3 worker threads issued `POST /transactions/new-sale/` for 2.5s before abrupt process termination (`81` sales committed, `50` in-flight requests dropped on socket close).
3. **Post-crash database integrity verification:**
   - `PRAGMA integrity_check` = **`ok`**
   - `orphan_sales` (`Sale` rows without `SaleDetail` lines) = **`0`**
   - `stock` = **`419`** (`500 - 81`, matching `sold_for_item = 97 = 16 + 81` exactly)
4. **Recovery & Phase 2 check:**
   - Server restarted cleanly on the same SQLite file in **`2.49 s`**.
   - Authenticated `GET /` and `GET /transactions/new-sale/` both returned HTTP **`200`**.
   - Post-recovery `POST /transactions/new-sale/` succeeded (`stock = 418`, `sales_count = 197`, `orphan_sales = 0`, `PRAGMA integrity_check = ok`, **`consistency_verified: true`**).

*Note on request retry after failure:* Because `POST /transactions/new-sale/` currently lacks an idempotency key (`N4`, Issue [#4](https://github.com/Malaikaa0/sales-and-inventory-management/issues/4)), an application-level retry after an ambiguous network drop would create a duplicate sale if the original transaction had already committed (`PR-01`).


# 7. Defects, root cause analysis and Pareto

Master defect log: [docs/defects/README.md](../defects/README.md). Each defect has a detailed report in `docs/defects/N*.md` or [defects.md](../defects.md). Severity, priority and status are taken from the GitHub labels:

| ID | Issue | Title | Severity | Priority | Status | Triage | Risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| N1 | [#1](https://github.com/Malaikaa0/sales-and-inventory-management/issues/1) | Quantity above 100000 gets the "at least 1" message | minor | P3 | closed (closed) | Fixed: one message per limit | PR-04 |
| N2 | [#2](https://github.com/Malaikaa0/sales-and-inventory-management/issues/2) | Purchase quantity has no upper limit (2,147,483,648 accepted) | major | P2 | open (open) | Fix: `MaxValueValidator(100000)`; RCA in [rca-N2.md](../rca-N2.md) | PR-01, PR-04 |
| N3 | [#3](https://github.com/Malaikaa0/sales-and-inventory-management/issues/3) | Purchase validation failure returns 200, not 4xx | minor | P3 | open (open) | Deferred: HTML form pattern, no data risk | PR-04 |
| N4 | [#4](https://github.com/Malaikaa0/sales-and-inventory-management/issues/4) | The same sale sent twice is recorded twice | major | P2 | open (open) | Fix: idempotency key; UI already blocks double click; RCA in [rca-N4.md](../rca-N4.md) | PR-01 |
| N5 | [#5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5) | Boolean false accepted as 0 for tax, amount paid and points | minor | P3 | open (open) | Fix: default only `None`/`""`, reject `bool` | PR-04, PR-02 |
| N6 | [#6](https://github.com/Malaikaa0/sales-and-inventory-management/issues/6) | Item id beyond 64 bits gives 500 instead of 400 | minor | P3 | open (open) | Fix: bound ids in `_int` | PR-04 |
| N7 | [#8](https://github.com/Malaikaa0/sales-and-inventory-management/issues/8) | Till accepts 150% tax and charges 100% without warning | major | P2 | open (open) | Fix: show an error, do not clamp silently | PR-02, PR-08 |
| N8 | [#9](https://github.com/Malaikaa0/sales-and-inventory-management/issues/9) | Logged-out till shows "Unexpected server response." instead of a sign-in prompt | minor | P3 | open (open) | Fix: detect login redirect in `pos.js` | PR-08 |
| DEF-01 | [#12](https://github.com/Malaikaa0/sales-and-inventory-management/issues/12) | "Low stock" table has no column headers | minor | P3 | closed (fixed) | Fixed and verified (Lighthouse `td-has-header`) | PR-05 |
| DEF-02 | [#13](https://github.com/Malaikaa0/sales-and-inventory-management/issues/13) | "Recent sales" table has no column headers | minor | P3 | closed (fixed) | Fixed and verified (Lighthouse `td-has-header`) | PR-05 |
| DEF-03 | [#14](https://github.com/Malaikaa0/sales-and-inventory-management/issues/14) | Dashboard table muted metadata fails WCAG 2.1 AA contrast ratio | minor | P2 | closed (fixed) | Fixed and verified (axe 0 violations, Lighthouse 100) | PR-05 |
| DEF-04 | [#15](https://github.com/Malaikaa0/sales-and-inventory-management/issues/15) | Concurrent POS sale writes encounter SQLite lock contention under 10-VU load | minor | P3 | open (accepted) | Accepted for SQLite (dev/test); production uses PostgreSQL | PR-06 |
| DEF-05 | [#16](https://github.com/Malaikaa0/sales-and-inventory-management/issues/16) | Login page has no &lt;main&gt; landmark | minor | P3 | open (open) | Fix: add `<main>`; outside the fixed screen | PR-05 |
| DEF-06 | [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19) | Point of sale placeholders and secure note fail WCAG 2.1 AA contrast | minor | P2 | open (open) | Fix: darken to ≥ 4.5:1, rerun axe/Lighthouse on the till | PR-05 |

Candidates that were triaged and not filed (duplicate, not a defect, or outside the requirements):

| ID | Source | Finding | Decision | Reason |
| --- | --- | --- | --- | --- |
| D1 | [test-plan.md](../../test-plan.md) §11 (M1) | Wrong message above 100,000 | **Duplicate of N1 ([#1](https://github.com/Malaikaa0/sales-and-inventory-management/issues/1))**, no new Issue | Same input, same message. Noted on #1; PR #11 "Fix D1" fixes #1 |
| D2 | test-plan §11 (M1) | Two lines of 100,000 for the same item accepted (200,000 units, stock 300,000) | **Rejected: not a defect** | scope.md BR1 sets the limit **per line** ("Each line quantity is 1 to 100,000"). The merged total is still checked against stock (`services.py:63,103`; API test `test_merged_duplicate_lines_exceeding_stock_rejected`). If the group wants a per-item limit, BR1 must change first |
| D3 | test-plan §11 (M1) | Sales list search for a phone made only of digits (`0712345678`, `345`) finds no sale | **Not filed: outside the requirements** | Reproducible from the code: `transactions/views.py:129-131` treats any all-digit search as a receipt number and drops the phone search. But the sales list search is not part of FR1–FR10/BR1–BR4 or the two workflows. Recorded as an out-of-scope observation for upstream |
| D4 | test-plan §11 (M1) | Quantity `2.0` rejected | **Rejected: not a defect** | The agreed rule (spec `x-accepts-numeric-strings`, A5 discussion) is that integer fields reject every JSON float, because `_int` does `int(str(2.0))`. The current behaviour matches it. `test_whole_number_float_is_rejected_current_behaviour` stays as is |
| DEF-06 | [defects.md](../../defects.md) (M3) | Till placeholders and secure note below 4.5:1 contrast | **Filed: [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19)** | axe `color-contrast` (serious) on 3 nodes in `axe-before.json` and `axe-after.json` (`/transactions/new-sale/`). Breaks WCAG 2.1 AA 1.4.3 on the key screen of the Sale workflow |
| DEF-07 | [defects.md](../../defects.md) (M3) | `/transactions/sales/` has an empty action `<th>` | **Not filed: best practice, not a requirement** | Reproducible (`axe-after.json`, rule `empty-table-header`, 1 node, impact minor). It is an axe best-practice rule, not a WCAG A/AA success criterion, and the sales list is not a key use-case screen. Kept as an improvement note |

## 7.1 Root cause analysis: N2, purchase quantity has no upper limit ([rca-N2.md](../defects/rca-N2.md))

1. **Why did stock become 2,147,483,694?** The purchase form accepted quantity 2,147,483,648 and a successful purchase adds its quantity to `Item.quantity`.
2. **Why was the quantity accepted?** `Purchase.quantity` and `PurchaseForm` only check the lower bound (`MinValueValidator(1)`). Nothing checks the upper bound.
3. **Why is there no upper bound?** The sale side got explicit limits (`MAX_QTY_PER_LINE = 100000` in `services.py`) when it was hardened. The purchase side kept the default Django model field and was not reviewed for limits.
4. **Why was the purchase side not reviewed?** Limits were treated as a sale (cashier) concern. Purchases are entered by trusted managers, so the input was assumed safe. No written requirement gave a maximum for purchases. A1 only came from this project's test analysis.
5. **Why did tests not catch it earlier?** The existing tests checked valid purchases and the lower bound only. They ran on SQLite, which stores the large value without error, so the PostgreSQL overflow could not show up in testing.

**Root cause:** no requirement-level limit for purchase quantity, and validation that relies on the database column instead of a business limit. Development and test used SQLite, which hid the column limit of the production database.

The fishbone, corrective actions and preventive actions are in [rca-N2.md](../defects/rca-N2.md).

## 7.2 Root cause analysis: N4, the same sale sent twice is recorded twice ([rca-N4.md](../defects/rca-N4.md))

1. **Why were two sales recorded?** The server handled both POSTs as separate, valid sales. Each one created a `Sale` and reduced stock.
2. **Why could the server not tell they were the same sale?** The request has no unique identifier for the checkout, and the server does not check for duplicates.
3. **Why is there no identifier?** The API was designed as "the till sends the cart, the server does the rest". Every POST is treated as a new sale, and idempotency was never part of the design.
4. **Why was idempotency not designed in?** The point of sale was expected to be used only by the till page, where the button is assumed to be clicked once. Network retries and API clients were not considered, and no requirement covered repeated requests. A3 only came from this project's test analysis.
5. **Why was this not found before?** The tests send each request once and check that request's result. No test repeated a request or measured stock across repeated requests.

**Root cause:** the sale endpoint is not idempotent, because the design and requirements never considered repeated delivery of the same request. Tests only checked single requests.

The fishbone, corrective actions and preventive actions are in [rca-N4.md](../defects/rca-N4.md).

## 7.3 Pareto by category ([pareto.md](../defects/pareto.md))

![Pareto chart of defects by category](../../reports/api/pareto.png)

## 7.4 Known defects as strict xfail in CI

Tests that fail on open, logged defects are marked `xfail(strict=True)`. The gate stays meaningful, and a fix makes the test XPASS, which forces the marker's removal ([test-plan.md](../test-plan.md) §12):

| Test | Defect | Issue |
| --- | --- | --- |
| `tests/team/api/test_purchase.py::test_purchase_above_int32_rejected_N2` | N2 | [#2](https://github.com/Malaikaa0/sales-and-inventory-management/issues/2) |
| `tests/team/api/test_repeats.py::test_same_sale_posted_twice_records_one_sale` | N4 | [#4](https://github.com/Malaikaa0/sales-and-inventory-management/issues/4) |
| `tests/team/api/test_sale_generated.py::test_generated_sale_case[SALE-amount_paid-EP-wrong-type-bool-false]` | N5 | [#5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5) |
| `…[SALE-redeem_points-EP-wrong-type-bool-false]` | N5 | [#5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5) |
| `…[SALE-tax_percentage-EP-wrong-type-bool-false]` | N5 | [#5](https://github.com/Malaikaa0/sales-and-inventory-management/issues/5) |
| `tests/team/e2e/test_e2e_m2_use_cases.py::test_uc_m2_2_exc3_tax_out_of_range_rejected` | N7 | [#8](https://github.com/Malaikaa0/sales-and-inventory-management/issues/8) |
| `tests/team/e2e/test_e2e_m2_use_cases.py::test_uc_m2_2_exc5_session_expired` | N8 | [#9](https://github.com/Malaikaa0/sales-and-inventory-management/issues/9) |


# 8. Monitoring, GQM and test completion

## 8.1 Weekly progress against the plan ([weekly-progress.md](../weekly-progress.md))

| Schedule Window | Planned Milestones | Actual Progress | Schedule Status |
| --- | --- | --- | --- |
| **Fri 27 Nov** | Baseline, folder structure, setup guide, initial unit tests (`M1`) | Done on schedule: `baseline-v0`, `project-guide.md`, unit tests started (`N1`–`N3` spotted). | **On schedule** |
| **Sat 28 Nov** | OpenAPI spec, generator, API tests, regeneration demo, test plan (`M2`); scope, risk register, E2E, a11y, security, perf (`M1`, `M3`) | Done: M1 achieved 100% in-scope coverage (`222` unit tests), Cosmic Ray mutation (`97%`+), SonarQube scans, CI gate (`PR #10`, `#11`, `#17`, `#18`); M2 completed OpenAPI, generator, `143` API + `18` E2E tests, `N1`–`N8` + RCA + Pareto; M3 completed `5×5` risk register, `12` UC-M3 E2E + `6` Playwright RBAC tests, Lighthouse/axe across 3 screens + Dashboard fix, ZAP-via-Playwright, `pip-audit`, `4×65s` k6 + recovery. | **On schedule** |
| **Sun 29 Nov** | Traceability alignment to `scope.md`, GQM defect density & reopen rate (`M2`), completion report review, final PDF + submission ZIP (`Group`) | In progress: M3 completion report & weekly report updated; M2 re-mapping traceability/spec to `scope.md` IDs and adding GQM defect density & reopen rate via PR; final PDF & ZIP assembly next. | **On track for Sunday** |

---

**Control actions**

1. **Audit-driven gap closure (Sat 28 Nov):** After Member 2's audit ([audit-2026-11-28.md](../audit-2026-11-28.md)) flagged missing 1–5 risk scoring, single-run 25s k6, single-screen Lighthouse, and partial UC-M3 flow automation, expanded Member 3's scope immediately to 4 × 65s steady-state k6 runs, 5×5 matrix visualization, 3-screen Lighthouse, 12 UC-M3 + 6 RBAC Playwright tests, and ZAP-via-Playwright proxy capture.
2. **Playwright-through-ZAP TLS bypass control:** Routing Chromium through ZAP initially blocked HTTPS CDN scripts (Select2/jQuery); resolved via `--proxy-bypass-list=<-loopback>,cdn.jsdelivr.net,code.jquery.com,cdnjs.cloudflare.com` so 100% of `127.0.0.1` app traffic still hits ZAP while CDNs load cleanly.
3. **Lighthouse headless stability:** Resolved intermittent `NO_NAVSTART` Chrome trace failures by giving each Lighthouse invocation an isolated `--user-data-dir` and 3-attempt retry in [run_accessibility_audit.py](../../tools/run_accessibility_audit.py).
4. **Shared-record & defect triage alignment:** Linked Member 3 defects `DEF-01`–`DEF-06` into Member 2's master defect log ([defects/README.md](../defects/README.md)) as GitHub Issues `#12`–`#16` and `#19`, closing `DEF-01`–`DEF-03`.

**GQM metrics (brief):**

- **GQM (computed by Member 2, 28 Nov):** defect density **4.0 defects/KLOC** (6 server-side defects, 1,502 lines of code); requirements coverage **100% tested**, **71.4% passing** with no open defect (10/14, after the N1 fix; it was 64.3% before); reopen rate **0/4 = 0%**. See [test-completion-report.md §2.1](../test-completion-report.md#21-brief-gqm-metrics-defect-density-requirements-coverage-reopen-rate).

---

## 8.2 GQM metrics ([test-completion-report.md](../test-completion-report.md) §2)

| Goal | Metric | Target | Measured / Status |
| --- | --- | --- | --- |
| **G1: Workflow & logic correctness** | In-scope unit statement & branch coverage; mutation kill rate | 100% stmt/branch; ≥ 95% kill rate | **100%** stmt (`1031/1031`) & **100%** branch (`120/120`); **97%+** mutation kill rate |
| **G2: Requirements & defect quality** | Requirements coverage (`scope.md`); defect density; reopen rate | 100% mapped; tracked per KLOC; 0% reopen | **14** logged defects (`3` Major, `11` Minor, `0` Critical); **0** reopened; defect density **4.0/KLOC**, requirements passing **10/14 = 71.4%** (see §2.1) |
| **G3: Usability & accessibility** | Fixed screen Lighthouse Accessibility & `axe-core` violations; UC flow pass rate | Lighthouse = 100, axe = 0 on fixed screen; 100% M3 E2E pass | Dashboard **95 → 100**, axe **1 → 0**; Void **100** / axe **0**; Till **96** (`DEF-06` open); **12/12** M3 E2E flows pass |
| **G4: Security assurance** | RBAC pass rate (Playwright + Django); ZAP High alerts; `pip-audit` CVEs | 100% pass; 0 High; 0 Critical/High CVEs | **6/6** Playwright + **35/35** Django security pass; **0** ZAP High alerts; **0** CVEs |
| **G5: Performance & resilience** | `k6` 1-VU & 5-VU `p(95)` and `fail %`; post-crash orphan sales | `p(95)` ≤ 1500 ms, `fail %` ≤ 2.0%; 0 orphan sales | 1 VU: `31.85–51.18 ms`, `0%` fail; 5 VU: `197.90–211.85 ms`, `0.71–1.35%` fail; recovery `2.49 s`, **0** orphans |

Defect density, requirements coverage and reopen rate (§2.1, computed by Member 2):

| Question | Metric | How it is measured | Value | Interpretation |
| --- | --- | --- | --- | --- |
| **Q1.** How defect-prone is the in-scope server-side logic? | **Defect density** | Confirmed defects located in in-scope server-side code ÷ KLOC of that code | **6 / 1.502 KLOC = 4.0 defects/KLOC** | All six (N1–N6) are input-validation or error-reporting problems at the API boundary, not calculation errors. The pricing, stock and points logic (100% statement/branch, mutation-tested by M1) had none. The density is driven by `services.py`, `views.py` and `models.py`, where N1, N4, N5 and N6 sit in the sale entry point. |
| **Q2.** How completely are the requirements verified? | **Requirements coverage** | From [traceability.md](../traceability.md), over scope.md FR1–FR10 and BR1–BR4 (14 items) | Tested: **14 / 14 = 100%**. Passing with no open defect: **10 / 14 = 71.4%**, measured on `main` after the N1 fix (`reports/api/run-after-fix.txt`). It was 9 / 14 = 64.3% before the fix | Every requirement has unit, API and E2E evidence, so the gap is in quality, not in testing. FR2 (N4), BR2 (N5) and BR3 (N5, N7) fail, and FR3 passes with N6 open. BR1 now passes after PR #11 fixed N1. |
| **Q3.** Do fixed defects stay fixed? | **Reopen rate** | Issues with a `reopened` event ÷ closed defect issues, from GitHub issue events (#1–#19) | **0 / 4 = 0%** | No defect has been reopened. The 4 closed defects are #1 (N1, closed by PR #11) and #12–#14 (DEF-01–03, fixed in `6052421`). All were closed on 28 Nov, so the observation window is short. Recheck before submission. |

## 8.3 Test completion report

### 1.1 Executed Test Suites & Audits

| Suite / Activity | Owner | Executed | Passed | Failed | Evidence |
| --- | --- | --- | --- | --- | --- |
| Unit & white-box tests (`tests/team/unit`) | M1 | 222 | 222 | 0 | [test-plan.md](../test-plan.md) §10, [mcc-mcdc.md](../mcc-mcdc.md) |
| Static analysis (`SonarQube`) | M1 | 2 scans | Quality Gate `OK` (scoped) | 0 | [sonar-triage.md](../sonar-triage.md) |
| Mutation testing (`Cosmic Ray`, 2 custom operators) | M1 | Final session | ≥ 97% kill rate | 17 equiv. remain | [mutation.md](../mutation.md) |
| API & generated BVA/EP tests (`tests/team/api`) | M2 | 143 | 137 | 6* | [reports/api/run-baseline.txt](../../reports/api/run-baseline.txt) |
| Playwright E2E — M2 use cases (`test_e2e_m2_use_cases.py`) | M2 | 18 | 16 | 2† | [reports/e2e/run-m2.txt](../../reports/e2e/run-m2.txt) |
| Playwright E2E — M3 all UC flows (`test_e2e_workflows.py`) | **M3** | 12 | 12 | 0 | [reports/e2e/e2e-run.txt](../../reports/e2e/e2e-run.txt), [results-m3.xml](../../reports/e2e/results-m3.xml) |
| Playwright RBAC checks (`test_playwright_access.py`) | **M3** | 6 | 6 | 0 | [access-matrix.md](../access-matrix.md), [reports/e2e/e2e-run.txt](../../reports/e2e/e2e-run.txt) |
| Django RBAC, CSRF, header & lockout (`test_access_matrix.py`) | **M3** | 35 | 35 | 0 | [security-report.md](../security-report.md) |
| `pip-audit` + OWASP ZAP 2.17.0 passive (via Playwright proxy) | **M3** | 2 scans | 0 CVEs / 0 High | 0 | [reports/security/](../../reports/security/) |
| Lighthouse & `axe-core` (Dashboard before/after, Till, Void) | **M3** | 3 screens | Dashboard **100** / Void **100** | Till `96` (`DEF-06`) | [accessibility-report.md](../accessibility-report.md) |
| `k6` steady load (1 VU ×2, 5 VUs ×2, 65s each) + crash recovery | **M3** | 4 + 1 | All thresholds & recovery PASS | 0 (1VU) / ≤1.35% (5VU) | [performance-report.md](../performance-report.md) |

*\*M2 API failures correspond to logged defects `N1`, `N4`, `N5`, `N6` (`N1` fixed on PR `#11`).*  
*†M2 E2E failures correspond to logged defects `N7` (#8) and `N8` (#9).*

### 1.2 Explicitly Out of Scope (Not Tested Functionally)
- Receipt/invoice PDF rendering (`InventoryMS/pdf.py`), bills/invoice CRUD business calculations, Excel workbook formatting, and Azure/Terraform deployment (`docker`/`terraform`).

---

**Open defects and deviations**

From the master defect log ([defects/README.md](../defects/README.md)): **14 logged defects** (`0` Critical, **3 Major**, `11` Minor):
- **Closed / Fixed (3):** `DEF-01` (#12), `DEF-02` (#13), `DEF-03` (#14) — fixed on `area1-malaika` (`6052421`).
- **Accepted (1):** `DEF-04` (#15) — SQLite write-lock contention under concurrent `5-VU` load (`1.35%` max fail); production uses PostgreSQL.
- **Open Major (3):**
  - **N2 (#2):** Purchase quantity accepts `2,147,483,648` (no `MaxValueValidator`, risks PostgreSQL `int32` overflow).
  - **N4 (#4):** Repeated identical `POST /transactions/new-sale/` creates duplicate sales and deducts stock twice (no idempotency key).
  - **N7 (#8):** POS till silently clamps 150% tax to 100% in `pos.js` instead of showing a validation error.
- **Open Minor (7):** `N1` (#1, fix in PR `#11`), `N3` (#3, deferred), `N5` (#5), `N6` (#6), `N8` (#9), `DEF-05` (#16), `DEF-06` (#19, Till placeholder/note contrast `3.16:1`/`3.28:1`).
- **Deviation:** `tests/team/perf/recovery_test.py` kills the Django process rather than injecting a database dependency test double, and production PostgreSQL overflow (`N2`) is reasoned from code rather than executed against a live Postgres server.

---

**Residual risk per risk ID**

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


# 9. Area ownership

| Area (brief) | Owner | Main evidence | Commits since `baseline-v0` |
| --- | --- | --- | --- |
| (1) Static analysis, white-box, mutation, CI | Member 1, Malaika (`Malaikaa0`) | scope.md, unit tests, mcc-mcdc.md, sonar-triage.md, cfg-complexity.md, mutation.md, ci.md, PRs #10, #11, #17, #18 | 53 |
| (2) API testing and data generation; test management lead (test plan, estimates, traceability, defects, RCA, Pareto) | Member 2, Rehan (`Honey822438`) | openapi.yaml, generator, tests/team/api, E2E UC-M2, api-coverage.md, defects/, traceability.md, test-plan.md | 50 |
| (3) Use cases, usability, accessibility, security, performance; risk register, exit criteria, weekly and completion reports | Member 3, Omama (`omama-mubashir`) | risk-register.md, UC-M3, test_e2e_workflows.py, accessibility, security and performance reports | 10 |

**Work done by Member 2 on behalf of Member 1 (in hospital on 28–29 Nov), credited as such:**

- The CFG/V(G) check in [cfg-complexity.md](../cfg-complexity.md).
- The Member 1 checklist notes and the scope sign-off record: PRs [#28](https://github.com/Malaikaa0/sales-and-inventory-management/pull/28) and [#29](https://github.com/Malaikaa0/sales-and-inventory-management/pull/29).
- Typing in Member 1's confirmed "Checked by me" entries: PR [#31](https://github.com/Malaikaa0/sales-and-inventory-management/pull/31).

**Integration work (Member 2):**

- PR [#20](https://github.com/Malaikaa0/sales-and-inventory-management/pull/20): integration into `main`, strict xfail markers, flake8 fixes in Member 2's and Member 3's files, and a fix for the E2E timing race in Member 3's test.
- PR [#26](https://github.com/Malaikaa0/sales-and-inventory-management/pull/26): the after-fix API rerun.
- PR [#27](https://github.com/Malaikaa0/sales-and-inventory-management/pull/27): bringing Member 3's later commits into `main`.
- PR [#22](https://github.com/Malaikaa0/sales-and-inventory-management/pull/22): the GQM metrics.

Every member committed their own work under their own account. Member 1's commits are authored `Malaikaa0`, Member 2's `Honey822438` and Member 3's `omama-mubashir`. Merges on GitHub appear as `Rehan`, `Malaika` and others.

# 10. AI-use record ([ai-use-record.md](../ai-use-record.md))


Every use of an AI tool for project work. Each member adds their own rows and fills in "What I checked" themselves.

## Member 1 (Malaika)

Tool: Claude Code (Anthropic), model Claude Sonnet 5.5.

"Checks run in the session" are what the tool ran. "Checked by me" is for the team member to fill in.

Checked-by-me entries confirmed by Member 1 on 29 Nov 2026; typed in by Member 2 while she was in hospital.

| Date | Purpose | Output | Checks run in the session | Checked by me |
| --- | --- | --- | --- | --- |
| 2026-11-27 | Baseline and project structure | Folders, empty documents; confirmed the existing `baseline-v0` tag and `upstream` remote | Compared tag, HEAD and `upstream/main` | Checked the tag points to commit 0733e72 on GitHub |
| 2026-11-27 | Setup instructions | README section "Setup, seed and reset" | Not run at the time; run on a fresh clone later that day | Followed the steps myself on a fresh clone |
| 2026-11-27 | Git history | Removed an AI co-author line from one commit message, force-pushed the branch, deleted the local backup ref | Searched all refs and files for the line | Checked the commit on GitHub no longer shows the line |
| 2026-11-27 | Progress summary and work division | Summary in chat; [project-guide.md](../project-guide.md) | Ran the team tests; ran the setup steps on a fresh clone | Read the guide and agreed the work division with the team |
| 2026-11-27 | Publishing existing work | Committed and pushed two test files; updated the guide | Ran the team tests | Checked the files and the commit on GitHub |
| 2026-11-28 | Coverage run and failure triage | No failures at the start: 121 tests passed | Ran line and branch coverage | Read the coverage report |
| 2026-11-28 | MCC tests | `test_mcc_loyalty.py`, 10 cases. The file named in the request was not found, so it was written from the code | Ran the tests; each case asserts its own condition values | Compared the cases with the loyalty conditions in the code |
| 2026-11-28 | Tests for uncovered code and rule rows | `test_store_and_admin.py`, `test_void_rules.py` | Ran all unit tests: 147 passed | Read the new tests and the passing run |
| 2026-11-28 | Candidate defects | D1 to D4 in [test-plan.md](../test-plan.md) | D1 to D3 reproduced with a temporary test; D4 is shown by an existing team test | Read each candidate and its input/expected/actual |
| 2026-11-28 | Scope draft | [scope.md](../scope.md): workflows, requirements, business rules, roles | Compared with the source; not agreed by the team | Reviewed the workflows, rules and roles; agreed by the team on 29 Nov |
| 2026-11-28 | Coverage justification | "Unit coverage" in [test-plan.md](../test-plan.md) | Branch coverage report | Checked the in-scope list matches `.coveragerc` |
| 2026-11-28 | MCC, MC/DC and decision tables | [mcc-mcdc.md](../mcc-mcdc.md) | MCC rows match the test cases | Checked each MC/DC pair flips only one condition |
| 2026-11-28 | This record | [ai-use-record.md](../ai-use-record.md) |  | Reviewed my rows |
| 2026-11-28 | Coverage scope | `.coveragerc`, scope reasons, both coverage figures | Ran all unit tests with both reports | Checked both figures in the report |
| 2026-11-28 | Account model and form branch tests | `test_account_models.py` | 162 tests passed; in-scope coverage 100% | Read the tests and the 100% report |
| 2026-11-28 | SonarQube analysis and triage | `sonar-project.properties`, `reports/sonar/`, [sonar-triage.md](../sonar-triage.md) | Values read from the saved JSON; flagged lines read in the source | Looked at the SonarQube dashboard and the triage reasons |
| 2026-11-28 | Control flow graphs and complexity | [cfg-complexity.md](../cfg-complexity.md) | Script checked counts and path independence; Sonar counting tested with a probe; diagrams not rendered | Recounted the decisions for the main function by hand |
| 2026-11-28 | Removing personal fields | Author and email fields removed from `reports/sonar/`, including from unpushed commits | Searched the saved JSON for email addresses | Checked no email addresses remain |
| 2026-11-28 | Quality gate and two scans | `SQE-gate` on the server, scoped and whole repository results in `reports/sonar/`, [sonar-triage.md](../sonar-triage.md) | Read gate conditions and results back from the API | Checked the gate conditions on the SonarQube server |
| 2026-11-28 | Accepted issue reasons and defect drafts | [sonar-triage.md](../sonar-triage.md), [defects.md](../defects.md) (DEF-01, DEF-02) | Read the flagged templates and styles; rendered the dashboard to confirm both defects; no screen reader check | Looked at the dashboard to confirm both defects |
| 2026-11-28 | Mutation setup and custom operators | `tools/mutation/` | Operators checked against examples and compiled on the target files | Read the custom operator code and the example mutations |
| 2026-11-28 | Mutation sessions | Raw results in `reports/mutation/` | Three full sessions; two earlier attempts failed on errors in the run script and produced no results | Read the final session results; did not rerun the failed attempts |
| 2026-11-28 | Tests for surviving mutants | `test_mutation_gaps.py`, `tests/team/conftest.py`, lint formatting of older unit tests | Unit tests pass; flake8 passes; confirmed by the final session | Read the new tests and saw them pass |
| 2026-11-28 | Survivor analysis | [mutation.md](../mutation.md) | Final survivors match the listed equivalent mutants; equivalence arguments not independently reviewed | Read the equivalence arguments; not independently reviewed by me |
| 2026-11-28 | CI quality gate | `ci.yml`, `tools/ci/`, `requirements-dev.txt`, [ci.md](../ci.md) | Test and mutation steps run in a Linux container; the workflow has not run on GitHub | Read the workflow file; later saw it run green on GitHub (PR #10) |
| 2026-11-28 | Sonar gate on overall code | `SQE-gate`, `reports/sonar/gate-proof/` | Probe passed clean and failed with an added bug; run on the current code | Saw the gate pass on clean code and fail with the added bug |
| 2026-11-28 | Fix branch for DEF-01 | Failing test, then the template fix | Test failed then passed; SonarQube bugs on the template went from 2 to 1; not viewed in a browser | Read the fix and the test result; not viewed in a browser by me |
| 2026-11-28 | Blocked branch | Untested bulk discount rule | Coverage and mutation checks failed locally | Saw the coverage and mutation checks fail on the blocked branch |
| 2026-11-28 | Pull request descriptions | `docs/pull-requests/` | Figures taken from the local runs | Read the PR descriptions against the run results |
| 2026-11-28 | Sonar exclusions and dashboard headers | `sonar-project.properties`, `dashboard.html` (same change as Member 3's) | Gate passed on a new SonarQube server from a clean clone | Saw the gate pass on the new SonarQube server |
| 2026-11-28 | Playwright in CI | `ci.yml`, `requirements-dev.txt` | Test job run on Linux with `area2-Rehan` merged in a throwaway clone | Read the CI test job log |
| 2026-11-28 | Fix branch changed to D1 | Failing test, then the fix in `parse_lines`; replaces the unused DEF-01 branch | Test failed then passed; in-scope coverage 100%; mutation run on `services.py` | Saw the D1 test fail then pass |
| 2026-11-28 | Member 1 use cases and browser tests | `docs/use-cases/UC-M1-*.md`, `test_m1_use_cases.py` | 11 browser tests passed locally | Watched the 11 browser tests pass |
| 2026-11-28 | SonarQube screenshots and pushing branches | `reports/sonar/screenshots/`; branches pushed at the user's request | Overview, gate and complexity images viewed | Viewed the SonarQube screenshots myself |
| 2026-11-28 | Opening the CI pull request | Pull request #10, `reports/ci/` screenshots; opened at the user's request | All four checks passed on GitHub | Saw all four checks pass on GitHub |
| 2026-11-28 | Fix, blocked and use case pull requests | Pull requests #11, #17, #18 and screenshots in `reports/ci/`; opened at the user's request | Check results and logs read from GitHub; nothing merged | Read the check results on GitHub |
| 2026-11-28 | CI evidence pull request | Six screenshots taken by Member 1 copied to `reports/ci/`; evidence section in [ci.md](../ci.md#evidence); [area1-checklist.md](../area1-checklist.md) | Copies compared with the originals by SHA-256; run URLs, commits and conclusions read with `gh`; each image viewed | Viewed each evidence image |
| 2026-11-28 | Branch rule change | [ci.md](../ci.md#how-the-gate-blocks-a-merge) and [area1-checklist.md](../area1-checklist.md) updated after approvals were removed | Rule read back with the GitHub API | Checked the branch rule in GitHub settings |
| 2026-11-28 | Blocked merge evidence | `reports/ci/blocked-merge.png`, taken by Member 1; [ci.md](../ci.md#evidence) and [area1-checklist.md](../area1-checklist.md) updated | Copy compared by SHA-256; image viewed; run `46162699895` read with `gh` | Viewed the blocked merge screenshot |
| 2026-11-28 | Two further screenshots | `pr17-blocked-full.png` and `rule-no-approvals.png` added to `reports/ci/` | Viewed and compared by SHA-256: the first duplicates `blocked-merge.png`; the second shows approvals still ticked, so the item stays Missing | Agreed the item stays Missing (approvals still ticked) |
| 2026-11-28 | Checklist extension to every Member 1 brief item | [area1-checklist.md](../area1-checklist.md) | Read the brief and the Member 1 documents; searched the other branches for effort records; read pull request states, a CI run log and the branch rule with `gh`; checked relative links and anchors | Read the extended checklist against the brief |
| 2026-11-28 | Disallowed state change, coverage figures, prompts file, deployment note | [scope.md](../scope.md#disallowed-state-changes), [test-plan.md](../test-plan.md#unit-coverage), empty [ai-prompts.md](../ai-prompts.md), [ci.md](../ci.md#deployment), [area1-checklist.md](../area1-checklist.md) | Read the sale routes, views, service and admin; ran `test_void_forbidden_for_cashier`; ran 224 unit tests with both coverage reports; checked the repository for deployment files | Read the disallowed-transition test and its passing run |
| 2026-11-28 | Admin sale rule tests and fixes to out-of-date text | AI-written [test_admin_sale_rules.py](../../tests/team/unit/test_admin_sale_rules.py); [scope.md](../scope.md#disallowed-state-changes), [test-plan.md](../test-plan.md#candidate-defects), [ci.md](../ci.md#thresholds-and-why), [project-guide.md](../project-guide.md), [area1-checklist.md](../area1-checklist.md), this record | Ran the 2 new tests and flake8 on them; ran 226 unit tests with both coverage reports; read the quantity check in `services.py`; read the GitHub Issues with `gh` and the triage record on another branch | Read the 2 new admin tests and their passing run |

## Member 2 (Rehan)

All rows: Claude Code (Anthropic, CLI in VS Code), one working session on Sat 28 Nov 2026 on branch `area2-Rehan`. Claude Code read the repository, ran commands and wrote files. I reviewed each step and made the decisions.

| # | Task | Purpose | Prompt summary | Output used | What I checked |
| --- | --- | --- | --- | --- | --- |
| 1 | Code reading | Learn the endpoints, limits and status codes before writing tests | Read the project guide, my notes and the sale/void code, then report the endpoints, limits and differences from my notes | Endpoint table with code line references; 13 differences between `member-2.md` and the code | Read the endpoint table and the 13 differences; accepted that the code wins over my notes |
| 2 | OpenAPI spec | `openapi/openapi.yaml` for sale, void and supporting endpoints | Write OpenAPI 3.0.3 matching the code, with `x-` extensions for the code's quirks; validate with openapi-spec-validator | Spec (validates OK); later fixes: floats rejected on integer fields, requirement-based messages (A4, A5), void weakness note | Read the spec summary; confirmed the validator printed "OK"; committed it myself after review |
| 3 | Generator | EP + 3-point BVA test data from the spec | Build `tools/generator/generate.py`: read the spec and extensions, deterministic output, expected status from the rules | Generator and `cases.json` (111 cases); pinned `tools/generator/requirements.txt` | Checked the case counts (111) and the sample cases; checked that two runs gave identical output |
| 4 | API and integration tests | Tests in `tests/team/api/` with stock read back | conftest with login/CSRF/stock helpers and fixtures; generated, void, rules, repeats, flow, access and purchase tests; run on a fresh server | 143 tests; `reports/api/run-baseline.txt` and `results-baseline.xml` | Reviewed the pass/fail counts and each failure's classification (defect vs test problem) before committing |
| 5 | Expectations review | Expected results from requirements, not copied from code | Fix N1 expectation (A4), check every other expectation for the same problem | Changed expectations for quantity max message and booleans (A5); "" kept as default after my decision | Spotted that expectations were copied from the code; decided expectations must follow requirements; decided A5 covers booleans only and that "" keeps the default |
| 6 | Regeneration demo | Show the effect of changing two constraints | Quantity max 500, tax max 50 on a separate branch; regenerate, diff, run | `area2-Rehan-regen`: `reports/api/regen-diff.txt`, `run-regen.txt` | Checked that the regen result (501 and 50.01 now accepted) matched the prediction before running |
| 7 | Defects | Defect reports and GitHub Issues | Write N1–N6 with steps, expected/actual, evidence lines, severity, priority, triage; create Issues with labels via gh | `docs/defects/N1.md`–`N6.md`; Issues #1–#6 | Reviewed the severity/priority of each defect; after the UI evidence, lowered N4 from P1 to P2 |
| 8 | API coverage | Measure and raise API coverage | Compute coverage from the spec and tests; add tests for untested status codes and properties; explain unreachable codes | `docs/api-coverage.md`; `test_api_coverage.py` (13 tests); N6 found | Accepted the explanation for the 3 unreachable 403s after reading the role rule |
| 9 | Test plan and estimates | Lead document | Scope, risk-based approach, owners, environment, data, schedule, criteria, risks; three-point estimates | `docs/test-plan.md` | Corrected the schedule dates against the commit history; filled in actual hours myself |
| 10 | Traceability | Lead document | FR/BR → M1 unit tests → my API tests → E2E → result → defect; requirements coverage % | `docs/traceability.md` (100% covered, 75% passing with no open defect) | Required re-mapping to Malaika's scope.md IDs when they differed from my draft |
| 11 | RCA | Root cause analysis for the 2 major defects | 5 Whys + fishbone + corrective and preventive actions for N2 and N4 | `docs/defects/rca-N2.md`, `rca-N4.md` | Read both RCAs; chose N2 and N4 as the 2 major defects |
| 12 | Pareto | Defects by category | Categorise N1–N6, matplotlib chart with cumulative % | `docs/defects/pareto.md`, `reports/api/pareto.png`, `make_pareto.py` | Checked that the Pareto categories and counts match the defect list |
| 13 | Git and project docs | Commits, issue links, guide progress, use cases | Logical commits, link Issues into docs, tick done items in the guide, write my two use cases | Commits on `area2-Rehan`; `docs/use-cases/UC-M2-*.md` | Fixed commit authorship to my own account before pushing; closed the PR opened by mistake on the upstream repo |
| 14 | Defect log and triage | One shared defect log for the group | Log N7, N8 and DEF-01–05 as Issues; triage D1–D4, DEF-06, DEF-07; master table | Issues #8, #9, #12–#16, #19; `docs/defects/README.md` | Approved each triage decision (duplicate / not a defect / out of scope) |
| 15 | E2E automation of my use cases | Playwright tests for UC-M2-1 and UC-M2-2 | One test per flow using Member 3's fixtures; assert the UI and read stock back | `tests/team/e2e/test_e2e_m2_use_cases.py` (18 tests); `reports/e2e/run-m2.txt` | Reviewed the 2 failures; agreed N7 and N8 are real defects |
| 16 | GQM metrics for Member 3 | Defect density, requirements coverage, reopen rate | Compute from repository and GitHub data only; add to Member 3's GQM section | §2.1 in `docs/test-completion-report.md` (PR #22) | Checked the 3 numbers and that the method uses real data |
| 17 | Integration into main | Bring all members' work into the final branch with a green CI gate | Resolve conflicts, mark open-defect tests strict xfail, fix lint and one E2E timing issue, after-fix rerun | PRs #20, #26, #27; `reports/api/run-after-fix.txt` | Chose xfail(strict) over hiding failures; chose the merge order; told Member 3 about the changes to her files |
| 18 | Member 1 items while she was ill | Finish her remaining checklist items | Check the CFG/cyclomatic complexity, prepare the scope sign-off, update her checklist notes | PR #28; scope status update | Got the team's OK on scope before marking it agreed |
| 19 | Planning and guidance | Repository assessment, work plan, prompts for Claude Code | Claude (claude.ai chat): assess both candidate repos, plan my area, write each prompt from Claude Code's previous reply | Prompts used in rows 1–18; `docs/member-2.md` | Followed its prompts but reviewed every Claude Code reply before continuing |

AI output I did not accept as given:

- Claude Code first copied the code's messages as expected results. I made expectations follow the requirements (A4, A5).
- I decided that `""` keeps the default and that only booleans are rejected.
- I decided that void's 302 and 200 responses pass FR9 (scope.md; FR7 in the draft IDs) and are reported as a weakness.
- I lowered N4 to P2 after the E2E test showed the till blocks double clicks.
- I chose strict xfail for open defects in CI instead of removing or skipping the failing tests.

## Member 3

Tool: Antigravity (Google DeepMind, Gemini).

| Date | Purpose | Output | Checks run in the session | Checked by me |
| --- | --- | --- | --- | --- |
| 2026-11-28 | Risk register, exit criteria & Member 3 use cases | [risk-register.md](../risk-register.md), [UC-M3-1](../use-cases/UC-M3-1-make-sale-pos.md), [UC-M3-2](../use-cases/UC-M3-2-void-sale-recovery.md) | Cross-checked against [scope.md](../scope.md), `transactions/views.py`, `transactions/services.py`, and `pos.js` | |
| 2026-11-28 | Playwright E2E workflow automation | [tests/team/e2e/test_e2e_workflows.py](../../tests/team/e2e/test_e2e_workflows.py), [reports/e2e/e2e-run.txt](../../reports/e2e/e2e-run.txt) | Ran `pytest tests/team/e2e -v` against seeded isolated server: 2/2 passed (keyboard nav, rejected values, stock read-back) | |
| 2026-11-28 | Lighthouse & axe-core audits + Dashboard fix | [tools/run_accessibility_audit.py](../../tools/run_accessibility_audit.py), [dashboard.html](../../store/templates/store/dashboard.html), [style.css](../../static/css/style.css), [accessibility-report.md](../accessibility-report.md) | Executed before & after Lighthouse + `axe-core`; Dashboard Lighthouse Accessibility 95 -> 100, `axe-core` 1 (20 nodes) -> 0 | |
| 2026-11-28 | Access matrix, RBAC checks, `pip-audit`, OWASP ZAP passive scan | [access-matrix.md](../access-matrix.md), [tests/team/security/test_access_matrix.py](../../tests/team/security/test_access_matrix.py), [tools/run_zap_passive.py](../../tools/run_zap_passive.py), [security-report.md](../security-report.md) | Ran `pytest tests/team/security -v` (35/35 pass), `pip-audit --local` (0 CVEs), ZAP 2.17.0 passive scan (0 High) | |
| 2026-11-28 | k6 load test & crash failure-and-recovery test | [tests/team/perf/load_test.js](../../tests/team/perf/load_test.js), [tools/run_k6_load.py](../../tools/run_k6_load.py), [tests/team/perf/recovery_test.py](../../tests/team/perf/recovery_test.py), [performance-report.md](../performance-report.md) | Ran `k6` (898 reqs, p95 228.6ms, 1.00% err) & recovery test (2.49s recovery, 0 orphan sales, `consistency_verified=true`) | |
| 2026-11-28 | Lead reports: weekly progress, GQM metrics & test completion report | [weekly-progress.md](../weekly-progress.md), [test-completion-report.md](../test-completion-report.md), [member-3.md](../member-3.md) | Verified all cited counts, timings, and paths against saved JSON/text reports and full `pytest` run | |
| 2026-11-28 | Audit gap remediation (5×5 risk matrix, 4×65s k6, 3-screen Lighthouse, 12 UC-M3 + 6 Playwright RBAC tests, ZAP-via-PW, completion report updates) | [risk-matrix-5x5.png](../../reports/risk-matrix-5x5.png), [test_playwright_access.py](../../tests/team/security/test_playwright_access.py), [test_e2e_workflows.py](../../tests/team/e2e/test_e2e_workflows.py), [k6-runs-summary.json](../../reports/perf/k6-runs-summary.json), [accessibility-report.md](../accessibility-report.md), [security-report.md](../security-report.md), [performance-report.md](../performance-report.md), [test-completion-report.md](../test-completion-report.md) | Executed 4×65s k6 runs (`0%` 1VU fail, `≤1.35%` 5VU fail), 18/18 Playwright E2E+RBAC tests, ZAP passive via Playwright proxy (`0` High), 3-screen Lighthouse+axe (Dashboard `100`, Till `96`, Void `100`), full pytest + flake8 check | |

This record covers help from AI tools in our working sessions. Add any other AI use, including any used for the earlier unit tests and view tests.



# 11. Release or hold decision

### Decision: **HOLD (NO-GO for Production Release)**

Evaluated against the numeric exit criteria (`EC-1`–`EC-5`) defined in [risk-register.md](../risk-register.md#3-exit-criteria-release-gate):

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

**Note on the number of criteria.** The brief asks for actual against target for three release criteria. The group defined five numeric exit criteria (EC-1 to EC-5, [risk-register.md](../risk-register.md)); all five are shown above. The decision rule is that every criterion must pass.


# Items NOT AVAILABLE

- axe-core version is not recorded in the reports
- Member 1 three-point estimates and actual effort: none recorded; docs/area1-checklist.md lists the effort log as Missing
- current branch-protection settings screenshot (Member 1 was in hospital; only reports/ci/rule-with-approvals-earlier.png, an earlier version, exists)
- no Lighthouse screenshot image in the repository; only the HTML/JSON reports
