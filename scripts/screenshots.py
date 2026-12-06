"""Refreshes docs/screenshots from a running app: python scripts/screenshots.py [http://localhost:3000]

Passwords come from QUANTIX_DEMO_PASSWORD / QUANTIX_ADMIN_PASSWORD, or are asked for (the defaults are the local demo ones).
"""

import getpass
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000").split("?")[0].rstrip("/")
LIVE = "localhost" not in URL
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
CUSTOMER = (("shop", "/shop"), ("product", "/product/30"), ("cart", "/cart"), ("orders", "/my-orders"), ("help", "/help"))
ADMIN = (("dashboard", "/dashboard"), ("inventory", "/inventory"), ("support", "/support"))


def password_for(env: str, user: str, default: str) -> str:
    if value := os.getenv(env):
        return value
    return getpass.getpass(f"Password for {user}: ") if LIVE else default


def sign_in(page, user: str, password: str) -> None:
    page.goto(f"{URL}/login")
    page.get_by_placeholder("Username or email").fill(user)
    page.get_by_placeholder("Enter your password").fill(password)
    page.get_by_role("button", name="Sign in").last.click()
    page.wait_for_url(lambda u: "/login" not in u, timeout=90000)


def fill_cart(page) -> None:
    page.goto(URL + "/shop")
    page.wait_for_function("document.querySelectorAll('.skeleton').length === 0", timeout=90000)
    buttons = page.get_by_role("button", name="Add", exact=True)
    for i in range(2):
        buttons.nth(i).click()
        page.wait_for_timeout(700)


def snap(page, path: str, name: str) -> None:
    page.goto(URL + path)
    page.wait_for_timeout(1500)
    page.wait_for_function("document.querySelectorAll('.skeleton').length === 0", timeout=90000)
    page.wait_for_function(
        "Array.from(document.images).every(i => i.complete)", timeout=90000
    )
    page.wait_for_timeout(1500)
    page.screenshot(path=str(OUT / f"{name}.png"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.set_default_timeout(90000)
        sign_in(page, "demo", password_for("QUANTIX_DEMO_PASSWORD", "demo", "demo123"))
        fill_cart(page)
        for name, path in CUSTOMER:
            snap(page, path, name)
        admin = context.new_page()
        sign_in(admin, "admin", password_for("QUANTIX_ADMIN_PASSWORD", "admin", "admin123"))
        for name, path in ADMIN:
            snap(admin, path, name)
        browser.close()


if __name__ == "__main__":
    main()
