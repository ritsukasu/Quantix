"""Analytics, the admin Users tools, health probes and structured logging."""

import asyncio
import json
import logging
import os
import tempfile

os.environ["QUANTIX_DB_URL"] = os.getenv("QUANTIX_TEST_DB_URL") or f"sqlite:///{tempfile.mkdtemp()}/part2.db"
os.environ["QUANTIX_ADVANCE_SECONDS"] = "0"
os.environ["QUANTIX_MINUTES_PER_DAY"] = "0.0005"

import pytest  # noqa: E402

from quantix import observability, services  # noqa: E402
from quantix.startup import init_db  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def database():
    init_db()


def _id(username: str) -> int:
    identity = services.authenticate(username, {"admin": "admin123", "demo": "demo123"}[username])
    assert identity is not None
    return identity[0]


def _call(app, path: str, headers: list | None = None):
    sent: list[dict] = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    scope = {"type": "http", "method": "GET", "path": path, "headers": headers or []}
    asyncio.run(app(scope, receive, send))
    start = next(m for m in sent if m["type"] == "http.response.start")
    body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return start["status"], dict(start["headers"]), body


async def _teapot(scope, receive, send):
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"ok"})


class TestAnalytics:
    def test_window_is_zero_filled(self):
        view = services.analytics.snapshot(7)
        assert len(view.trend) == 7

    def test_totals_match_trend(self):
        view = services.analytics.snapshot(30)
        assert view.orders == sum(point["orders"] for point in view.trend)
        assert view.revenue == pytest.approx(sum(point["revenue"] for point in view.trend))

    def test_days_are_clamped(self):
        assert len(services.analytics.snapshot(0).trend) == 1
        assert len(services.analytics.snapshot(10_000).trend) == services.analytics.MAX_DAYS

    def test_statuses_belong_to_the_pipeline(self):
        view = services.analytics.snapshot(14)
        assert {row["key"] for row in view.statuses} <= set(services.analytics.PIPELINE)
        assert sum(row["orders"] for row in view.statuses) >= view.orders


class TestUsers:
    def test_directory_and_stats(self):
        rows = services.users.list_users()
        stats = services.users.stats()
        assert stats.total == len(rows) <= 200
        assert stats.admins >= 1
        assert stats.customers + stats.admins == stats.total

    def test_search_and_filters(self):
        assert [u.username for u in services.users.list_users(query="demo")] == ["demo"]
        assert all(u.role == "admin" for u in services.users.list_users(role="admin"))
        assert services.users.list_users(status="suspended") == []

    def test_admin_cannot_act_on_self(self):
        admin = _id("admin")
        assert services.users.set_role(admin, admin, "user")
        assert services.users.set_suspended(admin, admin, True)
        assert services.users.sign_out_everywhere(admin, admin)
        assert services.users.reset_password(admin, admin)[0]

    def test_customers_cannot_manage_users(self):
        demo, admin = _id("demo"), _id("admin")
        assert services.users.set_role(demo, admin, "user")
        assert services.users.set_suspended(demo, admin, True)

    def test_roles_change_between_admins_only(self):
        admin, demo = _id("admin"), _id("demo")
        assert services.users.add_user(admin, "second_admin", "Str0ngpass!", "Second Admin", "second@mail.ph", "admin") == ""
        second = next(u.id for u in services.users.list_users(query="second_admin"))

        assert services.users.set_role(admin, second, "user") == ""
        assert services.users.set_role(admin, second, "admin") == ""
        assert services.users.set_role(second, admin, "nonsense")
        assert services.users.set_role(admin, demo, "admin") == ""
        assert services.users.set_role(demo, second, "user") == ""
        assert services.users.set_role(admin, demo, "user") == ""

    def test_suspend_blocks_sign_in_and_kills_sessions(self):
        admin, demo = _id("admin"), _id("demo")
        token = services.create_session(demo)
        assert services.validate_session(token) is not None

        assert services.users.set_suspended(admin, demo, True) == ""
        assert services.validate_session(token) is None
        with pytest.raises(services.AccountSuspended):
            services.authenticate("demo", "demo123")
        assert services.authenticate("demo", "wrong-password") is None

        assert services.users.set_suspended(admin, demo, False) == ""
        assert services.authenticate("demo", "demo123") is not None

    def test_reset_password_replaces_credentials(self):
        admin, demo = _id("admin"), _id("demo")
        token = services.create_session(demo)
        error, temporary = services.users.reset_password(admin, demo)
        assert error == "" and len(temporary) >= 8
        assert services.validate_session(token) is None
        assert services.authenticate("demo", "demo123") is None
        assert services.authenticate("demo", temporary) is not None
        services.users.reset_password(admin, demo)

    def test_add_user_rejects_duplicates_and_weak_passwords(self):
        admin = _id("admin")
        assert services.users.add_user(admin, "demo", "Str0ngpass!", "Dup Licate", "dup@mail.ph", "user")
        assert services.users.add_user(admin, "newbie", "123", "New Bie", "newbie@mail.ph", "user")


