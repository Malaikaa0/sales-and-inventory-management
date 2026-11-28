"""
Automated Playwright browser access-control checks (Member 3).

Verifies >= 4 RBAC decisions in a real Chromium browser across Anonymous,
Operative (cashier), and Executive (manager) sessions, covering both allowed
and denied workflow/admin actions.
"""
import sys
from pathlib import Path

import pytest
from playwright.sync_api import expect

E2E_DIR = Path(__file__).resolve().parents[1] / "e2e"
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

from test_e2e_workflows import _login  # noqa: E402

pytest_plugins = ["test_e2e_workflows"]


@pytest.mark.e2e
def test_pw_access_anonymous_denied_pos_redirects_to_login(e2e_server, browser_ctx):
    """Anonymous caller opening POS till is redirected (302) to login."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="domcontentloaded")
        assert "/accounts/login/" in page.url
        expect(page.locator("h1")).to_contain_text("Sign in")
    finally:
        context.close()


@pytest.mark.e2e
def test_pw_access_cashier_allowed_dashboard_and_pos_till(e2e_server, browser_ctx):
    """Operative (cashier) is allowed on Dashboard (/) and New Sale till."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        resp = page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="domcontentloaded")
        assert resp.status == 200
        expect(page.locator("h1")).to_contain_text("New sale")
        expect(page.locator("#submit-btn")).to_be_visible()
    finally:
        context.close()


@pytest.mark.e2e
def test_pw_access_cashier_denied_void_sale_403(e2e_server, browser_ctx):
    """Operative (cashier) cannot see Void button and gets HTTP 403 on /void/."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        page.goto(f"{e2e_server}/transactions/sale/1/", wait_until="domcontentloaded")
        expect(page.locator("a[href$='/void/']")).to_have_count(0)

        resp = page.goto(f"{e2e_server}/transactions/sale/1/void/", wait_until="domcontentloaded")
        assert resp.status == 403
        expect(page.locator("h1")).to_contain_text("You do not have access to this page")
    finally:
        context.close()


@pytest.mark.e2e
def test_pw_access_cashier_denied_purchases_and_sales_export_403(e2e_server, browser_ctx):
    """Operative (cashier) gets HTTP 403 on purchases list and Excel sales export."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        r_purch = page.goto(f"{e2e_server}/transactions/purchases/", wait_until="domcontentloaded")
        assert r_purch.status == 403

        r_export = page.goto(f"{e2e_server}/transactions/sales/export/", wait_until="domcontentloaded")
        assert r_export.status == 403
    finally:
        context.close()


@pytest.mark.e2e
def test_pw_access_manager_allowed_void_page_and_purchases(e2e_server, browser_ctx):
    """Executive (manager) is allowed to open /purchases/ and /void/ confirmation."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")
        r_purch = page.goto(f"{e2e_server}/transactions/purchases/", wait_until="domcontentloaded")
        assert r_purch.status == 200
        expect(page.locator("h1")).to_contain_text("Purchase")

        # Find first Completed sale from sales list and verify /void/ renders 200
        page.goto(f"{e2e_server}/transactions/sales/", wait_until="domcontentloaded")
        sale_href = page.locator(
            "table tbody tr:not(:has-text('Voided')) a[href*='/transactions/sale/']"
        ).first.get_attribute("href")
        assert sale_href
        r_void = page.goto(f"{e2e_server}{sale_href.rstrip('/')}/void/", wait_until="domcontentloaded")
        assert r_void.status == 200
        expect(page.locator("#id_reason")).to_be_visible()
    finally:
        context.close()


@pytest.mark.e2e
def test_pw_access_manager_denied_staff_directory_403(e2e_server, browser_ctx):
    """Executive (manager) gets HTTP 403 on Admin-only staff directory (/accounts/profiles/)."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")
        resp = page.goto(f"{e2e_server}/accounts/profiles/", wait_until="domcontentloaded")
        assert resp.status == 403
        expect(page.locator("h1")).to_contain_text("You do not have access to this page")
    finally:
        context.close()
