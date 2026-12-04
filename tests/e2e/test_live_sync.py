"""Admin on one app instance sees an order placed through another instance.

Needs two instances sharing one database and one Redis state manager:
    REFLEX_REDIS_URL=redis://localhost:6379 reflex run --frontend-port 3001 --backend-port 8001
    REFLEX_REDIS_URL=redis://localhost:6379 reflex run --frontend-port 3002 --backend-port 8002
    QUANTIX_E2E_URL=http://localhost:3001 QUANTIX_E2E_URL_B=http://localhost:3002 pytest tests/e2e/test_live_sync.py
Skipped unless both addresses are set and reachable.
"""

import os
import socket
import urllib.parse

import pytest

A, B = os.getenv("QUANTIX_E2E_URL", ""), os.getenv("QUANTIX_E2E_URL_B", "")


def _up(url):
    if not url:
        return False
    parts = urllib.parse.urlparse(url)
    try:
        socket.create_connection((parts.hostname, parts.port or 80), timeout=1).close()
        return True
    except OSError:
        return False


pytestmark = pytest.mark.skipif(not (_up(A) and _up(B)), reason="two app instances are not running")
sync_api = pytest.importorskip("playwright.sync_api")


def _login(pg, base, user, password):
    pg.goto(f"{base}/login")
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(1500)
    form = pg.locator("form").first
    form.locator("input[name=username]").fill(user)
    form.locator("input[name=password]").fill(password)
    form.locator("button[type=submit]").click()


def test_order_on_instance_b_reaches_admin_on_instance_a():
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        admin = browser.new_context(viewport={"width": 1280, "height": 800}).new_page()
        shopper = browser.new_context(viewport={"width": 1280, "height": 800}).new_page()
        _login(admin, A, "admin", "admin123")
        admin.wait_for_url("**/dashboard")
        admin.goto(f"{A}/orders")
        admin.wait_for_timeout(4000)
        _login(shopper, B, "demo", "demo123")
        shopper.wait_for_url("**/shop")
        shopper.wait_for_timeout(2500)
        shopper.locator("button:has-text('Add')").first.click()
        shopper.wait_for_timeout(800)
        shopper.goto(f"{B}/checkout")
        shopper.wait_for_timeout(2500)
        shopper.locator("button.place-btn").first.click()
        shopper.wait_for_timeout(600)
        shopper.locator("button:has-text('Yes, place order')").click()
        sync_api.expect(admin.get_by_text("New order").first).to_be_visible(timeout=10000)
        browser.close()
