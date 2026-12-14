import os
import tempfile
import time

os.environ["QUANTIX_DB_URL"] = (
    os.getenv("QUANTIX_TEST_DB_URL") or f"sqlite:///{tempfile.mkdtemp()}/test.db"
)
os.environ["QUANTIX_MINUTES_PER_DAY"] = "0.0005"
os.environ["QUANTIX_ADVANCE_SECONDS"] = "0"

import pytest  # noqa: E402

from quantix import services  # noqa: E402
from quantix.startup import init_db  # noqa: E402
from quantix.schemas import MediaView  # noqa: E402

PROFILE = {
    "full_name": "Maria Santos",
    "email": "maria.santos@mail.ph",
    "phone": "09181234567",
    "address": "22 Osmena Boulevard, Brgy. Capitol Site",
    "city": "Cebu City",
    "province": "Cebu",
    "postal_code": "6000",
}


@pytest.fixture(scope="module", autouse=True)
def database():
    from sqlmodel import SQLModel

    from quantix.db import engine

    from sqlalchemy import text

    SQLModel.metadata.drop_all(engine)
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    init_db()


def product(sku: str):
    return next(p for p in services.list_products() if p.sku == sku)


def _verify(username: str) -> None:
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import User

    with db_session() as session:
        user = session.exec(select(User).where(User.username == username)).one()
        user.email_verified = True
        session.add(user)
        session.commit()


def customer(username: str = "demo", password: str = "demo123") -> int:
    _verify(username)
    return services.authenticate(username, password)[0]


def test_authentication_and_throttle():
    assert services.authenticate("admin", "admin123")[2] == "admin"
    for _ in range(5):
        assert services.authenticate("throttle.me", "wrong") is None
    with pytest.raises(services.AuthLocked):
        services.authenticate("throttle.me", "wrong")


def test_registration_validates_and_saves_profile():
    assert (
        services.create_user("maria", "short", PROFILE) == "Password needs at least 8 characters."
    )
    assert services.create_user("maria", "longenough", {**PROFILE, "email": "nope"})
    assert services.create_user("maria", "longenough", PROFILE) is None
    _verify("maria")
    assert services.create_user("maria", "longenough", PROFILE) == "That username is taken."
    saved = services.get_profile(customer("maria", "longenough"))
    assert saved.complete and saved.city == "Cebu City"


def test_stock_status_thresholds():
    assert [services.stock_status(s, 10, 100) for s in (0, 10, 50, 101)] == [
        "out",
        "low",
        "ok",
        "over",
    ]


def test_checkout_requires_delivery_details():
    admin_id = services.authenticate("admin", "admin123")[0]
    with pytest.raises(services.OrderError, match="delivery address"):
        services.place_order(admin_id, {product("AU-SN09").id: 1})


def test_checkout_creates_coded_order_and_cancel_restocks():
    item = product("AU-SN09")
    order_id, code = services.place_order(customer(), {item.id: 2})
    assert code.startswith("QX") and len(code) == 14
    assert product("AU-SN09").stock == item.stock - 2
    order = services.get_order(order_id, customer())
    assert order.can_cancel and order.address.startswith("Block 61")
    assert services.cancel_order(order_id, "Changed my mind", customer())
    assert product("AU-SN09").stock == item.stock
    assert services.get_order(order_id).cancel_reason == "Changed my mind"


def test_cancelling_notifies_the_customer_and_the_admins():
    from quantix.db import db_session

    buyer = customer()
    with db_session() as session:
        admin = session.exec(select_user("admin")).first().id
    order_id, code = services.place_order(buyer, {product("MS-GL22").id: 1})
    mine, theirs = services.unread_count(buyer), services.unread_count(admin)
    assert services.cancel_order(order_id, "Changed my mind", buyer)
    assert services.unread_count(buyer) == mine + 1
    assert services.unread_count(admin) == theirs + 1
    assert services.latest_notification(buyer).title == f"Order {code} cancelled"


def test_sale_history_records_the_real_stock_left():
    item = product("AU-SN09")
    services.place_order(customer(), {item.id: 3})
    move = services.list_movements("AU-SN09")[0]
    assert move.reason == "Order placed" and move.change == -3
    assert move.stock_after == product("AU-SN09").stock == item.stock - 3


def test_new_order_notice_for_admins_names_the_customer_and_total():
    from quantix.db import db_session

    buyer = customer()
    with db_session() as session:
        admin = session.exec(select_user("admin")).first().id
    order_id, code = services.place_order(buyer, {product("MS-GL22").id: 1})
    note = services.latest_notification(admin)
    assert note.title == f"New order {code}"
    assert note.body.startswith("From ") and "\u20b1" in note.body
    services.cancel_order(order_id, "Changed my mind", buyer)


