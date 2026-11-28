# AI-use record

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
| 2026-11-27 | Progress summary and work division | Summary in chat; [project-guide.md](project-guide.md) | Ran the team tests; ran the setup steps on a fresh clone | Read the guide and agreed the work division with the team |
| 2026-11-27 | Publishing existing work | Committed and pushed two test files; updated the guide | Ran the team tests | Checked the files and the commit on GitHub |
| 2026-11-28 | Coverage run and failure triage | No failures at the start: 121 tests passed | Ran line and branch coverage | Read the coverage report |
| 2026-11-28 | MCC tests | `test_mcc_loyalty.py`, 10 cases. The file named in the request was not found, so it was written from the code | Ran the tests; each case asserts its own condition values | Compared the cases with the loyalty conditions in the code |
| 2026-11-28 | Tests for uncovered code and rule rows | `test_store_and_admin.py`, `test_void_rules.py` | Ran all unit tests: 147 passed | Read the new tests and the passing run |
| 2026-11-28 | Candidate defects | D1 to D4 in [test-plan.md](test-plan.md) | D1 to D3 reproduced with a temporary test; D4 is shown by an existing team test | Read each candidate and its input/expected/actual |
| 2026-11-28 | Scope draft | [scope.md](scope.md): workflows, requirements, business rules, roles | Compared with the source; not agreed by the team | Reviewed the workflows, rules and roles; agreed by the team on 29 Nov |
| 2026-11-28 | Coverage justification | "Unit coverage" in [test-plan.md](test-plan.md) | Branch coverage report | Checked the in-scope list matches `.coveragerc` |
| 2026-11-28 | MCC, MC/DC and decision tables | [mcc-mcdc.md](mcc-mcdc.md) | MCC rows match the test cases | Checked each MC/DC pair flips only one condition |
| 2026-11-28 | This record | [ai-use-record.md](ai-use-record.md) |  | Reviewed my rows |
| 2026-11-28 | Coverage scope | `.coveragerc`, scope reasons, both coverage figures | Ran all unit tests with both reports | Checked both figures in the report |
| 2026-11-28 | Account model and form branch tests | `test_account_models.py` | 162 tests passed; in-scope coverage 100% | Read the tests and the 100% report |
| 2026-11-28 | SonarQube analysis and triage | `sonar-project.properties`, `reports/sonar/`, [sonar-triage.md](sonar-triage.md) | Values read from the saved JSON; flagged lines read in the source | Looked at the SonarQube dashboard and the triage reasons |
| 2026-11-28 | Control flow graphs and complexity | [cfg-complexity.md](cfg-complexity.md) | Script checked counts and path independence; Sonar counting tested with a probe; diagrams not rendered | Recounted the decisions for the main function by hand |
| 2026-11-28 | Removing personal fields | Author and email fields removed from `reports/sonar/`, including from unpushed commits | Searched the saved JSON for email addresses | Checked no email addresses remain |
| 2026-11-28 | Quality gate and two scans | `SQE-gate` on the server, scoped and whole repository results in `reports/sonar/`, [sonar-triage.md](sonar-triage.md) | Read gate conditions and results back from the API | Checked the gate conditions on the SonarQube server |
| 2026-11-28 | Accepted issue reasons and defect drafts | [sonar-triage.md](sonar-triage.md), [defects.md](defects.md) (DEF-01, DEF-02) | Read the flagged templates and styles; rendered the dashboard to confirm both defects; no screen reader check | Looked at the dashboard to confirm both defects |
| 2026-11-28 | Mutation setup and custom operators | `tools/mutation/` | Operators checked against examples and compiled on the target files | Read the custom operator code and the example mutations |
| 2026-11-28 | Mutation sessions | Raw results in `reports/mutation/` | Three full sessions; two earlier attempts failed on errors in the run script and produced no results | Read the final session results; did not rerun the failed attempts |
| 2026-11-28 | Tests for surviving mutants | `test_mutation_gaps.py`, `tests/team/conftest.py`, lint formatting of older unit tests | Unit tests pass; flake8 passes; confirmed by the final session | Read the new tests and saw them pass |
| 2026-11-28 | Survivor analysis | [mutation.md](mutation.md) | Final survivors match the listed equivalent mutants; equivalence arguments not independently reviewed | Read the equivalence arguments; not independently reviewed by me |
| 2026-11-28 | CI quality gate | `ci.yml`, `tools/ci/`, `requirements-dev.txt`, [ci.md](ci.md) | Test and mutation steps run in a Linux container; the workflow has not run on GitHub | Read the workflow file; later saw it run green on GitHub (PR #10) |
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
| 2026-11-28 | CI evidence pull request | Six screenshots taken by Member 1 copied to `reports/ci/`; evidence section in [ci.md](ci.md#evidence); [area1-checklist.md](area1-checklist.md) | Copies compared with the originals by SHA-256; run URLs, commits and conclusions read with `gh`; each image viewed | Viewed each evidence image |
| 2026-11-28 | Branch rule change | [ci.md](ci.md#how-the-gate-blocks-a-merge) and [area1-checklist.md](area1-checklist.md) updated after approvals were removed | Rule read back with the GitHub API | Checked the branch rule in GitHub settings |
| 2026-11-28 | Blocked merge evidence | `reports/ci/blocked-merge.png`, taken by Member 1; [ci.md](ci.md#evidence) and [area1-checklist.md](area1-checklist.md) updated | Copy compared by SHA-256; image viewed; run `46162699895` read with `gh` | Viewed the blocked merge screenshot |
| 2026-11-28 | Two further screenshots | `pr17-blocked-full.png` and `rule-no-approvals.png` added to `reports/ci/` | Viewed and compared by SHA-256: the first duplicates `blocked-merge.png`; the second shows approvals still ticked, so the item stays Missing | Agreed the item stays Missing (approvals still ticked) |
| 2026-11-28 | Checklist extension to every Member 1 brief item | [area1-checklist.md](area1-checklist.md) | Read the brief and the Member 1 documents; searched the other branches for effort records; read pull request states, a CI run log and the branch rule with `gh`; checked relative links and anchors | Read the extended checklist against the brief |
| 2026-11-28 | Disallowed state change, coverage figures, prompts file, deployment note | [scope.md](scope.md#disallowed-state-changes), [test-plan.md](test-plan.md#unit-coverage), empty [ai-prompts.md](ai-prompts.md), [ci.md](ci.md#deployment), [area1-checklist.md](area1-checklist.md) | Read the sale routes, views, service and admin; ran `test_void_forbidden_for_cashier`; ran 224 unit tests with both coverage reports; checked the repository for deployment files | Read the disallowed-transition test and its passing run |
| 2026-11-28 | Admin sale rule tests and fixes to out-of-date text | AI-written [test_admin_sale_rules.py](../tests/team/unit/test_admin_sale_rules.py); [scope.md](scope.md#disallowed-state-changes), [test-plan.md](test-plan.md#candidate-defects), [ci.md](ci.md#thresholds-and-why), [project-guide.md](project-guide.md), [area1-checklist.md](area1-checklist.md), this record | Ran the 2 new tests and flake8 on them; ran 226 unit tests with both coverage reports; read the quantity check in `services.py`; read the GitHub Issues with `gh` and the triage record on another branch | Read the 2 new admin tests and their passing run |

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
| 2026-11-28 | Risk register, exit criteria & Member 3 use cases | [risk-register.md](risk-register.md), [UC-M3-1](use-cases/UC-M3-1-make-sale-pos.md), [UC-M3-2](use-cases/UC-M3-2-void-sale-recovery.md) | Cross-checked against [scope.md](scope.md), `transactions/views.py`, `transactions/services.py`, and `pos.js` | |
| 2026-11-28 | Playwright E2E workflow automation | [tests/team/e2e/test_e2e_workflows.py](../tests/team/e2e/test_e2e_workflows.py), [reports/e2e/e2e-run.txt](../reports/e2e/e2e-run.txt) | Ran `pytest tests/team/e2e -v` against seeded isolated server: 2/2 passed (keyboard nav, rejected values, stock read-back) | |
| 2026-11-28 | Lighthouse & axe-core audits + Dashboard fix | [tools/run_accessibility_audit.py](../tools/run_accessibility_audit.py), [dashboard.html](../store/templates/store/dashboard.html), [style.css](../static/css/style.css), [accessibility-report.md](accessibility-report.md) | Executed before & after Lighthouse + `axe-core`; Dashboard Lighthouse Accessibility 95 -> 100, `axe-core` 1 (20 nodes) -> 0 | |
| 2026-11-28 | Access matrix, RBAC checks, `pip-audit`, OWASP ZAP passive scan | [access-matrix.md](access-matrix.md), [tests/team/security/test_access_matrix.py](../tests/team/security/test_access_matrix.py), [tools/run_zap_passive.py](../tools/run_zap_passive.py), [security-report.md](security-report.md) | Ran `pytest tests/team/security -v` (35/35 pass), `pip-audit --local` (0 CVEs), ZAP 2.17.0 passive scan (0 High) | |
| 2026-11-28 | k6 load test & crash failure-and-recovery test | [tests/team/perf/load_test.js](../tests/team/perf/load_test.js), [tools/run_k6_load.py](../tools/run_k6_load.py), [tests/team/perf/recovery_test.py](../tests/team/perf/recovery_test.py), [performance-report.md](performance-report.md) | Ran `k6` (898 reqs, p95 228.6ms, 1.00% err) & recovery test (2.49s recovery, 0 orphan sales, `consistency_verified=true`) | |
| 2026-11-28 | Lead reports: weekly progress, GQM metrics & test completion report | [weekly-progress.md](weekly-progress.md), [test-completion-report.md](test-completion-report.md), [member-3.md](member-3.md) | Verified all cited counts, timings, and paths against saved JSON/text reports and full `pytest` run | |
| 2026-11-28 | Audit gap remediation (5×5 risk matrix, 4×65s k6, 3-screen Lighthouse, 12 UC-M3 + 6 Playwright RBAC tests, ZAP-via-PW, completion report updates) | [risk-matrix-5x5.png](../reports/risk-matrix-5x5.png), [test_playwright_access.py](../tests/team/security/test_playwright_access.py), [test_e2e_workflows.py](../tests/team/e2e/test_e2e_workflows.py), [k6-runs-summary.json](../reports/perf/k6-runs-summary.json), [accessibility-report.md](accessibility-report.md), [security-report.md](security-report.md), [performance-report.md](performance-report.md), [test-completion-report.md](test-completion-report.md) | Executed 4×65s k6 runs (`0%` 1VU fail, `≤1.35%` 5VU fail), 18/18 Playwright E2E+RBAC tests, ZAP passive via Playwright proxy (`0` High), 3-screen Lighthouse+axe (Dashboard `100`, Till `96`, Void `100`), full pytest + flake8 check | |

This record covers help from AI tools in our working sessions. Add any other AI use, including any used for the earlier unit tests and view tests.
