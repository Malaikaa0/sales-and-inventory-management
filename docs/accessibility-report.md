# Accessibility & Usability Audit Report (Lighthouse & axe-core)

**Owner:** Member 3  
**Tooling:** Google Lighthouse (Node.js CLI + Chrome headless) and `axe-core` (`axe-playwright-python` + Playwright Chromium 159).  
**Screens Audited:**
- **Dashboard (`/`)** — Key summary screen (selected for remediation, before & after)
- **Point of Sale / Till (`/transactions/new-sale/`)** — Key screen for **W1 Make a sale**
- **Void Sale Confirmation (`/transactions/sale/<pk>/void/`)** — Key screen for **W2 Void a sale**
- Plus `axe-core` baseline checks on **Login (`/accounts/login/`)** and **Sales List (`/transactions/sales/`)**

**Runner:** [tools/run_accessibility_audit.py](../tools/run_accessibility_audit.py) · **Evidence:** [reports/accessibility/](../reports/accessibility/)

---

## 1. Before-Fix Baseline (Dashboard & Multi-Screen `axe-core`)

Audited against an isolated seeded InventoryMS server (`python manage.py seed_demo`).

### 1.1 Lighthouse — Dashboard (`/`) Before Fix

| Category | Score | Notes |
| --- | --- | --- |
| Performance | **99** | Strong baseline |
| Accessibility | **95** | Failed 2 audits (`color-contrast`, `td-has-header`) |
| Best Practices | **100** | Clean |
| SEO | **90** | Missing `<meta name="description">` on internal page |

Failing Lighthouse audits (`summary-before.json`):
1. **`td-has-header`** — `store/templates/store/dashboard.html:75` (**Low stock** table) and `:94` (**Recent sales** table) lacked `<thead>` / `<th scope="col">` headers (`DEF-01` / Issue [#12](https://github.com/Malaikaa0/sales-and-inventory-management/issues/12), `DEF-02` / Issue [#13](https://github.com/Malaikaa0/sales-and-inventory-management/issues/13)).
2. **`color-contrast`** — `.table .text-muted, .table small.text-muted` (`#77867d` on `#ffffff`) measured **3.82:1**, below WCAG 2.1 AA **4.5:1** (`DEF-03` / Issue [#14](https://github.com/Malaikaa0/sales-and-inventory-management/issues/14)).

---

## 2. Screen Fixed — Dashboard (`/`)

Target screen remediated: **Dashboard** ([store/templates/store/dashboard.html](../store/templates/store/dashboard.html) and [static/css/style.css](../static/css/style.css), commit `6052421`).

1. **Table Column Headers (`DEF-01`, `DEF-02`):** Added `aria-label="Low stock products"` + `<thead class="visually-hidden"><tr><th scope="col">Product</th><th scope="col">Stock</th></tr></thead>` to Low stock, and `aria-label="Recent sales"` + `<thead class="visually-hidden"><tr><th scope="col">Receipt</th><th scope="col">When</th><th scope="col">Amount</th></tr></thead>` to Recent sales.
2. **Table Metadata Contrast (`DEF-03`):** Darkened `.table .text-muted, .table small.text-muted` in `static/css/style.css:763` from `#77867d` (`3.82:1`) to `#59665e` (**5.89:1** on `#ffffff`).

---

## 3. After-Fix Results Across All Workflow Screens

Re-ran `python tools/run_accessibility_audit.py after` across **Dashboard**, **Point of Sale (Till)**, and **Void Sale Confirmation**.

### 3.1 Lighthouse Summary (All 3 Key Screens)

| Screen | Phase | Performance | Accessibility | Best Practices | SEO | Failing Accessibility Audits |
| --- | --- | --- | --- | --- | --- | --- |
| **Dashboard (`/`)** | Before | 99 | **95** | 100 | 90 | `color-contrast`, `td-has-header` |
| **Dashboard (`/`)** | **After** | 96 | **100** | 100 | 90 | **None (0)** |
| **New Sale / Till (`/transactions/new-sale/`)** | After | 99 | **96** | 100 | 90 | `color-contrast` (`DEF-06`, [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19)) |
| **Void Sale (`/transactions/sale/<pk>/void/`)** | After | 98 | **100** | 100 | 90 | **None (0)** |

### 3.2 `axe-core` Results (De-duplicated with Lighthouse Findings)

| Screen | URL | Violations (Before → After) | Rule / Element / Impact / Disposition |
| --- | --- | --- | --- |
| **Dashboard** | `/` | **1 (20 nodes) → 0** | `color-contrast` (serious) on 20 `.small.text-muted` cells (`#77867d`) — **Fixed (`DEF-03`, [#14](https://github.com/Malaikaa0/sales-and-inventory-management/issues/14))**. |
| **New Sale (Till)** | `/transactions/new-sale/` | 1 → **1 (3 nodes)** | `color-contrast` (serious) on `.select2-selection__placeholder` (`#87948c`, 3.16:1) and `.pos-secure-note` (`#849188`, 3.28:1) — **Open Issue [#19](https://github.com/Malaikaa0/sales-and-inventory-management/issues/19) (`DEF-06`)**. |
| **Void Sale** | `/transactions/sale/<pk>/void/` | **0** (after) | Clean: `0` violations (`29` checks passed). |
| **Login** | `/accounts/login/` | 2 → 2 | `landmark-one-main` (1 node), `region` (7 nodes) — **Open Issue [#16](https://github.com/Malaikaa0/sales-and-inventory-management/issues/16) (`DEF-05`)**. |
| **Sales List** | `/transactions/sales/` | 1 → 2 | `empty-table-header` (minor, empty action `<th></th>`, `DEF-07`) and `color-contrast` on manager `.export-format` (`XLSX` badge, `#738178` on `#f7f9f7`, 3.86:1); non-key-screen improvement note. |

### 3.3 Saved Evidence Artifacts
- [reports/accessibility/summary-before.json](../reports/accessibility/summary-before.json) & [summary-after.json](../reports/accessibility/summary-after.json)
- [reports/accessibility/axe-before.json](../reports/accessibility/axe-before.json) & [axe-after.json](../reports/accessibility/axe-after.json)
- Dashboard before/after: [lighthouse-dashboard-before.report.html](../reports/accessibility/lighthouse-dashboard-before.report.html), [lighthouse-dashboard-after.report.html](../reports/accessibility/lighthouse-dashboard-after.report.html)
- New Sale (Till): [lighthouse-new-sale-after.report.html](../reports/accessibility/lighthouse-new-sale-after.report.html)
- Void Sale: [lighthouse-void-after.report.html](../reports/accessibility/lighthouse-void-after.report.html)
