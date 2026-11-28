# Performance & Recovery Test Report

**Owner:** Member 3  
**Tools:** Grafana `k6` v2.4.0, Python `requests` + `sqlite3`  
**Scripts:** [tests/team/perf/load_test.js](../tests/team/perf/load_test.js), [tools/run_k6_load.py](../tools/run_k6_load.py), [tests/team/perf/recovery_test.py](../tests/team/perf/recovery_test.py)  
**Evidence:** [reports/perf/k6-runs-summary.json](../reports/perf/k6-runs-summary.json), `reports/perf/k6-{1vu,5vu}-run{1,2}.txt`, [reports/perf/recovery-report.json](../reports/perf/recovery-report.json)

---

## 1. Service-Level Limits & Justification

Thresholds were set in [tests/team/perf/load_test.js](../tests/team/perf/load_test.js) before executing the runs:

| Threshold | Limit | Justification for Retail POS Operations |
| --- | --- | --- |
| `http_req_duration` | **`p(95) < 1500 ms`** | In-store retail checkout queues require sub-1.5s server round-trips so barcode scanning, item lookup, and receipt confirmation keep pace with customer handoff (per Nielsen's ~1s uninterrupted flow threshold). |
| `http_req_failed` | **`rate < 2.0%`** | Checkout writes lock stock atomically (`select_for_update()`). Under local SQLite test runs, transient lock contention must remain rare (`< 2%`) and never corrupt stock or produce partial sales. |
| Custom `errors` rate | **`rate < 2.0%`** | Ensures functional JSON/HTML response assertions (`status === "success"` on sales, `200` on reads) remain within the same reliability envelope. |

---

## 2. Steady-State `k6` Load Runs (1 VU × 2 and 5 VUs × 2, 65 s Each)

All four runs executed sequentially via [tools/run_k6_load.py](../tools/run_k6_load.py) against the same build, machine, and isolated seeded SQLite database (`stock = 50,000` per product so inventory did not deplete).

### 2.1 Traffic Mix per Iteration
- `GET /` (Dashboard)
- `GET /get-items/?term=a` (POS product lookup)
- `GET /accounts/get_customers/?term=a` (POS customer lookup)
- Every 5th iteration: `GET /transactions/new-sale/` + `POST /transactions/new-sale/` (authenticated `cashier` JSON sale creation with CSRF token)

### 2.2 Per-Run Results (`reports/perf/k6-runs-summary.json`)

| Run | VUs | Steady Duration | Total Requests | Throughput (RPS) | Avg Latency | **p(95) Latency** | **Fail %** | Checks Pass % | Thresholds | Raw Output |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `1vu-run1` | 1 | 65s | 750 | **11.43 req/s** | 13.65 ms | **31.85 ms** | **0.00%** | 100.00% | **PASS** | [k6-1vu-run1.txt](../reports/perf/k6-1vu-run1.txt) |
| `1vu-run2` | 1 | 65s | 710 | **10.84 req/s** | 18.34 ms | **51.18 ms** | **0.00%** | 100.00% | **PASS** | [k6-1vu-run2.txt](../reports/perf/k6-1vu-run2.txt) |
| `5vu-run1` | 5 | 65s | 2,369 | **36.03 req/s** | 63.81 ms | **211.85 ms** | **1.35%** | 97.29% | **PASS** | [k6-5vu-run1.txt](../reports/perf/k6-5vu-run1.txt) |
| `5vu-run2` | 5 | 65s | 2,406 | **36.57 req/s** | 62.09 ms | **197.90 ms** | **0.71%** | 98.58% | **PASS** | [k6-5vu-run2.txt](../reports/perf/k6-5vu-run2.txt) |

### 2.3 Interpretation
- **Single-till baseline (`1 VU`):** `0.00%` failures across both 65s runs (`1,460` total requests) with `p(95)` of `31.85 ms` and `51.18 ms`, ~30× faster than the `1500 ms` limit.
- **Multi-till concurrency (`5 VUs`):** Throughput scaled 3.2× (`~36 req/s`) with `p(95)` around `198–212 ms` (well below `1500 ms`). Failures (`1.35%` and `0.71%`, within `< 2.0%`) occurred only on simultaneous `POST /transactions/new-sale/` writes colliding on SQLite's file-level write lock (`DEF-04`, GitHub Issue [#15](https://github.com/Malaikaa0/sales-and-inventory-management/issues/15)). Production PostgreSQL row-level locking eliminates this file-lock bottleneck (`PJ-02`).

---

## 3. Failure-and-Recovery Test

Executed [tests/team/perf/recovery_test.py](../tests/team/perf/recovery_test.py) against an isolated seeded SQLite instance (`A4 paper ream`, initial stock set to `500`, initial `sales` count `115`):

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
