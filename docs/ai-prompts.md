# AI prompts

The prompts used with AI tools, kept as the brief requires. What each session produced and how it was checked is in ai-use-record.md.

Note: The prompts for Claude Code below were drafted in a Claude chat conversation and pasted by me into Claude Code. The revised versions below preserve the original tasks and technical requirements while clarifying my role in directing the work, making technical decisions and reviewing the implementation. Claude Code assisted with coding, execution and documentation. Where a prompt was sent with a small change (for example, a filename filled in), this is marked.

## 2026-11-27: Claude Code (Anthropic), model Claude Sonnet 5.5

Purposes in the record: baseline and project structure, setup instructions, Git history, progress summary and work division, publishing existing work.

text

```
(paste the 2026-11-27 prompts from the Claude Code session history here; their exact text is not reproduced in this file)
```

## 2026-11-28: Claude Code (Anthropic), model Claude Sonnet 5.5

Purposes in the record: coverage and tests, scope, MCC and MC/DC, SonarQube, complexity, mutation, CI gate, pull requests, use cases and evidence.

### Prompt 1: complete the unit tests and MCC documentation

text

```
Context: SE3002 SQE project. I am managing Member 1's testing work on branch area1-malaika. Follow the testing scope and requirements I have established. Do not touch upstream code or upstream tests.

1. First review the existing tests and application code. Run: $env:DEBUG="True"; coverage run -m pytest tests/team/unit -q; coverage report -m --include="transactions/*.py,store/*.py,accounts/permissions.py"
2. Review every failure against the actual application behaviour. Do not change assertions simply to make tests pass. Explain whether the expected behaviour in my test is incorrect or whether the application has a genuine defect. Fix only incorrect tests and list real defects separately with their input, expected result and actual result.
3. Identify every uncovered line and branch. Recommend the appropriate additional tests or explain why a particular path cannot reasonably be covered. Implement the tests and document justified exclusions in docs/test-plan.md.
4. Prepare docs/scope.md using the baseline hash 0733e7216e88168fe235cd29e3a37840be2ad3fe if it is missing.
5. Prepare docs/mcc-mcdc.md using the existing business rules and tests/team/unit/test_mcc_loyalty.py. Include the 10-row MCC table, MC/DC pairs for C2 (TTTT/TFTT) and C4 (TTTT/TTTF), explain why C1 and C3 cannot be varied independently because C4 depends on both, and add decision tables for each business rule with 2 or more conditions.
6. Record every AI-assisted implementation step in docs/ai-use-record.md, including the tool, purpose, output and what I checked. Do not invent results.
7. Show me the changes and final coverage results for review before committing. Keep changes in small, understandable commits.
```

### Prompt 2: SonarQube analysis

text

```
I have configured SonarQube at http://localhost:9000 and stored my token in the SONAR_TOKEN environment variable. Use my existing sonar-project.properties configuration.

1. Run coverage xml and execute the sonar-scanner-cli Docker image against the project.
2. Retrieve the actual analysis results through the SonarQube web API. I need bugs, vulnerabilities, code smells, coverage, duplication, technical debt, ratings, and per-function cognitive and cyclomatic complexity for create_sale, parse_lines and void_sale.
3. Save the original API JSON responses in reports/sonar/. Do not manually invent or estimate metrics. I will capture the screenshots myself.
4. Analyse the reported issues and prepare docs/sonar-triage.md. For every issue, provide a classification (real defect, false positive or accepted) and a technical reason so I can review the classification.
5. Never expose or write my token into any file.
```

### Prompt 3: control flow graph and cyclomatic complexity

text

