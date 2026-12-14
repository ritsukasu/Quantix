import logging
import os

import reflex as rx

from .theme import THEME_COLOR

from . import health
from .connection import connection_notice
from .db import warm_pool
from .observability import Observability, configure_logging
from .pages.accounts import forgot_page, verify_page
from .pages.admin import dashboard_page, inventory_page, orders_page
from .pages.analytics import analytics_page
from .pages.auth import login_page
from .pages.checkout import checkout_page, order_placed_page
from .pages.customer import cart_page, my_orders_page, profile_page, shop_page
from .pages.landing import landing_page
from .pages.legal import content_policy_page, privacy_page, terms_page
from .pages.notifications import notifications_page
from .pages.order_detail import admin_order_page, customer_order_page
from .pages.product import product_page
from .pages.promotions import promotions_page
from .pages.purchasing import purchasing_page
from .pages.rate import rate_page
from .pages.reviews import reviews_page
from .pages.support import help_page
from .pages.support_inbox import support_inbox_page
from .pages.users import users_page
from .security import SecurityHeaders, content_security_policy
from .startup import init_db
from .states.accounts import AccountState
from .states.admin_orders import OrdersState
from .states.analytics import AnalyticsState
from .states.auth import AuthState
from .states.checkout import CheckoutState
from .states.dashboard import DashboardState
from .states.inbox import InboxState
from .states.inventory import InventoryState
from .states.notifications import NotifyState
from .states.orders import OrderDetailState
from .states.profile import ProfileState
from .states.promotions import PromotionsState
from .states.purchasing import PurchasingState
from .states.rate import RateState
from .states.reviews import ProductDetailState, ReviewsState
from .states.shop import ShopState
from .states.support import HelpState
from .states.users import UsersState

configure_logging()
health.start_safely(init_db)
warm_pool()
health.arm_drill()

if os.getenv("SENTRY_DSN"):
    import sentry_sdk

    sentry_sdk.init(
        dsn=os.environ["SENTRY_DSN"],
        traces_sample_rate=float(os.getenv("SENTRY_TRACES", "0")),
    )

ADMIN, CUSTOMER = AuthState.guard_admin, AuthState.guard_customer
AUTHED = AuthState.guard_authenticated
FRESH = ShopState.reset_search


def route(path: str, page, title: str, *on_load) -> tuple:
    return path, page, f"{title} · Quantix", list(on_load)


ROUTES = (
    route("/", landing_page, "Stock, sales and purchasing"),
    route("/terms", terms_page, "Terms of service"),
    route("/privacy", privacy_page, "Privacy policy"),
    route("/content-policy", content_policy_page, "Content policy"),
    route("/login", login_page, "Sign in", AuthState.guard_guest),
    route(
        "/forgot-password",
        forgot_page,
        "Reset password",
        AuthState.guard_guest,
        AccountState.open_forgot,
    ),
    route(
        "/verify-email", verify_page, "Verify email", CUSTOMER, AccountState.open_verify
    ),
    route("/dashboard", dashboard_page, "Dashboard", ADMIN, DashboardState.load),
    route("/analytics", analytics_page, "Analytics", ADMIN, AnalyticsState.open),
    route("/users", users_page, "Users", ADMIN, UsersState.load),
    route("/inventory", inventory_page, "Inventory", ADMIN, InventoryState.load),
    route("/orders", orders_page, "Orders", ADMIN, OrdersState.load),
    route(
        "/orders/[order_id]",
        admin_order_page,
        "Order details",
        ADMIN,
        OrderDetailState.load,
    ),
    route("/purchasing", purchasing_page, "Purchasing", ADMIN, PurchasingState.load),
    route("/reviews", reviews_page, "Reviews", ADMIN, ReviewsState.load),
    route("/promotions", promotions_page, "Promotions", ADMIN, PromotionsState.load),
    route("/support", support_inbox_page, "Support inbox", ADMIN, InboxState.load),
    route("/help", help_page, "Help and support", CUSTOMER, FRESH, HelpState.load),
    route(
        "/product/[product_id]",
        product_page,
        "Product",
        AUTHED,
        ProductDetailState.load,
    ),
    route("/shop", shop_page, "Shop", CUSTOMER, NotifyState.load, ShopState.load),
    route("/cart", cart_page, "Cart", CUSTOMER, FRESH, ShopState.load),
    route(
        "/checkout",
        checkout_page,
        "Checkout",
        CUSTOMER,
        FRESH,
        CheckoutState.prepare,
        ShopState.load,
    ),
    route(
        "/order-placed/[order_id]",
        order_placed_page,
        "Order placed",
        CUSTOMER,
        FRESH,
        OrderDetailState.load,
    ),
    route(
        "/notifications",
        notifications_page,
        "Notifications",
        AUTHED,
        FRESH,
        NotifyState.load,
    ),
    route("/my-orders", my_orders_page, "My orders", CUSTOMER, FRESH, ShopState.load),
    route(
        "/my-orders/[order_id]",
        customer_order_page,
        "Order details",
        CUSTOMER,
        FRESH,
        OrderDetailState.load,
    ),
    route(
        "/rate/[order_id]", rate_page, "Rate your order", CUSTOMER, FRESH, RateState.load
    ),
    route("/profile", profile_page, "Profile", CUSTOMER, FRESH, ProfileState.load),
)


def _backend_error(exception: Exception):
    """A slow database gets a calm one-line notice instead of a red stack-trace toast."""
    from reflex.app import default_backend_exception_handler

    from .health import DatabaseBusy

    if isinstance(exception, DatabaseBusy):
        return rx.toast.warning(str(exception), id="db-busy", duration=6000)
    logging.getLogger("quantix.errors").error(
        "unhandled error in an event handler", exc_info=exception
    )
    return default_backend_exception_handler(exception)


def api_stack(app):
    return Observability(SecurityHeaders(app))


app = rx.App(
    backend_exception_handler=_backend_error,
    api_transformer=api_stack,
    toaster=rx.toast.provider(
        position="bottom-right", theme="light", close_button=False, offset="1.25rem"
    ),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap",
        "/styles.css",
    ],
    head_components=[
        rx.el.link(rel="preconnect", href="https://images.unsplash.com"),
        rx.el.link(rel="icon", href="/favicon.svg", type="image/svg+xml"),
        rx.el.meta(name="theme-color", content=THEME_COLOR),
        rx.el.meta(
            http_equiv="Content-Security-Policy", content=content_security_policy()
        ),
        rx.script(src="/anime.min.js"),
        rx.script(src="/quantix.js"),
    ],
)
app.app_wraps[(5, "Overlay")] = lambda stateful: (
    connection_notice() if stateful else None
)
for path, page, title, on_load in ROUTES:
    app.add_page(page, route=path, title=title, on_load=on_load)
