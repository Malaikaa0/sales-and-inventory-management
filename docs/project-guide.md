# Project guide

SE3002 Software Quality Engineering final project. This guide covers setup on your own computer, how we work in Git, who does what, and what is done so far.

| | |
| --- | --- |
| Our repository | https://github.com/Malaikaa0/sales-and-inventory-management |
| Upstream | https://github.com/munuhee/sales-and-inventory-management |
| Licence | MIT ([LICENSE](../LICENSE)) |
| Baseline tag | `baseline-v0` |
| Baseline commit | `0733e7216e88168fe235cd29e3a37840be2ad3fe` |

## 1. Set up your computer

These steps are for Windows PowerShell.

### 1.1 Install first

- [Git](https://git-scm.com/downloads)
- [Python 3.12](https://www.python.org/downloads/)
- Only for PDF receipts and invoices: the GTK3 runtime, see the [WeasyPrint guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows)

You need write access to push. Ask Member 1 to add your GitHub account under **Settings > Collaborators**.

### 1.2 Clone

The project setup is on the `area1-malaika` branch, not yet on `main`.

```powershell
git clone https://github.com/Malaikaa0/sales-and-inventory-management.git
cd sales-and-inventory-management
git switch area1-malaika
git remote add upstream https://github.com/munuhee/sales-and-inventory-management.git
```

Set your own name and email, so your commits count as yours:

```powershell
git config user.name "Your Name"
git config user.email "you@example.com"
```

### 1.3 Install the dependencies

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install pytest==9.2.0 pytest-django==4.14.0 coverage==7.17.5
```

If PowerShell blocks the activation script, run this first, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### 1.4 Seed and run

```powershell
$env:DEBUG="True"
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000. `$env:DEBUG` and the activated environment last only in the current window.

| Username | Role |
| --- | --- |
| `admin` | Admin |
| `manager` | Executive |
| `cashier` | Operative |

All three use the password `demo-pass-123`. This is synthetic demo data for local use only.

### 1.5 Reset between runs

Stop the server, then:

```powershell
Remove-Item db.sqlite3
python manage.py migrate
python manage.py seed_demo
```

### 1.6 Run our tests

```powershell
$env:DEBUG="True"
python -m pytest
```

With branch coverage:

```powershell
python -m coverage run -m pytest
python -m coverage report                              # in scope
python -m coverage report --omit="*/migrations/*"      # whole project
```

Our tests go in `tests/team/`. Upstream tests earn no marks.

## 2. How we work in Git

1. Work on your own branch, started from `area1-malaika`:

    ```powershell
    git switch area1-malaika
    git pull
    git switch -c area2-yourname     # or area3-yourname
    ```

2. Commit your own work from your own account. Commit history is checked in the viva.
3. Add files by name, then check what is staged:

    ```powershell
    git add tests/team/api
    git status
    git commit -m "Short description of the change"
    git push -u origin area2-yourname
    ```

4. Merge through pull requests. The current CI ([ci.yml](../.github/workflows/ci.yml)) runs only for `main`, and it does not yet include our team tests, SonarQube or mutation.
5. Do not change upstream application code, except for a documented fix made through a pull request.
6. Never commit `.venv/`, `db.sqlite3` or `.env`.

## 3. Folders

| Folder | Contents |
| --- | --- |
| `tests/team/unit` | Unit tests |
| `tests/team/api` | API and integration tests |
| `tests/team/e2e` | Playwright browser tests |
| `tests/team/security` | Access checks |
| `tests/team/perf` | k6 scripts and the recovery test |
| `tools/generator` | Test data generator |
| `openapi` | OpenAPI specification |
| `docs` | Test management documents |
| `reports` | Tool output and evidence |

## 4. Done so far

| Item | Status |
| --- | --- |
| `baseline-v0` tag and `upstream` remote | Done |
| Folder structure and `pytest.ini` | Done |
| Setup, seed and reset instructions | Done, checked on a fresh clone |
| Unit tests | 222 pass (`tests/team/unit`) |
| In-scope coverage ([scope](scope.md#unit-coverage-scope)) | Statements 100%, branches 100% |
| Whole-project coverage | 71.8% combined |
| SonarQube | [sonar-triage.md](sonar-triage.md); screenshots not taken |
| Control flow graphs | [cfg-complexity.md](cfg-complexity.md), to be checked against the code |
| MCC, MC/DC and decision tables | [mcc-mcdc.md](mcc-mcdc.md) |
| `docs/scope.md` | Agreed by all three members on 29 Nov 2026; repository registered in the shared sheet |
| OpenAPI spec and EP/BVA generator | Done: [openapi.yaml](../openapi/openapi.yaml) validates; [generate.py](../tools/generator/generate.py) gives 111 deterministic cases |
| Regeneration demo (quantity max 500, tax max 50) | Done on branch `area2-Rehan-regen`: `reports/api/regen-diff.txt`, `run-regen.txt` |
| API and integration tests | Done: 143 tests in [tests/team/api](../tests/team/api), 137 pass, 6 fail on defects ([run](../reports/api/run-baseline.txt)) |
| API coverage | Done: [api-coverage.md](api-coverage.md), 24/27 status codes (all reachable), 25/25 response properties |
| Defects | N1–N6 logged ([docs/defects](defects), GitHub Issues #1–#6); D1–D4 in [test-plan.md](test-plan.md); DEF-01–DEF-07 in [defects.md](defects.md) (`DEF-01`–`DEF-03` fixed) |
| RCA and Pareto | Done: [rca-N2.md](defects/rca-N2.md), [rca-N4.md](defects/rca-N4.md), [pareto.md](defects/pareto.md) |
| Test plan and three-point estimates | Done: [test-plan.md](test-plan.md) (M2 actual hours pending) |
| Traceability | Done: [traceability.md](traceability.md), 12/12 requirements covered |
| Risk register & exit criteria | Done: [risk-register.md](risk-register.md) (5×5 scale, [matrix PNG](../reports/risk-matrix-5x5.png), numeric exit criteria `EC-1`–`EC-5`) |
| Member 3 E2E, a11y, security, perf & reports | Done: 12 UC-M3 E2E + 6 Playwright RBAC + 35 Django security tests; 3-screen Lighthouse/axe (Dashboard `95→100`); ZAP-via-Playwright; 4×65s k6 runs + recovery; [test-completion-report.md](test-completion-report.md) |
| AI-use record | Updated by Member 1, Member 2, and Member 3: [ai-use-record.md](ai-use-record.md) |

## 5. Work division

Marks are the group marks from the rubric. The 20 viva marks are individual.

### Member 1 (Malaika): static analysis, white-box, mutation, CI (34 marks)

- [x] Baseline and project setup
- [x] Scope document: two workflows, at least 8 requirements (3 or more per workflow), 4 business rules, 2 roles (agreed 29 Nov; finalised by Member 2 on behalf of Member 1)
- [x] Unit tests: in-scope statement and branch coverage 100%
- [x] MCC table and MC/DC pairs for the critical module
- [x] SonarQube metrics, control flow graph and cyclomatic complexity. Screenshots are in [reports/sonar/screenshots](../reports/sonar/screenshots/README.md). CFG and V(G) were checked against the code (6 and 19 confirmed, line numbers now +2) by **Member 2 on behalf of Member 1**, 28 Nov; see [cfg-complexity.md](cfg-complexity.md)
- [x] Mutation testing: 2 custom operators, surviving mutants analysed ([mutation.md](mutation.md))
- [ ] CI quality gate, one fix pull request, one blocked pull request. Gate on `main` since #10 (no `continue-on-error`). Fix PR #11 went red (`e2d1f1d`) then green (`bccb9fe`) and is merged. The blocked PR #17 is open and its checks were re-running on 28 Nov. Branch protection on `main` is enabled (confirmed protected via the GitHub API on 29 Nov; settings read by Member 1 via the API on 28 Nov: 4 required checks, PR required, no approvals, no bypass, force pushes blocked). Current-settings screenshot not available because Member 1 was in hospital; `reports/ci/rule-with-approvals-earlier.png` shows an earlier version. Status checked by **Member 2 on behalf of Member 1**; Member 1 to confirm protection and #17's final result

### Member 2: API testing and data generation (31 marks)

- [x] OpenAPI specification for the workflow endpoints
- [x] Generator for equivalence classes and 3-point boundary values
- [x] Change two constraints, regenerate and show the effect
- [x] API and integration tests: rejections, invalid transitions, repeated requests, record read-back
- [ ] Lead: test plan, three-point estimates, traceability matrix (done; actual hours pending)
- [x] Lead: defects, root cause analysis for 2 major defects, Pareto chart

### Member 3: use cases, usability, security, performance (35 marks)

- [x] Use case specifications and Playwright automation ([UC-M3-1](use-cases/UC-M3-1-make-sale-pos.md), [UC-M3-2](use-cases/UC-M3-2-void-sale-recovery.md), `tests/team/e2e/`)
- [x] Two browser tests (one per workflow), including a rejected value and keyboard navigation
- [x] Lighthouse and axe-core, fix one screen, before and after reports ([accessibility-report.md](accessibility-report.md))
- [x] Access matrix, 4 or more automated access checks, ZAP passive scan, dependency audit ([access-matrix.md](access-matrix.md), [security-report.md](security-report.md))
- [x] k6 load runs and one failure-and-recovery test ([performance-report.md](performance-report.md), `tests/team/perf/`)
- [x] Lead: risk register (8 product and 2 project risks), exit criteria ([risk-register.md](risk-register.md))
- [x] Lead: weekly progress reports, GQM metrics, test completion report ([weekly-progress.md](weekly-progress.md), [test-completion-report.md](test-completion-report.md))

### Everyone

- Write and automate **two use cases each**, with at least 2 alternative and 2 exception flows per use case.
- Log defects as GitHub Issues with severity, priority, status and triage decision.
- Record estimated and actual effort.
- Record your use of AI tools in [ai-use-record.md](ai-use-record.md).
- Understand every component. The viva covers all of them.

## 6. Order of work

1. Agree the two workflows and register the repository in the shared sheet. The deadline is 5 days from the announcement.
2. Agree the draft [scope.md](scope.md): make a sale and void a sale.
3. Write the risk register and estimates. Risk level decides test technique and depth.
4. Start each area: unit, API, browser tests.
5. Mutation and the CI gate, once the tests are stable.
6. Security, performance, completion report and final package.

## 7. Final submission

- One PDF report and a zip of the repository, including the `.git` folder.
- File names: `Project_RollNumber1_RollNumber2_RollNumber3_Section.zip` and `.pdf`.
- The PDF contains the scope, risk register, traceability table, all results, area ownership, AI-use record and evidence links.
- It ends with a release or hold decision, showing actual against target for three release criteria.

The assignment brief is the authority if this guide differs from it.
