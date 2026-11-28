# Test plan

**Status: incomplete.** Only unit coverage and candidate defects are recorded so far. Scope is in [scope.md](scope.md).

Still to write: approach by risk level, roles, environment, test data, schedule, entry, exit, suspension and resumption criteria, risks and estimates.

## Unit coverage

Settings are in [.coveragerc](../.coveragerc). The reason for the scope is in [scope.md](scope.md#unit-coverage-scope).

```powershell
$env:DEBUG="True"
coverage run -m pytest tests/team/unit -q
coverage report                              # in scope
coverage report --omit="*/migrations/*"      # whole project
```

Measured on 2026-11-28 at commit `ca49070` plus `test_admin_sale_rules.py`, with 226 unit tests passing:

| | In scope | Whole project |
| --- | --- | --- |
| Statements | 1033 of 1033 (100%) | 1573 of 2082 (75.6%) |
| Branches | 122 of 122 (100%) | 142 of 306 (46.4%) |
| Combined, as `coverage.py` reports it | 100% | 71.8% |

Whole project means `accounts`, `bills`, `invoice`, `store`, `transactions` and `InventoryMS`, without migrations and upstream tests. It includes files that no test imports.

### Uncovered code in scope

None. The last uncovered branch, `transactions/forms.py` 14->exit (a form with no `item` field), is covered by `test_bootstrap_mixin_without_item_field`.

Static analysis results are in [sonar-triage.md](sonar-triage.md).

## Candidate defects

Found by reading the code and confirmed by running it. No test failed when they were found. The expected results are our reading of reasonable behaviour.

Checked on 2026-11-28 against the [GitHub Issues](https://github.com/Malaikaa0/sales-and-inventory-management/issues?q=is%3Aissue) and the [triage record](https://github.com/Malaikaa0/sales-and-inventory-management/blob/area1-malaika/docs/defects/README.md#triage-of-the-other-candidates-28-nov-2026) on `area1-malaika`:

| ID | GitHub Issue | Triage |
| --- | --- | --- |
| D1 | [#1](https://github.com/Malaikaa0/sales-and-inventory-management/issues/1) (N1), closed; severity minor, priority P3 | Duplicate of N1; fixed in PR #11 |
| D2 | None | Rejected as not a defect: BR1 sets the limit per line |
| D3 | None | Not filed: the sales list search is outside the requirements |
| D4 | None | Rejected as not a defect: the current behaviour matches the agreed rule for integer fields |

| ID | Input | Expected | Actual |
| --- | --- | --- | --- |
| D1 | A cart line with quantity 100001 | A message that states the maximum of 100,000 | Fixed in [PR #11](https://github.com/Malaikaa0/sales-and-inventory-management/pull/11): "Quantities cannot be more than 100000." Before the fix: "Quantities must be at least 1." |
| D2 | Two lines for the same item, 100000 each, stock 300000 | Rejected, if the limit applies per item | Accepted: 200000 units sold |
| D3 | Sales list search `0712345678`, the phone of a customer with one sale (also `345`) | That customer's sale | No sales. A search of only digits is treated as a receipt number |
| D4 | A cart line with quantity `2.0` | Accepted as 2, since the code allows whole floats | Rejected: "Quantity must be a whole number." |

D4 is currently asserted as present behaviour by `test_whole_number_float_is_rejected_current_behaviour`. D4 was rejected as a defect, so that test stays.
