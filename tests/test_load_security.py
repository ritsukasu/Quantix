import os
import tempfile
from concurrent.futures import ThreadPoolExecutor

os.environ["QUANTIX_DB_URL"] = (
    os.getenv("QUANTIX_TEST_DB_URL") or f"sqlite:///{tempfile.mkdtemp()}/load.db"
)

import pytest  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlmodel import SQLModel, select  # noqa: E402

from quantix import services  # noqa: E402
from quantix.db import db_session, engine
from quantix.health import DatabaseBusy  # noqa: E402
from quantix.models import Product, User  # noqa: E402
from quantix.startup import init_db  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def database():
    SQLModel.metadata.drop_all(engine)
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    init_db()


def _customer(name: str) -> int:
    with db_session() as session:
        user = session.exec(select(User).where(User.username == name)).one()
        user.email_verified = True
        session.add(user)
        session.commit()
    return services.authenticate(name, f"{name}123")[0]


def _product():
    return next(p for p in services.list_products() if p.stock >= 5)


def test_many_buyers_never_oversell():
    item = _product()
    with db_session() as session:
        row = session.get(Product, item.id)
        row.stock = 5
        session.add(row)
        session.commit()
    buyer = _customer("demo")

    def buy(_):
        try:
            services.place_order(buyer, {item.id: 1})
            return 1
        except (services.OrderError, DatabaseBusy):
            return 0

    with ThreadPoolExecutor(max_workers=24) as pool:
        won = sum(pool.map(buy, range(40)))
    left = next(p for p in services.list_products() if p.id == item.id).stock
    assert won == 5 and left == 0


def test_customers_cannot_touch_each_others_orders():
    item = next(p for p in services.list_products() if p.stock >= 1)
    owner = _customer("demo")
    order_id, _code = services.place_order(owner, {item.id: 1})
    stranger = services.create_user(
        "stranger",
        "stranger123",
        {"full_name": "S T", "email": "s@mail.ph", "phone": "09181234567", "address": "1 Main Street",
         "city": "Cebu City", "province": "Cebu", "postal_code": "6000"},
    )
    assert stranger is None
    other = _customer("stranger")
    assert services.get_order(order_id, other) is None
    assert not services.cancel_order(order_id, "nope", other)
    assert not services.confirm_received(order_id, other)


def test_reset_request_does_not_reveal_accounts():
    known = services.accounts.start_reset("demo")
    again = services.accounts.start_reset("demo")
    unknown = services.accounts.start_reset("nobody-here")
    assert (known.ok, again.ok, unknown.ok) == (True, True, True)
    assert not again.error and not unknown.error