class TestProbes:
    def test_liveness_is_unauthenticated_json(self):
        status, _, body = _call(observability.Observability(_teapot), "/healthz")
        assert status == 200 and json.loads(body)["status"] == "alive"

    def test_readiness_checks_the_database(self):
        status, _, body = _call(observability.Observability(_teapot), "/readyz")
        payload = json.loads(body)
        assert status == 200 and payload["database"] == "ok"

    def test_metrics_hidden_without_token(self, monkeypatch):
        monkeypatch.delenv("QUANTIX_METRICS_TOKEN", raising=False)
        assert _call(observability.Observability(_teapot), "/metrics")[0] == 404

    def test_metrics_need_the_right_token(self, monkeypatch):
        monkeypatch.setenv("QUANTIX_METRICS_TOKEN", "s3cret")
        app = observability.Observability(_teapot)
        assert _call(app, "/metrics", [(b"authorization", b"Bearer nope")])[0] == 404
        status, _, body = _call(app, "/metrics", [(b"authorization", b"Bearer s3cret")])
        assert status == 200 and b"quantix_http_requests_total" in body

    def test_regular_requests_get_a_request_id(self):
        _, headers, _ = _call(observability.Observability(_teapot), "/shop")
        assert b"x-request-id" in headers


class TestLogging:
    def test_json_lines_carry_structured_fields(self):
        record = logging.LogRecord("quantix.orders", logging.INFO, __file__, 1, "order placed", (), None)
        record.order_id = 42
        entry = json.loads(observability.JsonFormatter().format(record))
        assert entry["message"] == "order placed" and entry["order_id"] == 42 and entry["level"] == "INFO"


class TestProductNames:
    def test_every_seeded_product_has_all_five_translations(self):
        from quantix.catalog_seed import PRODUCTS
        from quantix.product_names import LANGS, NAMES

        for code in LANGS:
            assert all(p.name in NAMES[code] for p in PRODUCTS), code

    def test_brand_and_model_are_kept(self):
        from quantix.product_names import localize

        for code in ("ko", "ja", "zh", "es"):
            assert localize("Sony WH-1000XM5 Wireless Noise Cancelling Headphones (Black)", code).startswith("Sony WH-1000XM5")

    def test_languages_differ_from_english(self):
        from quantix.product_names import localize

        english = "JBL Flip 7 Portable Waterproof Bluetooth Speaker (Black and Orange)"
        assert len({localize(english, c) for c in ("fil", "ko", "ja", "zh", "es")} | {english}) == 6

    def test_new_products_are_translated_with_the_glossary(self):
        from quantix.product_names import learn, localize

        name = "Razer BlackWidow V4 Mechanical Gaming Keyboard (Black)"
        learn(name)
        assert localize(name, "ko") == "Razer BlackWidow V4 기계식 게이밍 키보드 (블랙)"
        assert localize(name, "es").startswith("Razer BlackWidow V4 Teclado")

    def test_unknown_names_are_left_alone(self):
        from quantix.product_names import learn, localize

        learn("Totally Unknown Gadget Pro")
        assert localize("Totally Unknown Gadget Pro", "ja") == "Totally Unknown Gadget Pro"

    def test_search_matches_any_language(self):
        from quantix.product_names import haystack

        text = haystack("Keychron K2 Hot-swappable Wireless Mechanical Keyboard (Black)")
        assert "機械" not in text and "기계식" in text and "teclado" in text and "keyboard" in text


class TestHardening:
    def test_pages_carry_a_full_csp_for_their_own_host(self):
        from quantix.security import SecurityHeaders

        _status, headers, _body = _call(
            SecurityHeaders(_teapot), "/", [(b"host", b"shop.example.com"), (b"x-forwarded-proto", b"https")]
        )
        csp = headers[b"content-security-policy"].decode()
        assert "default-src 'self'" in csp and "object-src 'none'" in csp and "frame-ancestors 'none'" in csp
        assert "wss://shop.example.com" in csp and "https://shop.example.com" in csp

    def test_a_forged_host_header_cannot_inject_into_the_policy(self):
        from quantix.security import SecurityHeaders

        _status, headers, _body = _call(SecurityHeaders(_teapot), "/", [(b"host", b"x.com; script-src *")])
        assert "script-src *" not in headers[b"content-security-policy"].decode()

    def test_image_mirror_refuses_private_and_plain_http_addresses(self):
        import importlib.util
        from pathlib import Path

        spec = importlib.util.spec_from_file_location("mirror", Path(__file__).parent.parent / "scripts" / "mirror_product_images.py")
        mirror = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mirror)
        for url in ("http://example.com/a.png", "https://127.0.0.1/a.png", "https://localhost/a.png"):
            with pytest.raises(ValueError):
                mirror.download(url)

    def test_image_mirror_rewrites_product_urls(self, monkeypatch):
        import importlib.util
        from pathlib import Path

        from sqlmodel import select

        from quantix.db import db_session
        from quantix.models import Product

        spec = importlib.util.spec_from_file_location("mirror2", Path(__file__).parent.parent / "scripts" / "mirror_product_images.py")
        mirror = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mirror)
        monkeypatch.setenv("SUPABASE_URL", "https://own.supabase.co")
        monkeypatch.setenv("SUPABASE_SERVICE_KEY", "test")
        monkeypatch.setattr(mirror, "download", lambda url: (b"png", "image/png"))
        monkeypatch.setattr(mirror.storage, "put_bytes", lambda name, data, kind=None: f"https://own.supabase.co/storage/v1/object/public/quantix-uploads/{name}")
        monkeypatch.setattr("sys.argv", ["mirror", "--apply"])
        assert mirror.main() == 0
        with db_session() as session:
            urls = [p.image_url for p in session.exec(select(Product)).all() if p.image_url.startswith("http")]
        assert urls and all("own.supabase.co" in u for u in urls)