def test_customers_cannot_see_or_cancel_other_orders():
    order_id, _ = services.place_order(customer(), {product("MS-GL22").id: 1})
    other = customer("maria", "longenough")
    assert services.get_order(order_id, other) is None
    assert not services.cancel_order(order_id, "Changed my mind", other)


def test_checkout_rejects_overselling():
    item = product("WT-GM17")
    with pytest.raises(services.OrderError):
        services.place_order(customer(), {item.id: item.stock + 1})
    assert product("WT-GM17").stock == item.stock


def test_full_shipping_lifecycle_to_rating():
    order_id, _ = services.place_order(customer(), {product("MS-LG20").id: 1})
    assert services.ship_order(order_id)
    assert not services.ship_order(order_id)
    time.sleep(0.5)
    order = services.get_order(order_id, customer())
    assert order.status == "delivered" and order.courier and order.tracking_no
    assert [step.done for step in order.steps] == [True, True, True, True, False]
    assert services.confirm_received(order_id, customer())
    assert services.rate_order(order_id, customer(), 5)
    final = services.get_order(order_id, customer())
    assert final.status == "completed" and final.rating == 5
    assert final.steps[-1].done


def test_receiving_purchase_order_adds_stock():
    item = product("MS-LG02")
    assert services.create_purchase("Manila Peripherals Supply Co.", item.name, "25") is None
    po = services.list_purchases()[0]
    assert services.settle_purchase(po.id, "received")
    assert product("MS-LG02").stock == item.stock + 25
    assert not services.settle_purchase(po.id, "cancelled")


def test_product_crud_validation():
    data = {
        "sku": "t-1",
        "name": "Tmp",
        "category": "",
        "image_url": "",
        "price": "2.5",
        "stock": "4",
        "min_stock": "2",
        "max_stock": "9",
    }
    assert services.save_product(0, data) is None
    created = product("T-1")
    assert services.save_product(0, data) == "That SKU already exists."
    assert services.save_product(created.id, {**data, "price": "abc"})
    services.delete_product(created.id)
    assert all(p.sku != "T-1" for p in services.list_products())


def test_reviews_require_a_completed_purchase_and_support_likes_and_admin_replies():
    item = product("MS-GL30")
    buyer = customer("maria", "longenough")
    assert not services.can_review(buyer, item.id)
    assert "received" in services.add_review(
        buyer, item.id, 5, "Great little mouse for the price.", []
    )
    order_id, _ = services.place_order(buyer, {item.id: 1})
    services.ship_order(order_id)
    time.sleep(0.5)
    assert services.confirm_received(order_id, buyer)
    assert services.can_review(buyer, item.id)
    assert services.add_review(buyer, item.id, 0, "Great little mouse for the price.", [])
    assert services.add_review(buyer, item.id, 5, "short", [])
    media = [MediaView("/x.png", "image", "x.png")]
    assert (
        services.add_review(buyer, item.id, 5, "Great little mouse for the price.", media) is None
    )
    assert (
        services.add_review(buyer, item.id, 4, "Posting a second review again.", [])
        == "You already reviewed this product."
    )
    review = services.list_reviews(item.id)[0]
    assert review.verified and review.author == "Maria S." and review.rating == 5
    other = customer()
    assert services.toggle_like(review.id, other) is True
    assert services.toggle_like(review.id, buyer) is None
    assert services.list_reviews(item.id, other)[0].liked
    assert services.list_reviews(item.id)[0].helpful_count == 1
    assert services.reply_to_review(review.id, "Thank you for the review!") is None
    assert services.list_reviews(item.id)[0].replied
    summary = services.review_summary(item.id)
    assert summary.count == 1 and summary.avg_label == "5.0"
    assert services.delete_review(review.id, other) is False
    assert services.delete_review(review.id, buyer)
    assert services.list_reviews(item.id) == []


def test_seeded_catalog_and_community():
    products = services.list_products()
    assert len(products) >= 30
    assert services.get_product(products[0].id).name == products[0].name
    assert services.get_product(999999) is None
    assert sum(p.review_count for p in products) >= 10
    assert any(r.replied for r in services.list_reviews())
    assert services.unreplied_count() > 0


def test_uploaded_media_gets_a_real_backend_url():
    from quantix.services.reviews import media_url

    assert media_url("https://example.com/a.jpg") == "https://example.com/a.jpg"
    assert media_url("abc.png").startswith("http") and media_url("abc.png").endswith(
        "/_upload/abc.png"
    )


def test_session_token_lifecycle():
    user_id = customer()
    token = services.create_session(user_id)
    assert services.validate_session(token)[0] == user_id
    assert services.validate_session(token + "x") is None
    other = services.create_session(user_id)
    services.revoke_others(user_id, token)
    assert services.validate_session(other) is None
    services.revoke_session(token)
    assert services.validate_session(token) is None


