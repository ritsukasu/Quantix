import uuid

from .test_browser import URL, browser, login, page, sync_api  # noqa: F401

expect = sync_api.expect


def _ctx(browser):
    pg = browser.new_context(viewport={"width": 1366, "height": 900}).new_page()
    pg.set_default_timeout(20000)
    return pg


def test_inventory_to_order_flow(browser):
    admin, shop = _ctx(browser), _ctx(browser)
    login(admin, "admin", "admin123")
    admin.wait_for_url("**/dashboard")
    admin.goto(f"{URL}/inventory")
    admin.wait_for_timeout(2500)
    sku = f"FLOW-{uuid.uuid4().hex[:6].upper()}"
    title = f"Flow Mouse {sku} (Black)"

    admin.get_by_role("button", name="Add product").click()
    dialog = admin.get_by_role("dialog")
    for name, value in {"sku": sku, "brand": "Test", "category": "Gaming Mice", "name": title,
                        "image_url": "https://example.com/x.jpg", "price": "100", "stock": "3",
                        "min_stock": "5", "max_stock": "20"}.items():
        dialog.locator(f"input[name={name}]").fill(value)
    dialog.get_by_role("button", name="Save product").click()
    admin.get_by_placeholder("Search name or SKU").fill(sku)
    row = admin.locator("tbody tr").filter(has_text=sku)
    expect(row.get_by_text("Low stock")).to_be_visible()

    row.get_by_role("button", name="Edit").click()
    dialog = admin.get_by_role("dialog")
    dialog.locator("input[name=stock]").fill("25")
    dialog.get_by_role("button", name="Save product").click()
    expect(row.get_by_text("Over stock")).to_be_visible()

    row.get_by_role("button", name="Edit").click()
    dialog = admin.get_by_role("dialog")
    dialog.locator("input[name=stock]").fill("3")
    dialog.get_by_role("button", name="Save product").click()
    expect(row.get_by_text("Low stock")).to_be_visible()

    login(shop, "demo", "demo123")
    shop.wait_for_url("**/shop")
    shop.wait_for_timeout(2500)
    shop.get_by_placeholder("Search products").first.fill(sku)
    shop.get_by_role("link", name=title).first.click()
    shop.wait_for_url("**/product/**")
    shop.wait_for_timeout(1500)
    expect(shop.get_by_text("3 available")).to_be_visible()
    for _ in range(5):
        shop.get_by_role("button", name="Increase").first.click()
    shop.get_by_role("button", name="Add to cart").first.click()
    expect(shop.get_by_text("Added 3")).to_be_visible()
    shop.get_by_role("button", name="Add to cart").first.click()
    expect(shop.get_by_text("No more stock available").first).to_be_visible()

    shop.goto(f"{URL}/cart")
    shop.wait_for_timeout(2500)
    expect(shop.get_by_text(title).first).to_be_visible()
    shop.locator("button.bar-go").last.click()
    shop.wait_for_url("**/checkout")
    shop.wait_for_timeout(2500)
    shop.locator("button.place-btn").first.click()
    shop.wait_for_timeout(600)
    shop.locator("button:has-text('Yes, place order')").click()
    shop.wait_for_url("**/order-placed/**")
    expect(shop.get_by_text("QX").first).to_be_visible()

    expect(row.get_by_text("Out of stock")).to_be_visible(timeout=15000)
    admin.goto(f"{URL}/orders")
    admin.wait_for_timeout(2500)
    expect(admin.get_by_text(title).first).to_be_visible()

    admin.goto(f"{URL}/inventory")
    admin.wait_for_timeout(2500)
    admin.get_by_placeholder("Search name or SKU").fill(sku)
    row = admin.locator("tbody tr").filter(has_text=sku)
    row.get_by_role("button", name="Archive").click()
    expect(row.get_by_text("Archived")).to_be_visible()
    shop.goto(f"{URL}/shop")
    shop.wait_for_timeout(2500)
    shop.get_by_placeholder("Search products").first.fill(sku)
    shop.wait_for_timeout(1500)
    expect(shop.get_by_text(title)).to_have_count(0)