def _uid(username: str) -> int:
    from sqlmodel import select

    from quantix.db import db_session
    from quantix.models import User

    with db_session() as session:
        return session.exec(select(User.id).where(User.username == username)).one()


class TestContentPolicy:
    @pytest.mark.parametrize(
        "text",
        [
            "Great mouse, buy it at www.cheapmice.com",
            "visit https://shop.example/x for a discount",
            "message me at someone@example.com",
            "call me 0917 123 4567 for a deal",
            "this is fucking terrible",
            "putangina ang tagal ng delivery",
        ],
    )
    def test_screen_rejects_breaking_text(self, text):
        from quantix import content_rules

        assert content_rules.screen(text)

    @pytest.mark.parametrize(
        "text",
        [
            "Battery lasts about 70 hours and the Superlight 2 feels very light.",
            "Arrived in 3 days, box was clean. Paid ₱7,990.00 and worth it.",
            "The Pro X 2 has a 32000 DPI sensor.",
        ],
    )
    def test_screen_allows_normal_reviews(self, text):
        from quantix import content_rules

        assert content_rules.screen(text) is None

    def test_review_with_a_link_is_rejected_by_the_service(self):
        user = _uid("demo")
        error = services.reviews.add_review(user, 1, 5, "Best price at www.spam.com, trust me", [])
        assert error and "Links" in error

    def test_admin_removal_deletes_the_review_and_tells_the_author(self):
        from sqlmodel import select

        from quantix.db import db_session
        from quantix.models import Notification, Review

        user = _uid("demo")
        with db_session() as session:
            review = Review(product_id=1, user_id=user, author="Demo", rating=1, body="Not what I expected at all")
            session.add(review)
            session.commit()
            review_id = review.id
        assert services.remove_review(review_id, "Off topic") is True
        assert services.remove_review(review_id) is False
        with db_session() as session:
            assert session.get(Review, review_id) is None
            note = session.exec(select(Notification).where(Notification.user_id == user, Notification.kind == "review")).first()
        assert note is not None and note.link == "/content-policy"

    def test_seller_reply_is_screened_too(self):
        from quantix.db import db_session
        from quantix.models import Review

        with db_session() as session:
            review = Review(product_id=1, user_id=_uid("demo"), author="Demo", rating=4, body="Solid product overall")
            session.add(review)
            session.commit()
            review_id = review.id
        assert services.reply_to_review(review_id, "Email us at shop@example.com") is not None
        assert services.reply_to_review(review_id, "Thanks for the kind words!") is None


class TestReviewNotifiesAdmins:
    def test_new_review_alerts_every_admin(self, monkeypatch):
        from sqlmodel import delete, select

        from quantix.db import db_session
        from quantix.models import Notification, Review, User

        user = _uid("demo")
        monkeypatch.setattr(services.reviews, "_has_completed_purchase", lambda *_: True)
        with db_session() as session:
            session.exec(delete(Review).where(Review.user_id == user, Review.product_id == 3))
            session.commit()
            admins = list(session.exec(select(User.id).where(User.role == "admin")))
        assert services.reviews.add_review(user, 3, 5, "Works exactly as described, very happy", []) is None
        with db_session() as session:
            for admin in admins:
                note = session.exec(
                    select(Notification).where(Notification.user_id == admin, Notification.kind == "new_review")
                ).first()
                assert note is not None and note.link == "/reviews"


class TestReviewListIsBounded:
    def test_review_list_honours_its_limit(self):
        from quantix.db import db_session
        from quantix.models import Review

        user = _uid("demo")
        with db_session() as session:
            for n in range(6):
                session.add(Review(product_id=9, user_id=user, author="Demo", rating=4, body=f"Bulk review number {n} for the limit test"))
            session.commit()
        assert len(services.reviews.list_reviews(9, None, limit=3)) == 3