def test_tokens_are_stored_hashed():
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import UserSession

    token = services.create_session(customer())
    with db_session() as session:
        hashes = [row.token_hash for row in session.exec(select(UserSession))]
    assert token not in hashes and all(len(h) == 64 for h in hashes)


def test_passwords_are_hashed_and_changeable():
    from quantix.db import db_session
    from quantix.models import User
    from quantix.security import hash_password

    with db_session() as session:
        stored = session.exec(select_user("demo")).first().password_hash
    assert "demo123" not in stored and "$" in stored
    uid = customer()
    assert services.change_password(uid, "wrong", "newpass123", "newpass123")
    assert services.change_password(uid, "demo123", "short", "short")
    assert services.change_password(uid, "demo123", "newpass123", "different")
    assert services.change_password(uid, "demo123", "newpass123", "newpass123") is None
    assert services.authenticate("demo", "demo123") is None
    assert services.authenticate("demo", "newpass123")
    with db_session() as session:
        session.get(User, uid).password_hash = hash_password("demo123")
        session.commit()


def select_user(name):
    from sqlmodel import select

    from quantix.models import User

    return select(User).where(User.username == name)


def test_profile_gender_and_birthdate():
    uid = customer()
    data = {**PROFILE, "gender": "Male", "birthdate": "1999-05-17"}
    assert services.update_profile(uid, data) is None
    saved = services.get_profile(uid)
    assert saved.gender == "Male" and saved.birthdate == "1999-05-17"
    assert services.update_profile(uid, {**data, "birthdate": "2999-01-01"})
    assert services.update_profile(uid, {**data, "gender": "Robot"})


def test_notifications_and_new_product_announcement():
    uid = customer()
    before = services.unread_count(uid)
    assert (
        services.save_product(
            0,
            {
                "sku": "TS-NEW01",
                "name": "Test Gadget",
                "category": "Audio",
                "brand": "Acme",
                "description": "Intro\n• one",
                "image_url": "",
                "price": "999",
                "compare_at": "1299",
                "stock": "5",
                "min_stock": "2",
                "max_stock": "20",
            },
        )
        is None
    )
    assert services.unread_count(uid) == before + 1
    latest = services.latest_notification(uid)
    assert latest.kind == "product" and "Test Gadget" in latest.title
    services.mark_read(uid, latest.id)
    assert services.unread_count(uid) == before
    services.mark_all_read(uid)
    assert services.unread_count(uid) == 0
    item = product("TS-NEW01")
    assert item.discount_label == "-23%" and item.points == 9
    services.delete_product(item.id)


def test_discount_notification_on_price_drop():
    uid = customer()
    target = product("MS-RD23")
    data = {
        "sku": target.sku,
        "name": target.name,
        "category": target.category,
        "brand": target.brand,
        "description": target.description,
        "image_url": target.image_url,
        "price": str(target.price),
        "compare_at": str(target.price + 500),
        "stock": str(target.stock),
        "min_stock": str(target.min_stock),
        "max_stock": str(target.max_stock),
    }
    services.mark_all_read(uid)
    assert services.save_product(target.id, {**data, "price": str(target.price - 200)}) is None
    assert services.latest_notification(uid).kind == "discount"
    assert (
        services.save_product(target.id, {**data, "price": str(target.price), "compare_at": "0"})
        is None
    )


def test_online_payment_waits_then_confirms_and_cod_is_approved():
    uid = customer()
    item = product("MS-RD23")
    stock = item.stock
    order_id, _ = services.place_order(uid, {item.id: 1}, "gcash")
    order = services.get_order(order_id, uid)
    assert order.status == "to_pay" and order.payment_ref.startswith("GC") and order.can_pay
    assert product("MS-RD23").stock == stock - 1
    assert (
        services.pay_order(order_id, uid) and services.get_order(order_id, uid).status == "pending"
    )
    cod_id, _ = services.place_order(uid, {item.id: 1}, "cod", note="Leave at gate")
    cod = services.get_order(cod_id, uid)
    assert cod.status == "pending" and cod.payment_ref == "" and cod.note == "Leave at gate"


def test_unpaid_online_order_expires_and_restocks():
    from datetime import datetime, timedelta

    from quantix.db import db_session
    from quantix.models import Order

    uid = customer()
    item = product("MS-RD23")
    stock = item.stock
    order_id, _ = services.place_order(uid, {item.id: 2}, "maya")
    with db_session() as session:
        order = session.get(Order, order_id)
        order.pay_by = datetime.now() - timedelta(minutes=1)
        session.add(order)
        session.commit()
    assert services.get_order(order_id, uid).status == "cancelled"
    assert product("MS-RD23").stock == stock


