# Member 1 checklist

Checked on 2026-11-28 against the [assignment brief](https://github.com/Malaikaa0/sales-and-inventory-management/blob/area1-malaika/docs/SQE_Final_Project_Fall_2026.pdf) (on `area1-malaika`, not on this branch).

- **Done:** a file or URL shows it.
- **Partial:** some proof exists, but part of the item is unmet or unchecked.
- **Missing:** no proof found.
- **Not applicable:** the item does not apply, for the reason given.

The two use cases and defect logging that every member owes are not in this list.

## Summary

| Item | Status | Main proof | What is not met |
| --- | --- | --- | --- |
| [Baseline](#baseline) | Done | Tag [baseline-v0](https://github.com/Malaikaa0/sales-and-inventory-management/tree/baseline-v0) | |
| [Scope](#scope) | Partial | [scope.md](scope.md) | Draft, not agreed; registration not shown |
| [Unit coverage](#unit-coverage) | Partial | [test-plan.md](test-plan.md#unit-coverage) | 100% in the chosen scope only |
| [MCC and MC/DC](#mcc-and-mcdc) | Done | [mcc-mcdc.md](mcc-mcdc.md) | |
| [SonarQube](#sonarqube) | Done | [sonar-triage.md](sonar-triage.md) | |
| [CFG and complexity](#cfg-and-complexity) | Partial | [cfg-complexity.md](cfg-complexity.md) | Graphs not yet checked against the code |
| [Mutation](#mutation) | Done | [mutation.md](mutation.md) | |
| [CI gate](#ci-gate) | Partial | [ci.yml](../.github/workflows/ci.yml) | Other members' tests not yet on `main`; only changed target files are mutated |
| [Fix pull request](#fix-pull-request-11) | Done | [#11](https://github.com/Malaikaa0/sales-and-inventory-management/pull/11) | |
| [Blocked pull request](#blocked-pull-request-17) | Done | [#17](https://github.com/Malaikaa0/sales-and-inventory-management/pull/17) | |
| [Effort log](#effort-log) | **Missing** | None | No estimate and no actual effort for Member 1 |
| [AI use record](#ai-use-record) | Partial | [ai-use-record.md](ai-use-record.md) | "Checked by me" is empty; no prompts pasted yet |

## Baseline

| Item | Status | Proof |
| --- | --- | --- |
| Upstream URL, licence and exact commit | Done | [scope.md](scope.md#system-under-test): commit `0733e7216e88168fe235cd29e3a37840be2ad3fe` |
| Baseline saved in Git | Done | Tag [baseline-v0](https://github.com/Malaikaa0/sales-and-inventory-management/tree/baseline-v0); `git ls-remote --tags origin` shows it at that commit |
| Install, start, seed and reset commands | Done | [README](../README.md#setup-seed-and-reset); [project-guide.md](project-guide.md#4-done-so-far) records a check on a fresh clone |

## Scope

| Item | Status | Proof |
| --- | --- | --- |
| Two workflows with start, action and outcome; shared records | Done | [scope.md](scope.md#module-and-workflows) |
| At least 8 requirements, 4 business rules, 2 roles | Done | [scope.md](scope.md#functional-requirements): FR1 to FR10, BR1 to BR4, two roles |
| Test basis | Partial | [scope.md](scope.md#test-basis): its assumptions are still "to be confirmed by the team" |
| Agreed by the team | **Missing** | [scope.md](scope.md) says **Status: draft** |
| Registered in the section's shared sheet | **Missing** | No proof in the repository |
| A disallowed state change from Completed chosen and tested | Done | [scope.md](scope.md#disallowed-state-changes): delete or edit through the admin, tested by [test_admin_sale_rules.py](../tests/team/unit/test_admin_sale_rules.py) |

## Unit coverage

| Item | Status | Proof |
| --- | --- | --- |
| 100% statement and branch coverage in scope | Done | Run [46160834242](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160834242), `main` at `086d916`: statements 1033 of 1033, branches 122 of 122; 235 tests passed |
| All server-side business logic, uncovered code justified | Partial | [scope.md](scope.md#unit-coverage-scope) lists and justifies the exclusions. They include `bills`, `invoice` and most of `accounts`. Whole project: 71.8% in [test-plan.md](test-plan.md#unit-coverage), with no saved report |
| All four business rules covered | Done | [tests/team/unit/](../tests/team/unit/); rule-to-test tables in [mcc-mcdc.md](mcc-mcdc.md#decision-tables) |
| Written figures match the current code | Done | [test-plan.md](test-plan.md#unit-coverage): measured at `ca49070` plus `test_admin_sale_rules.py`, 226 unit tests |

## MCC and MC/DC

| Item | Status | Proof |
| --- | --- | --- |
| Complete MCC table for the critical decision | Done | [mcc-mcdc.md](mcc-mcdc.md#mcc-table): 10 possible rows of 16, tested by [test_mcc_loyalty.py](../tests/team/unit/test_mcc_loyalty.py) |
| MC/DC pairs from the table | Done | [mcc-mcdc.md](mcc-mcdc.md#mcdc-pairs): pairs for C2 and C4. C1 and C3 have none, [with the reason](mcc-mcdc.md#why-c1-and-c3-cannot-be-varied-independently) |
| Decision tables for rules with two or more conditions | Done | [mcc-mcdc.md](mcc-mcdc.md#decision-tables): DT1 to DT6 |

## SonarQube

| Item | Status | Proof |
| --- | --- | --- |
| Run on the project, raw results saved | Done | [reports/sonar/](../reports/sonar/) and [whole repository](../reports/sonar/whole/) |
| Each metric and rating explained | Done | [sonar-triage.md](sonar-triage.md#metrics-in-plain-words) |
| Screenshots | Done | [reports/sonar/screenshots/](../reports/sonar/screenshots/README.md), taken by an automated script, not by a team member |

Limits: the figures in [sonar-triage.md](sonar-triage.md) were taken before the later fixes and exclusions; the triage is still a proposal; only the 20 scoped issues are triaged, not the other whole-repository issues.

## CFG and complexity

| Item | Status | Proof |
| --- | --- | --- |
| CFG and hand-calculated V(G) for a business-rule function | Done | [cfg-complexity.md](cfg-complexity.md): `void_sale` 6, `create_sale` 19 |
| Comparison with SonarQube | Done | [cfg-complexity.md](cfg-complexity.md#comparison-with-sonarqube); [function-complexity-issues.json](../reports/sonar/function-complexity-issues.json) |
| Graphs checked against the code by Member 1 | **Missing** | The document still says **To check**; the [AI use record](ai-use-record.md) says the diagrams were not rendered in that session |

## Mutation

| Item | Status | Proof |
| --- | --- | --- |
| Tool run on the business-rule code, score reported | Done | [mutation.md](mutation.md#results): 591 of 608 (97.2%); same result in run [46160834242](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160834242) |
| At least 2 custom operators from the business rules | Done | [sqe_operators.py](../tools/mutation/sqe_operators.py) |
| At least 15 survivors analysed, killable ones killed | Done | [mutation.md](mutation.md#surviving-mutants-analysed); [test_mutation_gaps.py](../tests/team/unit/test_mutation_gaps.py) |
| Raw results | Done | [reports/mutation/](../reports/mutation/) |

Limits: the local sessions ran with uncommitted changes on `ec38112` ([final.revision.txt](../reports/mutation/final.revision.txt)); the equivalent-mutant arguments have not been independently reviewed.

## CI gate

| Item | Status | Proof |
| --- | --- | --- |
| Workflow with lint, tests and coverage, SonarQube gate and mutation | Done | [ci.yml](../.github/workflows/ci.yml) |
| Thresholds and reasons | Done | [ci.md](ci.md#thresholds-and-why) |
| All four checks pass on a pull request | Done | [46159501791](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46159501791) |
| Full mutation run on `main` passes | Done | [46160834242](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46160834242) (591 of 608) |
| Gate fails on an added bug | Done, locally only | [probe-with-bug-gate.json](../reports/sonar/gate-proof/probe-with-bug-gate.json) |
| All the group's tests run on `main` | Partial | `main` has the unit tests and Member 1's browser tests. The others are in open pull request [#20](https://github.com/Malaikaa0/sales-and-inventory-management/pull/20) |
| Mutation on every pull request | Partial | Only changed target files are mutated ([ci.md](ci.md#mutation-on-pull-requests)) |
| Blocks deployment on failure | Not applicable (the CI pipeline has no deployment step; deployment is manual) | [ci.md](ci.md#deployment) |

## Fix pull request (#11)

| Item | Status | Proof |
| --- | --- | --- |
| Pull request with defect, root cause, test and fix | Done | https://github.com/Malaikaa0/sales-and-inventory-management/pull/11 |
| Red before the fix (`e2d1f1d`) | Done | [46158578375](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158578375) |
| Green after the fix (`bccb9fe`) | Done | [46158779876](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158779876) |
| Merged | Done | [203950](../reports/ci/Screenshot%202026-11-28%20203950.png) |
| Own screenshot of the red and green run pages | **Missing** | Only [automated captures](ci.md#automated-captures) |

## Blocked pull request (#17)

| Item | Status | Proof |
| --- | --- | --- |
| Opened and not merged | Done | https://github.com/Malaikaa0/sales-and-inventory-management/pull/17 |
| Checks fail for a real reason | Done | [46158780829](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46158780829); [203856](../reports/ci/Screenshot%202026-11-28%20203856.png) |
| Screenshot showing that merging is blocked | Done | [blocked-merge.png](../reports/ci/blocked-merge.png) and [pr17-blocked-full.png](../reports/ci/pr17-blocked-full.png) (the same image); run [46162699895](https://github.com/Malaikaa0/sales-and-inventory-management/actions/runs/46162699895) |

## Branch protection on `main`

Read through the GitHub API on 2026-11-28: required checks `Lint`, `Mutation testing`, `SonarQube quality gate`, `Tests and coverage`; pull request required; branches must be up to date; no approvals required; no bypass, including for administrators; force pushes and deletions off.

| Item | Status | Proof |
| --- | --- | --- |
| Pull request required, four checks required, branch up to date | Done | [204711](../reports/ci/Screenshot%202026-11-28%20204711.png), taken while 1 approval was still set |
| Screenshot of no approvals required (current rule) | **Missing** | No screenshot of the rule after the change; so far only the API reading above. [rule-with-approvals-earlier.png](../reports/ci/rule-with-approvals-earlier.png) still shows 1 approval |
| No bypass, force push or deletion | Done | [204305](../reports/ci/Screenshot%202026-11-28%20204305.png) |
| Rule exists for `main` | Done | [204547](../reports/ci/Screenshot%202026-11-28%20204547.png) |
| Merge refused because of a failing check | Done | [blocked-merge.png](../reports/ci/blocked-merge.png): failing required checks and a disabled merge button |

## Effort log

| Item | Status | Proof |
| --- | --- | --- |
| Three-point estimate for Member 1's area | **Missing** | None found. The estimates on [area1-malaika](https://github.com/Malaikaa0/sales-and-inventory-management/blob/area1-malaika/docs/test-plan.md) are Member 2's, and those in [weekly-progress.md](https://github.com/Malaikaa0/sales-and-inventory-management/blob/area1-malaika/docs/weekly-progress.md) are Member 3's |
| Actual effort compared with the estimate | **Missing** | None found |

## AI use record

| Item | Status | Proof |
| --- | --- | --- |
| Tool, purpose and output | Done | [ai-use-record.md](ai-use-record.md) |
| What the member checked or changed | **Missing** | Every "Checked by me" cell is empty. "Checks run in the session" are the tool's own checks |
| Prompts kept | **Missing** | [ai-prompts.md](ai-prompts.md) has the sections, with no prompts pasted yet |
| All AI use covered | Partial | The record covers one tool's working sessions and asks for any other use to be added |