```
I need to document and verify the control flow and complexity of the three important functions in transactions/services.py: create_sale, parse_lines and void_sale.

1. Inspect the actual source code and construct a Mermaid control flow graph for each function, using numbered nodes and clearly labelled edges.
2. Calculate cyclomatic complexity independently using all three methods: E - N + 2, decision points + 1, and the number of independent paths.
3. Compare the calculated values with the actual SonarQube results in reports/sonar/. Investigate and explain any differences, including differences caused by Sonar counting boolean operators separately.
4. Prepare docs/cfg-complexity.md with the graphs, calculations and comparisons. I will review the nodes and calculations against the source code.
```

### Prompt 4: define and justify coverage scope

text

```
I have decided that coverage should focus on the business-critical workflows rather than artificially increasing whole-project coverage.

1. Configure the coverage scope to include transactions, store, loyalty and accounts/permissions.py.
2. Add appropriate exclusions to .coveragerc, with a comment explaining each exclusion.
3. Document the reasoning behind the selected scope and exclusions in docs/scope.md.
4. Report both in-scope and whole-project coverage in docs/test-plan.md. Keep the two figures clearly distinguished.
5. Update the relevant project-guide checkboxes based on the actual work completed.
6. After the scope configuration is correct, perform the SonarQube analysis described in Prompt 2.

Do not change the scope simply to obtain a higher percentage. Explain any coverage trade-offs before making changes.
```

### Prompt 5: uncovered branch, Customer models, SonarQube and CFG

text

```
Continue the coverage and analysis work using the testing scope I established.

1. Identify the exact uncovered branch within the current scope. Show me the source line and explain the condition. Recommend a test that exercises it, or provide a justification if testing it is not possible. Implement an appropriate test where feasible.
2. Include accounts/models.py, specifically the Customer and Vendor models, in the coverage scope because both workflows use the customer's points balance. Add tests for the relevant model behaviour. Update .coveragerc comments, docs/scope.md and docs/test-plan.md.
3. Re-run coverage and show me the complete final `coverage report -m` output. Do not push anything yet.

Then complete the SonarQube analysis:
- Generate coverage.xml and run sonar-scanner-cli against sonar-project.properties, using accounts, store and transactions as sources, tests/team as tests, and coverage.xml as the coverage report.
- Retrieve the actual SonarQube API results and save the raw JSON in reports/sonar/.
- Include bugs, vulnerabilities, code smells, coverage, duplication, technical debt, ratings, and per-function cyclomatic and cognitive complexity for create_sale, parse_lines and void_sale.
- Prepare docs/sonar-triage.md with one classification and technical explanation per issue. Explain each metric in plain language.
- Never write the token into any file.

Then complete the CFG analysis:
- Analyse void_sale first, followed by create_sale.
- Draw Mermaid control flow graphs with numbered nodes and edges.
- Calculate complexity using E - N + 2, decision points + 1 and independent paths.
- Compare the results with SonarQube and explain any differences.

Save the work in docs/cfg-complexity.md.

Record all AI-assisted work in docs/ai-use-record.md. Do not fabricate results or coverage figures.
```

### Prompt 6: SonarQube follow-up (quality gate, whole-repo scan, triage reasons)

text

```
Continue the SonarQube configuration according to the quality requirements I have selected.

1. Remove author/email fields from reports/sonar/*.json while preserving the actual analysis results. Do not push anything.
2. Configure a SonarQube quality gate for sales-inventory with the following conditions: 0 new bugs, 0 new vulnerabilities, coverage >= 90, duplication <= 3 and maintainability A.
3. Apply the gate, rerun the analysis and save the actual API results.
4. Perform a second scan of the entire repository using sonar.sources=. under a separate project key. Document both scans in docs/sonar-triage.md and explain why their coverage and issue counts may differ.
5. Review the five accepted issues individually and write a concrete justification for each.
6. Prepare drafts for the two confirmed real defects in docs/defects.md, including file, line, reproduction steps and severity.
7. Update docs/ai-use-record.md with the work performed and verification details.

Do not push anything or manually modify reported metrics.
```

### Prompt 7: mutation testing

text