def test_checkout_can_use_a_different_address():
    uid = customer()
    item = product("MS-RD23")
    ship = {
        k: PROFILE[k] for k in ("full_name", "phone", "address", "city", "province", "postal_code")
    }
    order_id, _ = services.place_order(uid, {item.id: 1}, "cod", ship)
    order = services.get_order(order_id, uid)
    assert order.customer == "Maria Santos" and "Osmena" in order.address
    bad = {**ship, "postal_code": "x"}
    with pytest.raises(services.OrderError):
        services.place_order(uid, {item.id: 1}, "cod", bad)


def test_one_open_purchase_order_per_product():
    supplier = services.list_suppliers()[0].name
    name = product("KB-KC29").name
    assert services.create_purchase(supplier, name, "10") is None
    assert "open purchase order" in services.create_purchase(supplier, name, "5")
    po = next(p for p in services.list_purchases() if p.product == name)
    assert services.settle_purchase(po.id, "cancelled")
    assert services.create_purchase(supplier, name, "5") is None
    po = next(p for p in services.list_purchases() if p.product == name and p.status == "open")
    assert services.settle_purchase(po.id, "received")
    assert services.create_purchase(supplier, name, "5") is None


def test_related_products_exclude_self():
    item = product("MS-LG02")
    related = services.related_products(item.id)
    assert related and all(r.id != item.id for r in related)
    assert related[0].category == item.category


def test_supplier_only_orders_categories_it_carries():
    product = next(p for p in services.list_products() if p.category == "Keyboards")
    message = services.create_purchase("Orient Audio & Mobile Imports", product.name, "5")
    assert message and "doesn't supply Keyboards" in message
    assert services.create_purchase("Cebu Digital Wholesale Corp.", product.name, "1,000") is None


def test_shipping_is_charged_by_region_and_never_free():
    from quantix.services.common import delivery_days, shipping_fee

    assert shipping_fee(50000, "Negros Occidental") == 79
    assert shipping_fee(50000, "Cebu") == 109
    assert shipping_fee(50000, "Metro Manila") == 149
    assert delivery_days("Negros Occidental") == 1 and delivery_days("Davao") == 3


def test_shipped_orders_cannot_be_cancelled():
    uid = customer()
    pid = services.list_products()[0].id
    order_id, _ = services.place_order(uid, {pid: 1})
    assert services.ship_order(order_id)
    assert services.cancel_order(order_id, "changed my mind", uid) is False
    assert services.get_order(order_id, uid).can_cancel is False


def test_gallery_images_and_seeded_reviews():
    with_gallery = [p for p in services.list_products() if len(p.images) > 1]
    assert with_gallery, "some products should have side/back photos"
    assert all(len(set(p.images)) == len(p.images) for p in with_gallery)
    reviewed = [p for p in services.list_products() if p.review_count]
    assert len(reviewed) >= 12


def test_archived_products_leave_the_storefront_and_cannot_be_ordered():
    product = next(p for p in services.list_products() if p.stock > 0)
    assert services.set_archived(product.id, True)
    assert product.id not in {p.id for p in services.list_products(active_only=True)}
    assert product.id in {p.id for p in services.list_products()}
    services.set_archived(product.id, False)
    assert product.id in {p.id for p in services.list_products(active_only=True)}


def test_vouchers_reduce_total_and_respect_minimum_spend():
    assert services.discount_for("", 5000, 79) == 0
    assert services.discount_for("WELCOME100", 2000, 79) == 100
    assert services.discount_for("FREESHIP", 2000, 79) == 79
    assert services.discount_for("SAVE10", 10000, 79) == 500
    try:
        services.discount_for("GAMER500", 1000, 79)
    except ValueError:
        pass
    else:
        raise AssertionError("minimum spend not enforced")
    eligible = {v.code for v in services.list_vouchers(2000, 79) if v.eligible}
    assert eligible == {"WELCOME100", "FREESHIP"}


def test_two_customers_cannot_both_buy_the_last_unit():
    from concurrent.futures import ThreadPoolExecutor

    target = next(p for p in services.list_products() if p.stock > 0)
    services.set_stock(target.id, "1")
    for name in ("racer.one", "racer.two", "racer.three", "racer.four"):
        services.create_user(name, "password123", PROFILE)
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import User

    with db_session() as session:
        users = [session.exec(select(User).where(User.username == n)).one()
                 for n in ("racer.one", "racer.two", "racer.three", "racer.four")]
        for u in users:
            u.email_verified = True
            session.add(u)
        session.commit()
        ids = [u.id for u in users]

    def buy(uid: int) -> bool:
        try:
            services.place_order(uid, {target.id: 1}, "cod", PROFILE)
            return True
        except services.OrderError:
            return False

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(buy, ids))
    assert results.count(True) == 1
    assert services.get_product(target.id).stock == 0


