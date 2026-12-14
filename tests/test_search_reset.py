import os

os.environ.setdefault("QUANTIX_ALLOW_SQLITE", "1")

from quantix.quantix import ROUTES
from quantix.states.shop import ShopState


def _names(handlers):
    return {getattr(h, "fn", h).__name__ for h in handlers}


def test_non_shop_customer_pages_clear_the_top_search():
    cleared = {path for path, _, _, loads in ROUTES if "reset_search" in _names(loads)}
    assert {"/help", "/cart", "/checkout", "/my-orders", "/profile"} <= cleared


def test_shop_and_product_keep_the_search():
    kept = {path for path, _, _, loads in ROUTES if "reset_search" not in _names(loads)}
    assert {"/shop", "/product/[product_id]"} <= kept


def test_reset_search_is_exposed_as_an_event():
    assert hasattr(ShopState, "reset_search")