```
I have selected the business-critical rules in transactions/services.py, transactions/loyalty.py, store/models.py and accounts/permissions.py as the targets for mutation testing.

1. Configure Cosmic Ray to test these modules using tests/team/unit as the test command.
2. Develop two small custom mutation operators rather than relying only on built-in operators:
   - A boundary operator that shifts business limits (MAX_LINES, MAX_QTY_PER_LINE, tax 0/100 and min_redeem) by one.
   - An operator that removes one operand from an and-chain or flips the sign in an adjust_stock call.
3. Explain how each operator relates to the business rules being tested.
4. Execute the full mutation session and save the original results in reports/mutation/.
5. Analyse at least 15 surviving mutants across the selected business rules. For each, identify its file and line, the exact mutation, why the current tests missed it, and whether a new test can kill it or whether it is genuinely equivalent.
6. Add appropriate tests for survivors where justified. Do not weaken or modify existing assertions simply to improve the mutation score.
7. Rerun the session and report the actual kill rate.
8. Document the tool, custom operators, their relevance to the domain, results, survivor analysis and recommended CI threshold in docs/mutation.md.

Save raw results without manually editing them.
```

### Prompt 8: CI quality gate and the two pull requests

text

```
I have planned the CI quality gate and the two pull-request demonstrations required for my SQE work. Implement the workflow according to these requirements and explain any technical decisions before changing the existing configuration.

Do not work directly on main. Do not use continue-on-error, "|| true", or any workaround that allows a failing check to pass.

1. Inspect the existing workflows in .github/workflows. Preserve linting. Replace the Django test runner with pytest using tests/team, DEBUG=True and branch coverage. Configure the job to fail below 100% in-scope statement coverage or 99% branch coverage.

2. Configure SonarQube as a free service container using sonarqube:community. The job must wait until the service is ready, set the admin password, create a token through the API, create the project and quality gate through the API, and apply these conditions: 0 new bugs, 0 new vulnerabilities, coverage >= 90, duplication <= 3 and maintainability A. Run sonar-scanner-cli using coverage.xml and ensure the workflow fails if the quality gate fails. Never save or commit a token.

3. Configure a Cosmic Ray mutation job. On pull requests, run only mutants associated with files changed in the PR and fail below the measured mutation threshold, rounded down. Explain the selected threshold. Run the complete session on scheduled executions and pushes to main. Upload raw results as workflow artifacts.

4. Prepare docs/ci.md explaining each job, its checks, thresholds, reasons and how failures prevent merging. Tell me which GitHub branch-protection settings I need to enable manually.

5. Prepare the fix PR demonstration using one genuine defect from docs/defects.md. Select the smallest appropriate defect. Add a failing test in its own commit first, followed by the implementation fix in a separate commit. Prepare the PR description with defect, root cause, test and fix.

6. Prepare a second branch demonstrating a genuine pipeline rejection. Use a change that should cause the quality checks to fail, such as a business-logic change without an appropriate test. Do not merge it.

7. Do not push, create or open PRs on my behalf. Prepare the local branches and provide the exact commands for me to execute. I will manage the final commits and pushes myself.

8. Log all AI-assisted implementation and analysis in docs/ai-use-record.md.
```

### Prompt 9: CI decisions (API tests and gate conditions)

text

```
I have two additional requirements for the CI implementation.

1. The CI environment must start the application against a freshly seeded database before running pytest so that the API tests from area2-Rehan actually execute. Configure the workflow so skipped tests cause the job to fail when CI is enabled.

Review the six existing baseline API failures individually. Compare the expected behaviour with the application code, written requirements and test setup. Identify which appear to be genuine application defects and which appear to be test bugs. Provide evidence and draft an Issue description for each genuine defect.

Do not mark anything xfail or change my teammate's tests without discussing the findings first. I will agree on the classification with my teammate.

2. Configure the SonarQube quality gate using overall-code conditions: bugs = 0, vulnerabilities = 0, coverage >= 90 and duplication <= 3.

Test the gate locally by introducing a controlled bug and confirming that the gate rejects it. Restore the original code afterwards and list the existing issues that would currently prevent the gate from passing.

Document the results and update the AI use record.
```