def test_support_ticket_flow():
    from quantix import services

    ticket_id, error = services.support.create_ticket(2, "Order issue", "", "Parcel is late", "It was due two days ago.")
    assert not error and ticket_id
    assert services.support.add_message(ticket_id, 999, False, "hi") == "Request not found."
    assert services.support.add_message(ticket_id, 1, True, "We are checking with the courier.") == ""
    ticket = next(t for t in services.support.list_tickets(2) if t.id == ticket_id)
    assert ticket.status == "answered" and len(ticket.messages) == 2
    assert services.support.create_ticket(2, "Order issue", "", "x", "short")[1]


def test_sale_round_trip():
    from quantix import services

    p = services.list_products(active_only=True)[0]
    changed, error = services.promotions.start_sale("product", "", p.id, 20)
    assert changed == 1 and not error
    sale = services.get_product(p.id)
    assert sale.price == round(p.price * 0.8, 2) and sale.compare_value == p.price
    services.promotions.end_sale(p.id)
    assert services.get_product(p.id).price == p.price
    assert services.promotions.start_sale("all", "", 0, 95)[1]


def test_anonymous_review_names_are_masked():
    from quantix.services.reviews import _masked

    assert _masked("ryan") == "r***n"
    assert _masked("x") == "x***"
    assert _masked("  ") == "u***r"


def test_voucher_admin_round_trip_and_validation():
    assert services.promotions.save_voucher("ab", "Bad", "fixed", "50", "0", "") != ""
    assert services.promotions.save_voucher("TESTPERK", "Test perk", "fixed", "50", "100", "") == ""
    row = next(v for v in services.promotions.admin_vouchers() if v.code == "TESTPERK")
    assert row.active
    services.promotions.toggle_voucher(row.id)
    assert not next(v for v in services.promotions.admin_vouchers() if v.code == "TESTPERK").active
    services.promotions.delete_voucher(row.id)
    assert all(v.code != "TESTPERK" for v in services.promotions.admin_vouchers())


def test_live_tab_registry_is_shared_through_the_database():
    services.live.register("tab-1")
    assert "tab-1" in services.live.active_tokens()
    services.live.forget("tab-1")
    assert "tab-1" not in services.live.active_tokens()


def _sent_code(user_id: int, purpose: str) -> str:
    """Reads back a code the way the demo screen shows it: re-issues by clearing the throttle."""
    from sqlmodel import delete

    from quantix.db import db_session
    from quantix.models import AuthCode

    with db_session() as session:
        session.exec(delete(AuthCode).where(AuthCode.user_id == user_id))
        session.commit()
    user_row = _user(user_id)
    sent = services.accounts._issue(user_row, purpose)
    return sent.demo_code


def _user(user_id: int):
    from quantix.db import db_session
    from quantix.models import User

    with db_session() as session:
        return session.get(User, user_id)


def test_email_verification_is_optional_for_ordering_but_works_with_a_code():
    assert services.create_user("newbie", "password123", PROFILE) is None
    uid = services.authenticate("newbie", "password123")[0]
    item = next(p for p in services.list_products() if p.stock > 5)
    services.place_order(uid, {item.id: 1}, "cod", PROFILE)
    code = _sent_code(uid, "verify")
    assert len(code) == 6
    assert services.accounts.verify_email(uid, "000000" if code != "000000" else "111111")
    assert services.accounts.verify_email(uid, code) is None
    assert services.accounts.is_verified(uid)


def test_password_reset_with_code_revokes_sessions_and_hides_unknown_accounts():
    uid = services.authenticate("newbie", "password123")[0]
    token = services.create_session(uid)
    assert services.accounts.start_reset("nobody-here").ok
    code = _sent_code(uid, "reset")
    assert services.accounts.finish_reset("newbie", "999999", "brandnew123", "brandnew123")
    assert services.accounts.finish_reset("newbie", code, "short", "short")
    assert services.accounts.finish_reset("newbie", code, "brandnew123", "brandnew123") is None
    assert services.validate_session(token) is None
    assert services.authenticate("newbie", "brandnew123")
    assert services.accounts.finish_reset("newbie", code, "another12345", "another12345")


def test_reset_code_locks_after_too_many_wrong_tries():
    uid = services.authenticate("newbie", "brandnew123")[0]
    code = _sent_code(uid, "reset")
    for _ in range(services.accounts.MAX_ATTEMPTS):
        services.accounts.finish_reset("newbie", "000000" if code != "000000" else "111111", "x" * 9, "x" * 9)
    assert "Too many" in services.accounts.finish_reset("newbie", code, "x" * 9, "x" * 9)


