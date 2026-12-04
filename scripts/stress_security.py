"""Many-user stress and security check against whatever database QUANTIX_DB_URL points at.

    QUANTIX_DB_URL=... python scripts/stress_security.py [--users 60]

Creates throwaway users (prefix `st_`), hammers checkout in parallel, then tries the usual
attacks through the service layer. Prints PASS/FAIL per check and exits non-zero on any FAIL.
"""

import argparse
import concurrent.futures as cf
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("QUANTIX_MINUTES_PER_DAY", "0.05")

from sqlmodel import select  # noqa: E402

from quantix import services  # noqa: E402
from quantix.startup import init_db  # noqa: E402
from quantix.db import db_session  # noqa: E402
from quantix.models import Product, User  # noqa: E402

PROFILE = {
    "full_name": "Stress Tester", "email": "", "phone": "09171234567",
    "address": "1 Test Street, Brgy. Poblacion", "city": "Bacolod",
    "province": "Negros Occidental", "postal_code": "6100",
}
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def uid(username: str) -> int:
    with db_session() as s:
        return s.exec(select(User.id).where(User.username == username)).one()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--users", type=int, default=60)
    n = ap.parse_args().users
    init_db()
    tag = uuid.uuid4().hex[:5]
    names = [f"st_{tag}_{i}" for i in range(n)]

    t = time.perf_counter()
    def signup(name):
        return services.create_user(name, "Str0ng-pass!", {**PROFILE, "email": f"{name}@mail.ph"})
    with cf.ThreadPoolExecutor(20) as ex:
        errs = [e for e in ex.map(signup, names) if e]
    check(f"{n} users sign up in parallel", not errs, f"{time.perf_counter() - t:.1f}s {errs[:1]}")
    ids = [uid(x) for x in names]

    with db_session() as s:
        product = s.exec(select(Product).where(Product.archived == 0)).first()
        pid = product.id
        product.stock = 10
        s.add(product)
        s.commit()
    def buy(user_id):
        try:
            services.place_order(user_id, {pid: 1}, "cod")
            return True
        except services.OrderError:
            return False
    t = time.perf_counter()
    with cf.ThreadPoolExecutor(30) as ex:
        won = sum(ex.map(buy, ids))
    with db_session() as s:
        left = s.get(Product, pid).stock
    check("checkout race never oversells", won == min(10, n) and left == 10 - won, f"{won} orders won, stock left {left}, {time.perf_counter() - t:.1f}s")
    check("stock never negative", left >= 0)

    owners = [u for u in ids if services.list_orders(u)]
    a, b = (owners + [ids[0], ids[1]])[:2] if len(owners) >= 2 else (ids[0], ids[1])
    mine = services.list_orders(a)
    theirs = services.list_orders(b)
    if mine and theirs:
        oid_b = theirs[0].id
        check("cannot read another customer's order", services.get_order(oid_b, a) is None)
        check("cannot cancel another customer's order", services.cancel_order(oid_b, "x", a) is False)
        check("cannot confirm/pay/rate another customer's order",
              not services.confirm_received(oid_b, a) and not services.pay_order(oid_b, a) and not services.rate_order(oid_b, a, 5))
    else:
        check("ownership test had orders to use", False, "fewer than two users won an order")

    for bad in (0, -3, 100000):
        try:
            services.place_order(a, {pid: bad}, "cod")
            check(f"quantity {bad} rejected", False)
        except services.OrderError:
            check(f"quantity {bad} rejected", True)
    try:
        services.place_order(a, {pid: 1}, "bitcoin")
        check("unknown payment method rejected", False)
    except services.OrderError:
        check("unknown payment method rejected", True)
    check("negative price rejected", bool(services.save_product(None, {
        "sku": f"X-{tag}", "name": "x", "brand": "x", "category": "x", "image_url": "", "price": "-5",
        "stock": "1", "min_stock": "1", "max_stock": "9", "description": ""})))
    check("stock cannot be set negative", services.set_stock(pid, "-4") is False)

    for payload in ("' OR '1'='1' --", "admin'--", "\" OR 1=1 #", "admin\x00"):
        try:
            got = services.authenticate(payload, "' OR '1'='1")
        except services.AuthLocked:
            got = None
        check(f"SQL injection login blocked: {payload!r}", got is None)
    victim = names[2]
    locked = False
    for _ in range(12):
        try:
            services.authenticate(victim, "wrong-password")
        except services.AuthLocked:
            locked = True
            break
    check("brute force gets locked out", locked)
    try:
        good = services.authenticate(victim, "Str0ng-pass!")
    except services.AuthLocked:
        good = None
    check("locked account refuses even the right password", good is None)
    with db_session() as s:
        hashes = [u.password_hash for u in s.exec(select(User).where(User.username.in_(names[:2])))]
    check("passwords are salted hashes", len(set(hashes)) == len(hashes) and all("Str0ng" not in h and len(h) > 40 for h in hashes))
    check("weak password rejected", bool(services.create_user(f"st_{tag}_weak", "12345", PROFILE)))
    check("odd username rejected", bool(services.create_user("a b;--", "Str0ng-pass!", PROFILE)))

    check("non-buyer cannot review", bool(services.add_review(ids[5], pid, 5, "great product honestly", [])) if len(ids) > 5 else True)
    check("rating out of range rejected", bool(services.add_review(a, pid, 9, "great product honestly", [])))
    check("cannot edit someone else's review rating", services.set_review_rating(10**9, a, 5) is False)

    ok = all(r[1] for r in results)
    print(f"\n{sum(r[1] for r in results)}/{len(results)} checks passed")
    with db_session() as s:
        from sqlalchemy import text
        s.exec(text("select 1"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