### Prompt 10: complete Member 1 work

text

```
I have established the deliverables for my Member 1 responsibilities (34 marks). Complete the implementation and verification tasks below according to my requirements.

My decisions regarding scope, acceptance criteria, defect classification, evidence and final approval remain mine. Do not fabricate evidence, manually alter test results, use continue-on-error or "|| true", or put tokens in files.

Do not push or open PRs. Provide the exact commands; I will manage commits and pushes myself. Record AI-assisted work in docs/ai-use-record.md, including the tool, purpose, output and what I checked.

A. Mutation testing

1. Save the completed original Cosmic Ray results in reports/mutation/before/.
2. Analyse at least 15 surviving mutants across the business rules. For each, provide the file and line, the exact mutation, which of my two custom operators produced it, and why the current tests missed it. Recommend an additional test or justify why the mutant is equivalent.
3. Implement justified additional tests in tests/team/unit without weakening existing assertions.
4. Rerun the complete mutation session and save the results in reports/mutation/after/.
5. Report the actual before-and-after kill rates.
6. Prepare docs/mutation.md covering the tool choice, custom operators, their relevance to the domain, results, survivor table and recommended CI threshold rounded down from the final measured rate.

B. Defects

7. Review all six API failures in docs/api-failure-triage.md. Identify the requirement or written assumption supporting each expected behaviour.
8. Classify the failures into:
   - Backed by a requirement.
   - Assumption-dependent.
   - No written basis.
9. Do not classify observations without a written basis as confirmed defects.
10. Prepare GitHub Issue drafts for justified defects, including title, reproduction steps, expected result, actual result, severity and evidence.
11. Also investigate the two confirmed Sonar bugs, float 2.0 quantity and superuser capability observations. Include them only if the code and evidence support them.

C. CI

12. Verify the Sonar quality gate locally, demonstrate that an added bug causes failure and identify the issues currently blocking it.
13. Configure CI to start the application with a seeded database so API tests execute, and make skipped tests fail when CI is enabled.
14. Prepare docs/ci.md explaining jobs, thresholds, their justification, how failures block merging and the branch-protection settings I must enable.
15. Prepare a throwaway branch to verify the workflow, a fix-PR branch with the failing-test commit followed by the fix commit, and a blocked-PR branch.
16. Give me the exact commands. Wait for my approval before any push or PR creation.

D. Final verification

17. Prepare docs/area1-checklist.md mapping every Member 1 requirement to the file or URL that provides evidence.
18. Include baseline, scope (at least eight requirements, three or more per workflow, four business rules and two roles), unit coverage, MCC and MC/DC, Sonar metrics, CFG and complexity, mutation, CI gate, fix PR, blocked PR, effort log and AI use record.
19. Mark every item done, partial or missing according to actual evidence.
20. Rerun every command that produced a documented number and identify any discrepancies.

Show me the results and outstanding issues before considering the work complete.
```

### Prompt 11: make Sonar pass in CI, fix PR on D1, Playwright

text

```
I have reviewed the previous CI implementation and am making the following decisions. Implement these changes without pushing or opening anything.

1. Make SonarQube pass in CI without relying on UI state. Add justified exclusions in sonar-project.properties using sonar.issue.ignore.multicriteria for python:S2245 on seed_demo.py. Document the reason as fixed seed, demo data and no security use.

For each of the six bugs, inspect the actual code and establish whether it is fixed, excluded with a valid reason or already fixed on area2-Rehan. Verify the quality gate using a fresh SonarQube container.

2. Replace the previous fix branch with D1 (Issue #1: incorrect "at least 1" message), rather than DEF-01. Follow the test-first approach: commit the failing test separately, then implement the fix in a second commit. Keep the DEF-01 branch out of the plan.

3. Add Playwright installation using pip and playwright install --with-deps chromium. Configure application startup in the workflow so the end-to-end tests can execute.

4. Identify the four lint errors with their exact file and line numbers so I can communicate them to my teammate.

5. Update docs/ci.md and docs/ai-use-record.md to reflect the actual implementation and verification.

6. Show me the final commands in execution order. Do not push or open anything.
```