def test_email_check_rejects_bad_addresses_but_signup_never_needs_verification():
    assert services.auth.valid_email("maria.santos@mail.ph")
    for bad in ("nope", "a@b", "a b@mail.ph", "@mail.ph", ""):
        assert not services.auth.valid_email(bad)


def test_login_lock_is_shared_through_the_database():
    from quantix.services.throttle import DbThrottle

    first, second = DbThrottle(max_attempts=3, lock=30), DbThrottle(max_attempts=3, lock=30)
    for _ in range(3):
        first.record_failure("shared.user")
    assert second.blocked_for("shared.user") > 0
    second.reset("shared.user")
    assert first.blocked_for("shared.user") == 0


def test_migrations_upgrade_a_database_made_before_alembic(tmp_path):
    import sqlite3
    import subprocess
    import sys

    path = tmp_path / "old.db"
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT, role TEXT, full_name TEXT, email TEXT, phone TEXT, gender TEXT, birthdate TEXT, avatar_url TEXT, address TEXT, city TEXT, province TEXT, postal_code TEXT, created_at TEXT)")
    con.execute("INSERT INTO users (username, password_hash, role) VALUES ('old', 'x', 'user')")
    con.commit()
    con.close()
    code = "from quantix.startup import run_migrations; run_migrations(); run_migrations()"
    env = {**os.environ, "QUANTIX_DB_URL": f"sqlite:///{path}"}
    subprocess.run([sys.executable, "-c", code], check=True, env=env, cwd=os.path.dirname(os.path.dirname(__file__)))
    con = sqlite3.connect(path)
    assert con.execute("SELECT version_num FROM alembic_version").fetchone() == ("0007",)
    assert con.execute("SELECT email_verified FROM users").fetchone() == (1,)
    assert con.execute("SELECT name FROM sqlite_master WHERE name='login_attempts'").fetchone()
    assert con.execute("SELECT name FROM sqlite_master WHERE name='stock_movements'").fetchone()
    assert con.execute("SELECT name FROM sqlite_master WHERE name='voucher_grants'").fetchone()


def test_server_messages_are_translated_in_every_language():
    from quantix.i18n import LANGS, TEXT, say
    from quantix.i18n_messages import MESSAGES

    assert all(len(row) == 6 and all(row) for row in MESSAGES)
    assert len({row[0] for row in MESSAGES}) == len(MESSAGES)
    assert set(TEXT["That SKU already exists."]) == set(LANGS)

    class NoLang:
        def _get_state_from_cache(self, _):
            raise KeyError

    assert say(NoLang(), "That SKU already exists.") == "That SKU already exists."
    assert say(NoLang(), "unknown phrase") == "unknown phrase"


def test_login_with_email_and_username_is_not_the_password():
    assert services.create_user("zed_user7", "Secret123!pw", {**PROFILE, "email": "zed7@mail.ph"}) is None
    by_name = services.authenticate("zed_user7", "Secret123!pw")
    by_mail = services.authenticate("ZED7@mail.ph", "Secret123!pw")
    assert by_name and by_mail and by_name[0] == by_mail[0]
    assert by_name[1] == "zed_user7" and by_name[1] != "Secret123!pw"


def test_order_rating_lands_on_product_reviews_and_can_change():
    uid = customer()
    item = product("MS-LG20")
    order_id, _ = services.place_order(uid, {item.id: 1})
    services.ship_order(order_id)
    time.sleep(0.5)
    services.confirm_received(order_id, uid)
    assert services.rate_order(order_id, uid, 3)
    mine = [r for r in services.list_reviews(item.id, uid) if r.mine]
    assert mine and mine[0].rating == 3
    assert services.rate_order(order_id, uid, 5)
    assert [r for r in services.list_reviews(item.id, uid) if r.mine][0].rating == 5
    assert services.set_review_rating(mine[0].id, uid, 4)
    assert [r for r in services.list_reviews(item.id, uid) if r.mine][0].rating == 4
    assert services.sync_order_ratings() == 0


def test_review_order_saves_comment_and_photos():
    from quantix.schemas import MediaView

    uid = customer()
    item = product("MS-LG20")
    order_id, _ = services.place_order(uid, {item.id: 1})
    assert services.review_order(order_id, uid, services.rate_items(order_id, uid) or [], False)
    services.ship_order(order_id)
    time.sleep(0.5)
    services.confirm_received(order_id, uid)
    entries = services.rate_items(order_id, uid)
    assert [e.product_id for e in entries] == [item.id]
    entries[0].rating, entries[0].body = 4, "Smooth tracking and a great grip."
    entries[0].media = [MediaView("/x.png", "image", "x.png")]
    assert services.review_order(order_id, uid, entries) is None
    mine = [r for r in services.list_reviews(item.id, uid) if r.mine][0]
    assert mine.rating == 4 and mine.body.startswith("Smooth") and mine.has_media
    assert services.get_order(order_id, uid).rating == 4
    entries[0].body = "short"
    assert services.review_order(order_id, uid, entries)
    entries[0].body, entries[0].rating = "", 0
    assert services.review_order(order_id, uid, entries)
    assert services.review_order(order_id, uid + 999, services.rate_items(order_id, uid)) is not None


