"""
Playwright E2E browser tests for Member 3 covering EVERY Main, Alternative,
and Exception flow of:
  - UC-M3-1 Make a sale at POS (`docs/use-cases/UC-M3-1-make-sale-pos.md`)
  - UC-M3-2 Void a completed sale (`docs/use-cases/UC-M3-2-void-sale-recovery.md`)

Also exports `e2e_server`, `browser_ctx`, and `_login` (used by M2 E2E tests and
M3 Playwright security checks). Supports `E2E_BASE_URL` and `E2E_PROXY_URL` so
OWASP ZAP can passively inspect all Playwright workflow traffic.
"""
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

BASE_DIR = Path(__file__).resolve().parents[3]


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def e2e_server(tmp_path_factory):
    external_url = os.environ.get("E2E_BASE_URL")
    if external_url:
        yield external_url.rstrip("/")
        return

    db_path = tmp_path_factory.mktemp("e2e_db") / "e2e.sqlite3"
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()
    env["DEBUG"] = "True"
    env["LOGIN_MAX_ATTEMPTS"] = "1000"
    env["SQLITE_PATH"] = str(db_path)

    py = sys.executable
    subprocess.run([py, "manage.py", "migrate", "--noinput"], cwd=BASE_DIR, env=env, check=True)
    subprocess.run([py, "manage.py", "seed_demo"], cwd=BASE_DIR, env=env, check=True)

    proc = subprocess.Popen(
        [py, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=BASE_DIR,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.time() + 25
        ready = False
        while time.time() < deadline:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                    ready = True
                    break
            except OSError:
                time.sleep(0.25)
        if not ready:
            raise RuntimeError("Django E2E test server failed to start in time.")
        yield base_url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(scope="module")
def browser_ctx():
    proxy_url = os.environ.get("E2E_PROXY_URL")
    launch_kwargs = {"headless": True}
    if proxy_url:
        launch_kwargs["proxy"] = {"server": proxy_url}
        launch_kwargs["args"] = [
            "--proxy-bypass-list=<-loopback>,cdn.jsdelivr.net,code.jquery.com,cdnjs.cloudflare.com"
        ]
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        yield browser
        browser.close()


def _login(page, base_url, username, password):
    page.goto(f"{base_url}/accounts/login/", wait_until="domcontentloaded")
    page.locator("#id_username").fill(username)
    page.keyboard.press("Tab")
    page.locator("#id_password").fill(password)
    page.keyboard.press("Enter")
    page.wait_for_url(f"{base_url}/**")
    expect(page.locator("h1")).to_contain_text("Welcome back")


def _get_item_stock(page, base_url, term):
    data = page.evaluate(
        """async ([url, t]) => {
            const resp = await fetch(`${url}/get-items/?term=${encodeURIComponent(t)}`, {credentials: 'same-origin'});
            return await resp.json();
        }""",
        [base_url, term],
    )
    for row in data:
        if term.lower() in row["name"].lower():
            return row
    raise AssertionError(f"Item matching '{term}' not found in {data}")


def _get_customer(page, base_url, term):
    query_part = term.split()[0]
    data = page.evaluate(
        """async ([url, t]) => {
            const resp = await fetch(
                `${url}/accounts/get_customers/?term=${encodeURIComponent(t)}`,
                {credentials: 'same-origin'}
            );
            return await resp.json();
        }""",
        [base_url, query_part],
    )
    for row in data.get("results", []):
        if term.lower() in row["text"].lower():
            return row
    raise AssertionError(f"Customer matching '{term}' not found in {data}")


def _add_pos_item(page, query, exact_name):
    page.locator("h1").click()
    page.keyboard.press("/")
    search_box = page.locator(".pos-picker .select2-search__field")
    expect(search_box).to_be_visible()
    search_box.type(query)
    opt = page.locator(".select2-results__option", has_text=exact_name).first
    expect(opt).to_be_visible()
    page.keyboard.press("Enter")


def _select_pos_customer(page, query, exact_name):
    cust_search = page.locator(".pos-checkout .select2-search__field")
    if not cust_search.is_visible():
        page.locator(".pos-checkout .select2-selection").click()
    cust_search.type(query)
    cust_opt = page.locator(".select2-results__option", has_text=exact_name).first
    expect(cust_opt).to_be_visible()
    cust_opt.click()


def _create_sale_ui(page, base_url, item_query, item_name, cust_query, cust_name):
    page.goto(f"{base_url}/transactions/new-sale/", wait_until="networkidle")
    _add_pos_item(page, item_query, item_name)
    _select_pos_customer(page, cust_query, cust_name)
    page.locator("#paid-exact").click()
    page.locator("#submit-btn").click()
    expect(page.locator("#done-modal")).to_be_visible()
    page.locator("#done-view").click()
    page.wait_for_url(f"{base_url}/transactions/sale/*/")
    return page.url


# ---------------------------------------------------------------------------
# UC-M3-1: Make a sale at Point of Sale (Main, A1-A3, E1-E4)
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_uc_m3_1_main_and_a1_keyboard_shortcut(e2e_server, browser_ctx):
    """UC-M3-1 Main flow + A1 (keyboard `/` shortcut, Tab/Enter completion)."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "Mineral water 1.5L")
        initial_stock = int(before_item["stock"])
        assert initial_stock >= 2

        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")
        _add_pos_item(page, "Mineral water", "Mineral water 1.5L")

        expect(page.locator("#cart-count")).to_have_text("1 item")
        qty_input = page.locator('input[aria-label="Quantity of Mineral water 1.5L"]')
        qty_input.focus()
        page.keyboard.press("Control+A")
        page.keyboard.type("2")
        qty_input.press("Tab")

        _select_pos_customer(page, "Peter", "Peter Otieno")

        page.locator("#paid-exact").focus()
        page.keyboard.press("Enter")
        page.keyboard.press("Tab")
        expect(page.locator("#submit-btn")).to_be_focused()
        page.keyboard.press("Enter")

        expect(page.locator("#done-modal")).to_be_visible()
        receipt = page.locator("#done-receipt").inner_text().strip()
        assert receipt.startswith("IMS")

        page.locator("#done-view").click()
        page.wait_for_url(f"{e2e_server}/transactions/sale/*/")
        expect(page.locator("h1")).to_contain_text(f"Sale {receipt}")
        expect(page.locator(".detail-header")).to_contain_text("Completed")

        after_item = _get_item_stock(page, e2e_server, "Mineral water 1.5L")
        assert int(after_item["stock"]) == initial_stock - 2
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_a2_loyalty_redemption(e2e_server, browser_ctx):
    """UC-M3-1 A2: customer redeems loyalty points at checkout; discount & ledger update."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")

        # Create a high-value sale for Amina Hassan so she is guaranteed >= 10 points
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")
        _add_pos_item(page, "Bluetooth speaker", "Bluetooth speaker")
        _select_pos_customer(page, "Amina", "Amina Hassan")
        page.locator("#paid-exact").click()
        page.locator("#submit-btn").click()
        expect(page.locator("#done-modal")).to_be_visible()
        page.locator("#done-new").click()

        cust_before = _get_customer(page, e2e_server, "Amina Hassan")
        pts_before = int(cust_before["loyalty_points"])
        assert pts_before >= 10

        # Next sale: redeem 10 points on Bluetooth speaker (4200.00 -> taxable 4190.00 -> earn 41)
        _add_pos_item(page, "Bluetooth speaker", "Bluetooth speaker")
        _select_pos_customer(page, "Amina", "Amina Hassan")
        expect(page.locator("#loyalty-box")).to_be_visible()
        page.locator("#redeem").fill("10")
        page.locator("#redeem").dispatch_event("input")
        expect(page.locator("#row-discount")).to_be_visible()
        expect(page.locator("#t-discount")).to_contain_text("10.00")

        page.locator("#paid-exact").click()
        page.locator("#submit-btn").click()
        expect(page.locator("#done-modal")).to_be_visible()
        expect(page.locator("#done-total")).to_contain_text("4,190.00")

        cust_after = _get_customer(page, e2e_server, "Amina Hassan")
        assert int(cust_after["loyalty_points"]) == pts_before - 10 + 41
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_a3_duplicate_product_merges_line(e2e_server, browser_ctx):
    """UC-M3-1 A3: selecting the same product twice merges into one cart line."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")

        _add_pos_item(page, "Soda 500ml", "Soda 500ml")
        expect(page.locator("#cart-body tr")).to_have_count(1)
        expect(page.locator('input[aria-label="Quantity of Soda 500ml"]')).to_have_value("1")

        _add_pos_item(page, "Soda 500ml", "Soda 500ml")
        expect(page.locator("#cart-body tr")).to_have_count(1)
        expect(page.locator("#cart-count")).to_have_text("1 item")
        expect(page.locator('input[aria-label="Quantity of Soda 500ml"]')).to_have_value("2")
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_e1_insufficient_payment_rejected(e2e_server, browser_ctx):
    """UC-M3-1 E1: insufficient amount paid shows inline error and saves nothing."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "Ground coffee 250g")
        initial_stock = int(before_item["stock"])

        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")
        _add_pos_item(page, "Ground coffee", "Ground coffee 250g")
        _select_pos_customer(page, "Peter", "Peter Otieno")

        page.locator("#paid").fill("1.00")
        page.locator("#submit-btn").click()
        err = page.locator("#form-error")
        expect(err).to_be_visible()
        expect(err).to_contain_text("Amount paid must cover the sale total.")
        expect(page.locator("#done-modal")).not_to_be_visible()

        after_item = _get_item_stock(page, e2e_server, "Ground coffee 250g")
        assert int(after_item["stock"]) == initial_stock
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_e2_server_boundary_and_oversell_rejected(e2e_server, browser_ctx):
    """UC-M3-1 E2: server rejects qty 100001 and oversell (> stock) with 400 and preserves stock."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "Sugar 2kg")
        initial_stock = int(before_item["stock"])
        cust = _get_customer(page, e2e_server, "Peter Otieno")

        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")
        for bad_qty in (100001, initial_stock + 10):
            res = page.evaluate(
                """async ([itemId, custId, q]) => {
                    const csrf = document.querySelector('[name=csrfmiddlewaretoken]').value;
                    const resp = await fetch('/transactions/new-sale/', {
                        method: 'POST',
                        credentials: 'same-origin',
                        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
                        body: JSON.stringify({
                            customer: custId,
                            items: [{id: itemId, quantity: q}],
                            tax_percentage: 0,
                            amount_paid: 99999999,
                            redeem_points: 0
                        })
                    });
                    return {status: resp.status, body: await resp.json()};
                }""",
                [before_item["id"], cust["id"], bad_qty],
            )
            assert res["status"] == 400
            assert res["body"]["status"] == "error"

        after_item = _get_item_stock(page, e2e_server, "Sugar 2kg")
        assert int(after_item["stock"]) == initial_stock
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_e3_missing_customer_and_empty_cart(e2e_server, browser_ctx):
    """UC-M3-1 E3: submitting without customer or with empty cart shows inline error."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")

        page.locator("#submit-btn").click()
        expect(page.locator("#form-error")).to_be_visible()
        expect(page.locator("#form-error")).to_contain_text("Select a customer to continue.")

        _select_pos_customer(page, "Peter", "Peter Otieno")
        page.locator("#submit-btn").click()
        expect(page.locator("#form-error")).to_be_visible()
        expect(page.locator("#form-error")).to_contain_text("Add at least one product to the cart.")
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_1_e4_unauthenticated_redirected_to_login(e2e_server, browser_ctx):
    """UC-M3-1 E4: unauthenticated visitor to /transactions/new-sale/ is sent to login."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="domcontentloaded")
        assert "/accounts/login/" in page.url
        expect(page.locator("h1")).to_contain_text("Sign in")
    finally:
        context.close()


# ---------------------------------------------------------------------------
# UC-M3-2: Void a completed sale (Main, A1-A3, E1-E3)
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_uc_m3_2_main_a3_keyboard_and_e3_repeat_void(e2e_server, browser_ctx):
    """UC-M3-2 Main + A3 (keyboard void confirmation) + E3 (second void rejected)."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "HDMI cable 2m")
        initial_stock = int(before_item["stock"])

        sale_url = _create_sale_ui(page, e2e_server, "HDMI cable", "HDMI cable 2m", "Amina", "Amina Hassan")
        void_url = f"{sale_url.rstrip('/')}/void/"

        # A3: keyboard navigate to Void button and submit confirmation
        void_btn = page.locator("a[href$='/void/']")
        expect(void_btn).to_be_visible()
        void_btn.focus()
        page.keyboard.press("Enter")
        page.wait_for_url(void_url)

        page.locator("#id_reason").focus()
        page.locator("#id_reason").fill("Customer returned unopened cable")
        page.keyboard.press("Tab")
        expect(page.locator("button[type='submit']:has-text('Void sale')")).to_be_focused()
        page.keyboard.press("Enter")

        page.wait_for_url(sale_url)
        expect(page.locator(".alert-success")).to_contain_text("voided. Stock restored.")
        expect(page.locator(".detail-header")).to_contain_text("Voided")
        expect(page.locator("a[href$='/void/']")).to_have_count(0)

        restored_item = _get_item_stock(page, e2e_server, "HDMI cable 2m")
        assert int(restored_item["stock"]) == initial_stock

        # E3: second POST to /void/ must be rejected and NOT add stock again
        page.goto(void_url, wait_until="domcontentloaded")
        page.locator("#id_reason").fill("Duplicate void attempt")
        page.locator("button[type='submit']:has-text('Void sale')").click()
        page.wait_for_url(sale_url)
        expect(page.locator(".alert-danger[role='alert']")).to_contain_text("This sale has already been voided.")
        after_repeat = _get_item_stock(page, e2e_server, "HDMI cable 2m")
        assert int(after_repeat["stock"]) == initial_stock
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_2_a1_manager_cancels_void(e2e_server, browser_ctx):
    """UC-M3-2 A1: clicking Cancel on /void/ keeps sale Completed and stock reduced."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "Tea leaves 500g")
        initial_stock = int(before_item["stock"])

        sale_url = _create_sale_ui(page, e2e_server, "Tea leaves", "Tea leaves 500g", "Grace", "Grace Wambui")
        page.locator("a[href$='/void/']").click()
        page.wait_for_url(f"{sale_url.rstrip('/')}/void/")

        page.locator("a:has-text('Cancel')").click()
        page.wait_for_url(sale_url)
        expect(page.locator(".detail-header")).to_contain_text("Completed")
        expect(page.locator("a[href$='/void/']")).to_be_visible()

        after_item = _get_item_stock(page, e2e_server, "Tea leaves 500g")
        assert int(after_item["stock"]) == initial_stock - 1
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_2_a2_void_clamps_points_when_already_spent(e2e_server, browser_ctx):
    """UC-M3-2 A2: voiding a sale after customer spent earned points clamps balance at 0."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")

        # Create a brand new customer with 0 points
        cust_name = "VoidClamp TestCust"
        page.goto(f"{e2e_server}/accounts/customers/create/", wait_until="domcontentloaded")
        page.locator("#id_first_name").fill("VoidClamp")
        page.locator("#id_last_name").fill("TestCust")
        page.locator("form button[type='submit']").last.click()
        page.wait_for_url(f"{e2e_server}/accounts/customers/**")

        # Sale 1: Orange juice 1L (260.00 -> earns 2 points)
        sale1_url = _create_sale_ui(page, e2e_server, "Orange juice", "Orange juice 1L", "VoidClamp", cust_name)
        cust_mid = _get_customer(page, e2e_server, cust_name)
        assert int(cust_mid["loyalty_points"]) == 2

        # Sale 2: Mineral water (90.00) redeeming all 2 points (taxable 88.00 -> earns 0 -> balance 0)
        page.goto(f"{e2e_server}/transactions/new-sale/", wait_until="networkidle")
        _add_pos_item(page, "Mineral water", "Mineral water 1.5L")
        _select_pos_customer(page, "VoidClamp", cust_name)
        page.locator("#redeem").fill("2")
        page.locator("#redeem").dispatch_event("input")
        page.locator("#paid-exact").click()
        page.locator("#submit-btn").click()
        expect(page.locator("#done-modal")).to_be_visible()

        cust_zero = _get_customer(page, e2e_server, cust_name)
        assert int(cust_zero["loyalty_points"]) == 0

        # Void Sale 1 -> customer has 0 points to take back, must clamp to 0 and still void!
        page.goto(sale1_url, wait_until="domcontentloaded")
        page.locator("a[href$='/void/']").click()
        page.wait_for_url(f"{sale1_url.rstrip('/')}/void/")
        page.locator("#id_reason").fill("Points already spent clamp check")
        page.locator("button[type='submit']:has-text('Void sale')").click()
        page.wait_for_url(sale1_url)
        expect(page.locator(".detail-header")).to_contain_text("Voided")

        cust_after = _get_customer(page, e2e_server, cust_name)
        assert int(cust_after["loyalty_points"]) == 0
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_2_e1_cashier_forbidden_403(e2e_server, browser_ctx):
    """UC-M3-2 E1: cashier (Operative) does not see Void button and receives 403 on /void/."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "cashier", "demo-pass-123")
        sale_url = _create_sale_ui(page, e2e_server, "Bleach 1L", "Bleach 1L", "Peter", "Peter Otieno")
        expect(page.locator("a[href$='/void/']")).to_have_count(0)

        resp = page.goto(f"{sale_url.rstrip('/')}/void/", wait_until="domcontentloaded")
        assert resp.status == 403
        expect(page.locator("h1")).to_contain_text("You do not have access to this page")
    finally:
        context.close()


@pytest.mark.e2e
def test_uc_m3_2_e2_blank_reason_rejected(e2e_server, browser_ctx):
    """UC-M3-2 E2: submitting blank/whitespace void reason fails validation and keeps Completed."""
    context = browser_ctx.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    try:
        _login(page, e2e_server, "manager", "demo-pass-123")
        before_item = _get_item_stock(page, e2e_server, "Dish soap 750ml")
        initial_stock = int(before_item["stock"])

        sale_url = _create_sale_ui(page, e2e_server, "Dish soap", "Dish soap 750ml", "Grace", "Grace Wambui")
        void_url = f"{sale_url.rstrip('/')}/void/"
        page.goto(void_url, wait_until="domcontentloaded")

        page.locator("#id_reason").fill("   ")
        # The form posts and the server re-renders the page at the same URL: wait for
        # that reload before navigating away (CI race fixed in add0667).
        with page.expect_navigation():
            page.locator("button[type='submit']:has-text('Void sale')").click()
        assert re.match(rf"^{re.escape(void_url)}$", page.url)
        expect(page.locator("h1")).to_contain_text("Void sale")

        page.goto(sale_url, wait_until="domcontentloaded")
        expect(page.locator(".detail-header")).to_contain_text("Completed")
        after_item = _get_item_stock(page, e2e_server, "Dish soap 750ml")
        assert int(after_item["stock"]) == initial_stock - 1
    finally:
        context.close()