### Prompt 12: CI evidence branch

text

```
I have collected the screenshots myself and want to organise the evidence for the CI work.

Do not create, edit, crop or modify any screenshot.

1. The screenshots are in C:\Users\dell\Pictures\evidence. Copy them unchanged into reports/ci/ on a new branch named evidence/ci-screenshots based on origin/main. Main is protected, so do not make direct changes to it.

2. Use gh with --repo Malaikaa0/sales-and-inventory-management to retrieve the actual workflow run URLs for:
   - The red run on PR #11's test-only commit.
   - The green run after the fix.
   - The failing checks on PR #17.

For each, report the actual URL, commit SHA and conclusion returned by GitHub.

3. Update docs/ci.md with an Evidence section. List each screenshot, describe what it actually demonstrates and connect it to the corresponding real workflow run. If no matching run exists, explicitly say so.

4. Update docs/area1-checklist.md using the actual evidence. Do not mark the fix PR, blocked PR, branch protection or CI gate as proven without supporting evidence.

5. Log the work in docs/ai-use-record.md.

6. Show me git status and the complete diff summary before I commit.
```

### Prompt 13: branch rule documentation

text

```
I have changed the main branch protection configuration and removed the Require approvals requirement.

Update docs/ci.md and docs/area1-checklist.md to accurately reflect the current GitHub configuration:

- Pull request required.
- Four required status checks.
- Branch must be up to date.
- No bypass allowed.
- Approvals are not required.

Verify the existing documentation before changing it. Do not commit or push.
```

### Prompt 14: adding screenshots

Sent after the rule screenshot was taken; the filename was filled in by me.

text

```
I have taken a new screenshot showing the PR #17 "Merging is blocked" merge box.

1. The file is in C:\Users\dell\Pictures\evidence. I will provide the exact filename.
2. Copy it unchanged into reports/ci/.
3. Update the Evidence section in docs/ci.md to describe what the screenshot actually demonstrates.
4. Mark the blocked PR checklist item as proven by this file.
5. There is no new screenshot proving that approvals are disabled. Keep "No approvals required" marked Missing.
6. Keep existing run-page screenshots labelled as script-captured.
7. Do not invent evidence or modify screenshots.

Show me git status. Do not commit or push.
```

text

```
Review all screenshots in C:\Users\dell\Pictures\evidence and organise them according to what they actually demonstrate.

1. For rule-no-approvals.png, the screenshot shows Require approvals still enabled (1 approval). Rename it to rule-with-approvals-earlier.png and describe it as the earlier branch rule configuration, before I removed approvals.
2. For pr17-blocked-full.png, compare it with blocked-merge.png. If they are identical, do not add a duplicate.
3. Do not mark "No approvals required" as proven because there is no screenshot showing the final configuration.
4. Keep all other evidence unchanged.
5. Update the Evidence section in docs/ci.md accordingly.

Show me git status. Do not commit or push.
```

text

```
Rename reports/ci/rule-no-approvals.png to reports/ci/rule-with-approvals-earlier.png using git mv.

Update both documentation references to the new filename. Preserve its description as the earlier branch rule configuration before approvals were removed.

Do not change anything else. Show me git status and stop. I will commit and push myself.
```

### Prompt 15: checklist extension

text

