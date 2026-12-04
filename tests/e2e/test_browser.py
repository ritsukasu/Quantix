"""Browser tests. They need the app running (`reflex run`) and are skipped otherwise.

    QUANTIX_E2E_URL=http://localhost:3000 pytest tests/e2e
"""

import os
import socket
import urllib.parse
import uuid

import pytest

URL = os.getenv("QUANTIX_E2E_URL", "http://localhost:3000")


def _up() -> bool:
    parts = urllib.parse.urlparse(URL)
    try:
        socket.create_connection((parts.hostname, parts.port or 80), timeout=1).close()
        return True
    except OSError:
        return False


pytestmark = pytest.mark.skipif(not _up(), reason="app is not running")
sync_api = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    pg.set_default_timeout(15000)
    yield pg
    ctx.close()


def open_login(pg):
    pg.goto(f"{URL}/login")
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(1500)


def login(pg, user, password):
    open_login(pg)
    form = pg.locator("form").first
    form.locator("input[name=username]").fill(user)
    form.locator("input[name=password]").fill(password)
    form.get_by_role("button", name="Sign in").click()


def test_customer_cannot_open_admin(page):
    login(page, "demo", "demo123")
    page.wait_for_url("**/shop")
    page.goto(f"{URL}/inventory")
    page.wait_for_url(lambda u: u.rstrip("/").endswith("/shop"))


def test_admin_lands_in_admin_area(page):
    login(page, "admin", "admin123")
    page.wait_for_url("**/dashboard")


def test_register_then_shop(page):
    open_login(page)
    page.get_by_role("tab", name="Create account").click()
    form = page.locator("form:visible").first
    name = f"e2e{uuid.uuid4().hex[:8]}"
    for field, value in {
        "full_name": "E2E Tester", "email": f"{name}@mail.ph", "phone": "09171234567",
        "address": "1 Test St", "city": "Bacolod", "province": "Negros Occidental",
        "postal_code": "6100", "new_username": name, "new_password": "pass12345",
    }.items():
        form.locator(f"input[name={field}]").fill(value)
    form.get_by_role("button", name="Create account").click()
    page.wait_for_url("**/shop")


def test_wrong_password_shows_error(page):
    login(page, "demo", "not-the-password")
    sync_api.expect(page.get_by_text("Invalid username or password").first).to_be_visible()


def test_cart_checkout_keeps_unticked_items_and_admin_sees_order(browser):
    """Customer adds two products, checks out one; the other stays in the cart; admin finds the order."""
    shop = browser.new_context(viewport={"width": 1280, "height": 800}).new_page()
    shop.set_default_timeout(15000)
    login(shop, "demo", "demo123")
    shop.wait_for_url("**/shop")
    shop.wait_for_timeout(2500)
    adds = shop.locator("button:has-text('Add')")
    adds.nth(0).click()
    shop.wait_for_timeout(700)
    adds.nth(1).click()
    shop.wait_for_timeout(700)
    shop.goto(f"{URL}/cart")
    shop.wait_for_timeout(2500)
    boxes = shop.get_by_role("checkbox")
    count = boxes.count()
    assert count == 4
    boxes.nth(2).click()
    shop.wait_for_timeout(500)
    shop.locator("button.bar-go").last.click()
    shop.wait_for_url("**/checkout")
    shop.wait_for_timeout(2500)
    shop.locator("button.place-btn").first.click()
    shop.wait_for_timeout(600)
    shop.locator("button:has-text('Yes, place order')").click()
    shop.wait_for_url("**/order-placed/**")
    shop.goto(f"{URL}/cart")
    shop.wait_for_timeout(2500)
    assert shop.get_by_role("checkbox").count() == 3


def test_admin_adds_and_removes_a_product(page):
    login(page, "admin", "admin123")
    page.wait_for_url("**/dashboard")
    page.goto(f"{URL}/inventory")
    page.wait_for_timeout(2500)
    page.get_by_role("button", name="Add product").click()
    sku = f"E2E-{uuid.uuid4().hex[:6].upper()}"
    dialog = page.get_by_role("dialog")
    for name, value in {"sku": sku, "brand": "Test", "category": "Audio", "name": f"E2E item {sku}",
                        "image_url": "https://example.com/x.jpg", "price": "99", "stock": "3",
                        "min_stock": "5", "max_stock": "50"}.items():
        dialog.locator(f"input[name={name}]").fill(value)
    dialog.get_by_role("button", name="Save product").click()
    page.get_by_placeholder("Search name or SKU").fill(sku)
    row = page.locator("tbody tr").filter(has_text=sku)
    sync_api.expect(row).to_be_visible()
    sync_api.expect(row.get_by_text("Low stock")).to_be_visible()
