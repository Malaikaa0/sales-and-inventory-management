# Role-Based Access Control (RBAC) Matrix

**Owner:** Member 3  
**Source of truth:** `accounts/permissions.py`, `accounts/middleware.py`, `InventoryMS/middleware.py`, and URL configurations across `store`, `transactions`, `accounts`, `invoice`, `bills`.  
**Automated verification:**
- Django client RBAC, CSRF, header & lockout checks (35 tests): [tests/team/security/test_access_matrix.py](../tests/team/security/test_access_matrix.py)
- Playwright real-browser RBAC checks (6 tests): [tests/team/security/test_playwright_access.py](../tests/team/security/test_playwright_access.py)

## Roles & Account States

| Principal | Definition | Expected Behaviour |
| --- | --- | --- |
| **Anonymous** | Unauthenticated session | Redirected (`302`) to `/accounts/login/?next=...` on all protected routes. |
| **Inactive / Pending (`PEN`, `INA`)** | Authenticated user with `profile.status != 'A'` or `user.is_active == False` | Immediately signed out by `ActiveProfileMiddleware` and redirected (`302`) to `/accounts/login/`. |
| **Operative (`OP`)** | Cashier / point-of-sale staff (`role_level = 1`) | Can view dashboard, make sales, view sales/receipts, view products/customers/deliveries/invoices. Denied (`403`) on voids, purchases, exports, vendors, bills, product/category mutations, loyalty adjustments, and staff admin. |
| **Executive (`EX`)** | Manager (`role_level = 2`) | All Operative permissions + void sales, purchases, Excel exports, products/categories/vendors/bills/invoices mutations, loyalty adjustment, customer delete. Denied (`403`) on staff administration. |
| **Admin (`AD`)** | System admin / superuser (`role_level = 3`) | Full access including staff directory, staff creation, profile updates, approval, and deletion. |

## Endpoint Access Matrix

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

*\*Valid JSON payload returns `200`; invalid JSON payload returns `400`.*

## Automated Playwright Browser Access Checks (6 Decisions)

| Check # | Role | Action / URL | Expected | Observed | Test & Evidence |
| --- | --- | --- | --- | --- | --- |
| **PW-AC-1** | Anonymous | Navigate to `/transactions/new-sale/` | Redirect (`302`) to `/accounts/login/` | Redirected to `/accounts/login/` (`Sign in`) | `test_pw_access_anonymous_denied_pos_redirects_to_login` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
| **PW-AC-2** | Operative (`cashier`) | Open `/transactions/new-sale/` till | Allowed (`200`), POS form & `#submit-btn` visible | `200`, `New sale` rendered | `test_pw_access_cashier_allowed_dashboard_and_pos_till` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
| **PW-AC-3** | Operative (`cashier`) | View `/transactions/sale/1/` and open `/transactions/sale/1/void/` | Void button hidden; direct URL denied (`403`) | `0` Void links; `403 You do not have access to this page` | `test_pw_access_cashier_denied_void_sale_403` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
| **PW-AC-4** | Operative (`cashier`) | Open `/transactions/purchases/` and `/transactions/sales/export/` | Denied (`403`) on both | `403` on `/purchases/` and `/sales/export/` | `test_pw_access_cashier_denied_purchases_and_sales_export_403` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
| **PW-AC-5** | Executive (`manager`) | Open `/transactions/purchases/` and `/transactions/sale/<pk>/void/` | Allowed (`200`), forms rendered | `200` on `/purchases/` and `200` on `/void/` (`#id_reason` visible) | `test_pw_access_manager_allowed_void_page_and_purchases` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
| **PW-AC-6** | Executive (`manager`) | Open Admin-only `/accounts/profiles/` | Denied (`403`) | `403 You do not have access to this page` | `test_pw_access_manager_denied_staff_directory_403` ([e2e-run.txt](../reports/e2e/e2e-run.txt)) |