```
I want the Member 1 checklist to cover every requirement in the assignment brief rather than only the major deliverables.

Extend docs/area1-checklist.md to include:

- Baseline.
- Scope and requirements.
- Unit coverage.
- MCC and MC/DC.
- SonarQube.
- CFG and cyclomatic complexity.
- Mutation testing.
- CI quality gate.
- Fix PR.
- Blocked PR.
- Effort log.
- AI use record.

For every item, identify the exact file, evidence or URL that supports its completion. Mark each item done, partial or missing according to the actual repository state.

Do not assume an item is complete just because related documentation exists. Do not commit or push.
```

### Prompt 16: scope, coverage, prompts file and deployment

text

```
I have identified four remaining documentation and verification tasks. Complete them according to the following requirements, then show me git status. Do not commit or push.

1. Scope: inspect the sale views and services to identify which state changes to a Completed sale are disallowed. Investigate voiding by a non-executive, voiding an already voided sale, and editing or deleting a completed sale. Select a genuine disallowed change, document it in docs/scope.md and identify the existing test that proves it. If no suitable test exists, implement one in tests/team/unit.

2. Coverage: rerun both in-scope and whole-project coverage. Update every coverage figure in docs/test-plan.md using the actual command output. Do not reuse previous figures.

3. AI prompts: create docs/ai-prompts.md with separate sections for each date and AI tool. Leave clearly labelled sections where I can paste the prompts I actually used.

4. Deployment: inspect the project workflow and document in docs/ci.md that the project has no deployment step, so there is no deployment stage to block. Mark this checklist item as not applicable with the reason.

5. Record all AI-assisted work in docs/ai-use-record.md.
```

### Prompt 17: stale fixes and admin-delete verification

text

```
I have identified outdated documentation and one remaining requirement that needs verification. Correct these issues and show me git status. Do not commit or push.

1. docs/ci.md: update the branch count from 1 of 120 to the current total of 122 and recalculate the corresponding percentage using the actual values.

2. docs/test-plan.md: update the D1 row to show that it was fixed in PR #11. Inspect the current application code and use the actual message rather than assuming its wording.

3. docs/ai-use-record.md: add an entry for the checklist extension work. Leave the "Checked by me" field blank for my own verification.

4. Inspect the existing tests to determine whether they prove that an admin cannot edit or delete a Completed sale. If a suitable test exists, reference it in docs/scope.md. If not, implement the required test in tests/team/unit, run it and reference the test. Keep voiding by an Operative as the BR4 role example.

Show me the relevant evidence and final git status.
```

### Prompt 18: final documentation corrections

text

```
I have identified three final inconsistencies that need correction before I review the project.

1. docs/test-plan.md: correct the text above the D1 table that says the defects are not logged as GitHub Issues. D1 is Issue #1. Verify this using `gh issue list --repo Malaikaa0/sales-and-inventory-management` and update the wording according to the actual issue status.

2. project-guide.md: update the outdated 71.6% whole-project coverage figure to 71.8%, provided this matches the current verified coverage result.

3. docs/ai-use-record.md: add entries for the AI-assisted creation of test_admin_sale_rules.py and the stale-documentation correction step. Leave "Checked by me" blank so I can complete the verification record myself.

Do not invent results or change unrelated files.

Show me git status and stop. Do not commit or push.
```

## Other AI tools

### Claude (Anthropic), chat on claude.ai, 2026-11-27 and 2026-11-28

I used Claude primarily as a planning and discussion tool. I prompted it to help compare the repository with the brief, organise setup commands, clarify the project scope, explain concepts (SonarQube, Docker, mutation testing and MC/DC), evaluate testing approaches and prepare the detailed instructions that I gave to Claude Code.

I reviewed the output, retained or changed it as appropriate, and refined the prompts before using it. Claude Code was used to assist with implementation and execution only in accordance with my prompts; I checked the resulting changes, test results and documentation rather than treating the AI output as complete or verified evidence.

The conversation is kept in my claude.ai history; my messages in it are my prompts to this tool.

text

```
(export or copy the conversation and paste it here)
```