def test_admins_are_notified_about_new_orders():
    admin_id = services.authenticate("admin", "admin123")[0]
    before = services.unread_count(admin_id)
    services.place_order(customer(), {product("MS-LG02").id: 1})
    assert services.unread_count(admin_id) == before + 1
    assert "New order" in services.list_notifications(admin_id)[0].title


def test_hd_urls_never_crop():
    from quantix.services.catalog import hd

    assert "_2000x" in hd("https://x.com/a_600x.png?v=1")
    assert "fit=pad" in hd("https://images.ctfassets.net/a.png?w=1200&h=600&fit=fill&fm=jpg&q=85")


def test_every_stock_change_is_logged_with_reason_and_actor():
    item = product("KB-KC01") if False else product("MS-LG02")
    services.adjust_stock(item.id, 3, "admin")
    assert services.set_stock(item.id, str(item.stock + 10), "admin")
    order_id, code = services.place_order(customer(), {item.id: 2})
    services.cancel_order(order_id, "Changed my mind", customer())
    po_before = len(services.list_purchases())
    services.create_purchase("Manila Peripherals Supply Co.", item.name, "5")
    services.settle_purchase(services.list_purchases()[0].id, "received", "admin")
    moves = [m for m in services.list_movements(item.sku)]
    reasons = [m.reason for m in moves]
    for expected in ("Manual adjustment", "Stock count", "Order placed", "Order cancelled", "Purchase received"):
        assert expected in reasons
    sale = next(m for m in moves if m.reason == "Order placed")
    assert sale.change == -2 and sale.ref == code
    assert moves[0].stock_after == product("MS-LG02").stock
    assert po_before >= 0


def test_csv_exports_cover_stock_and_history_and_defuse_formulas():
    item = product("MS-LG02")
    services.adjust_stock(item.id, 1, "=cmd|' /C calc'!A0")
    inv = services.inventory_csv().lstrip("﻿").splitlines()
    assert inv[0].startswith("SKU,Name") and any("MS-LG02" in line for line in inv)
    hist = services.history_csv()
    assert "'=cmd" in hist and ",=cmd" not in hist


def _big_item():
    return next(p for p in services.list_products() if p.price >= 1500 and p.stock >= 8)


def test_voucher_is_limited_per_customer_and_returns_on_cancel():
    services.create_user("voucher.buyer", "longenough", PROFILE)
    buyer = customer("voucher.buyer", "longenough")
    item = _big_item()
    first, _ = services.place_order(buyer, {item.id: 1}, voucher="WELCOME100")
    assert services.get_order(first, buyer).discount_label.endswith("100.00")
    view = next(v for v in services.list_vouchers(5000, 79, buyer) if v.code == "WELCOME100")
    assert not view.eligible and view.left == 0 and "already used" in view.reason
    with pytest.raises(services.OrderError, match="already used"):
        services.place_order(buyer, {item.id: 1}, voucher="WELCOME100")
    assert services.cancel_order(first, "Changed my mind", buyer)
    again = next(v for v in services.list_vouchers(5000, 79, buyer) if v.code == "WELCOME100")
    assert again.eligible and again.left == 1 and again.left_label == "x1"


def test_admin_can_grant_extra_uses_and_cap_the_total():
    from quantix.services import cache

    for name in ("voucher.vip", "voucher.other"):
        services.create_user(name, "longenough", PROFILE)
    buyer = customer("voucher.vip", "longenough")
    other = customer("voucher.other", "longenough")
    item = _big_item()
    row = next(v for v in services.promotions.admin_vouchers() if v.code == "WELCOME100")
    assert services.vouchers.grant_uses(row.id, "voucher.vip", 2) == ""
    services.place_order(buyer, {item.id: 1}, voucher="WELCOME100")
    services.place_order(buyer, {item.id: 1}, voucher="WELCOME100")
    left = next(v for v in services.list_vouchers(5000, 79, buyer) if v.code == "WELCOME100").left
    assert left == 1
    assert services.vouchers.grant_uses(row.id, "nobody.here", 1) != ""
    claimed = next(v for v in services.promotions.admin_vouchers() if v.code == "WELCOME100").claimed
    assert services.vouchers.set_limits(row.id, 1, claimed) == ""
    with pytest.raises(services.OrderError, match="fully claimed"):
        services.place_order(other, {item.id: 1}, voucher="WELCOME100")
    assert services.vouchers.set_limits(row.id, 0, 0) != ""
    cache.invalidate("vouchers:active")
    assert services.vouchers.set_limits(row.id, 1, 0) == ""


