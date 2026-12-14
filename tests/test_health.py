"""The database failsafe: slow and dead databases must never hang a customer."""

import os
import tempfile

os.environ["QUANTIX_DB_URL"] = os.getenv("QUANTIX_TEST_DB_URL") or f"sqlite:///{tempfile.mkdtemp()}/health.db"
os.environ["QUANTIX_ADVANCE_SECONDS"] = "0"
os.environ["QUANTIX_MINUTES_PER_DAY"] = "0.0005"

import pytest  # noqa: E402

from quantix import health, services  # noqa: E402
from quantix.health import DatabaseBusy  # noqa: E402
from quantix.startup import init_db  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def database():
    init_db()


@pytest.fixture(autouse=True)
def _release():
    health.force(None)
    health._recover()
    yield
    health.force(None)
    health._recover()


def _some_product_id() -> int:
    return services.list_products()[0].id


def test_reads_fall_back_to_last_good_data_when_down():
    good = services.list_products(active_only=True)
    assert good
    health.force("down")
    again = services.list_products(active_only=True)
    assert [p.id for p in again] == [p.id for p in good]


def test_slow_database_serves_saved_copy_and_refreshes():
    good = services.list_products(active_only=True)
    health.force("slow")
    assert [p.id for p in services.list_products(active_only=True)] == [p.id for p in good]


def test_down_without_saved_copy_raises_friendly_error():
    health.force("down")
    with pytest.raises(DatabaseBusy):
        services.list_orders(987654)


def test_checkout_stops_fast_when_down():
    pid = _some_product_id()
    health.force("down")
    with pytest.raises(DatabaseBusy):
        services.place_order(1, {pid: 1})


def test_writes_stop_fast_when_down():
    pid = _some_product_id()
    health.force("down")
    with pytest.raises(DatabaseBusy):
        services.set_archived(pid, False)


def test_saved_copy_cannot_be_changed_by_callers():
    first = services.list_products(active_only=True)
    first.clear()
    health.force("down")
    assert services.list_products(active_only=True)


def test_status_trips_and_recovers():
    assert health.status() == "ok"
    for _ in range(health.TRIP_DOWN):
        health._fail.append(__import__("time").monotonic())
    assert health.status() == "down"
    health._recover()
    assert health.status() == "ok"


def test_normal_operation_unaffected():
    assert health.status() == "ok"
    assert services.list_products()


def test_support_limits_and_ownership():
    from quantix.services import support

    uname = f"sup_{__import__('uuid').uuid4().hex[:6]}"
    other = f"sup_{__import__('uuid').uuid4().hex[:6]}"
    mk = lambda n: services.create_user(  # noqa: E731
        n, "Passw0rd!x", {"full_name": "Sup Tester", "email": n + "@mail.ph", "phone": "09171234567",
                          "address": "1 Test Street, Brgy. Poblacion", "city": "Bacolod",
                          "province": "Negros Occidental", "postal_code": "6100"})
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import User

    assert mk(uname) is None and mk(other) is None
    with db_session() as s:
        a_id = s.exec(select(User.id).where(User.username == uname)).one()
        b_id = s.exec(select(User.id).where(User.username == other)).one()
    ids = []
    for i in range(support.MAX_NEW_PER_HOUR):
        tid, err = support.create_ticket(a_id, "Other", "", f"Question number {i}", "Where is my parcel please?")
        assert not err, err
        ids.append(tid)
    tid, err = support.create_ticket(a_id, "Other", "", "One too many", "Where is my parcel please?")
    assert tid == 0 and err
    assert support.add_message(ids[0], b_id, False, "hello") == "Request not found."
    assert support.add_message(ids[0], a_id, False, "any news?") == ""
    support.set_status(ids[0], b_id, False, "resolved")
    assert next(t for t in support.list_tickets(a_id) if t.id == ids[0]).status != "resolved"
    assert all(t.id not in ids for t in support.list_tickets(b_id))


def test_support_archive_and_notification_link():
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import Notification, User
    from quantix.services import support

    name = f"arc_{__import__('uuid').uuid4().hex[:6]}"
    assert services.create_user(name, "Passw0rd!x", {"full_name": "Arc Tester", "email": name + "@mail.ph", "phone": "09171234567",
                                                    "address": "1 Test Street, Brgy. Poblacion", "city": "Bacolod",
                                                    "province": "Negros Occidental", "postal_code": "6100"}) is None
    with db_session() as s:
        uid = s.exec(select(User.id).where(User.username == name)).one()
    tid, err = support.create_ticket(uid, "Other", "", "Archive me please", "Where is my parcel please?")
    assert not err
    assert support.add_message(tid, 1, True, "Hello from support") == ""
    with db_session() as s:
        link = s.exec(select(Notification.link).where(Notification.user_id == uid).order_by(Notification.id.desc())).first()
    assert link == f"/help?ticket={tid}"
    support.set_status(tid, uid, False, "archived")
    assert next(t for t in support.list_tickets(None) if t.id == tid).status != "archived"
    support.set_status(tid, 1, True, "archived")
    assert next(t for t in support.list_tickets(None) if t.id == tid).status == "archived"
    assert next(t for t in support.list_tickets(uid) if t.id == tid).status == "resolved"
    assert support.open_count() >= 0


def test_security_headers_do_not_lock_html_pages():
    import asyncio

    from quantix.security import SecurityHeaders

    async def serve(content_type: bytes):
        async def app(scope, receive, send):
            await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", content_type)]})
            await send({"type": "http.response.body", "body": b""})

        seen = {}

        async def send(message):
            if message["type"] == "http.response.start":
                seen.update(dict(message["headers"]))

        await SecurityHeaders(app)({"type": "http", "headers": []}, None, send)
        return seen[b"content-security-policy"]

    assert asyncio.run(serve(b"application/json")).startswith(b"default-src 'none'")
    assert b"frame-ancestors 'none'" in asyncio.run(serve(b"text/html; charset=utf-8"))


def test_csp_allows_uploads_from_the_backend_origin(monkeypatch):
    import reflex as rx

    from quantix.security import content_security_policy

    monkeypatch.setattr(rx.config.get_config(), "api_url", "http://localhost:8000")
    policy = {part.split()[0]: part for part in content_security_policy().split("; ")}
    assert "http://localhost:8000" in policy["img-src"]
    assert "http://localhost:8000" in policy["media-src"]