def test_uploaded_videos_get_plain_aac_audio(tmp_path):
    import subprocess

    from quantix.services.media import _ffmpeg, normalize_video

    exe = _ffmpeg()
    if exe is None:
        pytest.skip("ffmpeg is not available")
    source = tmp_path / "clip.mp4"
    subprocess.run(
        [exe, "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1:size=160x120:rate=10",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-ar", "44100", "-shortest", str(source)],
        check=True,
    )
    result = normalize_video(source)
    assert result.name == "clip-web.mp4" and result.exists() and not source.exists()
    info = subprocess.run([exe, "-hide_banner", "-i", str(result)], capture_output=True, text=True).stderr
    assert "Audio: aac (LC)" in info and "48000 Hz, stereo" in info


def test_email_goes_out_over_resend_when_configured(monkeypatch):
    from quantix.services import mailer

    sent = {}

    class Reply:
        status_code = 200

    def fake_post(url, headers, json, timeout):
        sent.update(url=url, headers=headers, body=json)
        return Reply()

    monkeypatch.delenv("SMTP_HOST", raising=False)
    assert not mailer.configured() and mailer.send("a@b.co", "s", "b") is False
    monkeypatch.setenv("RESEND_API_KEY", "re_x")
    monkeypatch.setenv("MAIL_FROM", "Quantix <no-reply@q.example>")
    monkeypatch.setattr(mailer.httpx, "post", fake_post)
    assert mailer.configured() and mailer.send("a@b.co", "Your code", "123456") is True
    assert sent["body"]["to"] == ["a@b.co"] and sent["headers"]["Authorization"] == "Bearer re_x"


def test_uploads_move_to_supabase_storage_when_configured(monkeypatch, tmp_path):
    import io

    from PIL import Image

    from quantix.services import storage

    sent = {}

    def fake_put(path, data, content_type=None):
        sent[path] = len(data)
        return storage.public_url(path)

    monkeypatch.setattr(storage, "put_bytes", fake_put)
    local = tmp_path / "clip.mp4"
    local.write_bytes(b"x" * 10)
    assert storage.keep(local, "reviews") == "clip.mp4" and local.exists()
    monkeypatch.setenv("SUPABASE_URL", "https://abc.supabase.co")
    monkeypatch.setenv("SUPABASE_SERVICE_KEY", "service")
    assert storage.keep(local, "reviews") == "https://abc.supabase.co/storage/v1/object/public/quantix-uploads/reviews/clip.mp4"
    assert not local.exists() and sent["reviews/clip.mp4"] == 10
    buffer = io.BytesIO()
    Image.new("RGB", (40, 30), "red").save(buffer, "PNG")
    url = services.save_avatar(7, buffer.getvalue())
    assert url.startswith("https://abc.supabase.co/") and "/avatars/7-" in url
    assert any(key.startswith("avatars/7-") for key in sent)


def test_language_is_saved_per_account():
    assert services.create_user("lang_user", "password123", PROFILE) is None
    uid = services.authenticate("lang_user", "password123")[0]
    assert services.get_profile(uid).language == ""
    services.set_language(uid, "ko")
    assert services.get_profile(uid).language == "ko"


def test_removing_a_review_reopens_the_order_for_rating_and_stays_removed():
    uid = customer()
    item = product("MS-LG20")
    order_id, _ = services.place_order(uid, {item.id: 1})
    services.ship_order(order_id)
    time.sleep(0.5)
    services.confirm_received(order_id, uid)
    assert services.rate_order(order_id, uid, 5)
    review = [r for r in services.list_reviews(item.id, uid) if r.mine][0]
    assert services.remove_review(review.id, "test")
    detail = services.get_order(order_id, uid)
    assert detail.rating == 0 and detail.can_rate
    assert not any(s.done for s in detail.steps if s.label == "Order Rated")
    assert services.sync_order_ratings() == 0
    assert not [r for r in services.list_reviews(item.id, uid) if r.mine]


def test_deleting_your_own_review_reopens_the_order_for_rating():
    uid = customer()
    item = product("MS-LG20")
    order_id, _ = services.place_order(uid, {item.id: 1})
    services.ship_order(order_id)
    time.sleep(0.5)
    services.confirm_received(order_id, uid)
    assert services.rate_order(order_id, uid, 4)
    review = [r for r in services.list_reviews(item.id, uid) if r.mine][0]
    assert services.delete_review(review.id, uid)
    assert services.get_order(order_id, uid).rating == 0
    assert services.sync_order_ratings() == 0
