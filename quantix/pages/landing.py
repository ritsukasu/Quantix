import reflex as rx

from ..catalog_seed import FEATURED, PRODUCTS
from ..components import MUTED, brand
from ..i18n import T, language_picker, pn
from ..states.auth import AuthState

SECTIONS = (
    (
        "Stock",
        "Know exactly what you have, without counting.",
        (
            "Live count for every product",
            "Low, out and over-stock tags",
            "Quick stock adjustments",
            "Per-item thresholds",
        ),
    ),
    (
        "Sell",
        "A storefront and order desk that share one truth.",
        (
            "Cart with live totals",
            "Oversell-proof checkout",
            "Fulfil or cancel in one click",
            "Live new-order alerts",
        ),
    ),
    (
        "Buy",
        "Restock before the shelf runs empty.",
        (
            "Supplier lead times",
            "Suggested reorder quantities",
            "Purchase orders",
            "Receive straight into stock",
        ),
    ),
)

FAQ = (
    (
        "What is Quantix?",
        "Quantix is an inventory and order system written in Python with Reflex. Stock, sales and purchasing run on one live Supabase Postgres database.",
    ),
    (
        "How does the live sync work?",
        "Checkout writes to the database immediately. Open admin and shop screens refresh every few seconds, and admins are told about new orders.",
    ),
    (
        "Can customers oversell stock?",
        "No. Stock is re-checked inside the checkout transaction, so an order that exceeds what is left is rejected.",
    ),
    (
        "Where is my data stored?",
        "In your Supabase Postgres project. Passwords are hashed, row-level security keeps the public API out, and only the app server can read the tables.",
    ),
)


def lines(*rows: tuple[str, bool]) -> list[rx.Component]:
    """Headline lines, one animated block each, so every language fits the same layout."""
    return [
        rx.el.span(
            rx.el.span(
                rx.el.span(
                    T(text), class_name=f"w-in d{index}" + (" g" if green else "")
                ),
                class_name="w",
            ),
            class_name="line",
        )
        for index, (text, green) in enumerate(rows)
    ]


def cta_link(
    label: str, href, light: bool = False, small: bool = False
) -> rx.Component:
    cls = "btn-light" if light else ("btn-ink sm" if small else "btn-ink")
    return rx.link(
        rx.box(
            label,
            rx.icon("arrow-up-right", size=18, class_name="arrow"),
            class_name=cls,
        ),
        href=href,
        underline="none",
        class_name="cta-link",
    )


def nav() -> rx.Component:
    return rx.box(
        rx.box(
            rx.link(brand(), href="/", underline="none"),
            rx.spacer(),
            rx.desktop_only(
                rx.hstack(
                    rx.link(T("l_features"), href="#features", underline="none"),
                    rx.link(T("l_products"), href="#products", underline="none"),
                    rx.link(T("l_faq"), href="#faq", underline="none"),
                    spacing="5",
                    class_name="nav-links",
                )
            ),
            rx.spacer(),
            language_picker("1"),
            cta_link(
                rx.cond(AuthState.is_authenticated, T("open_app"), T("sign_in")),
                AuthState.home_path,
                small=True,
            ),
            class_name="nav-pill",
        ),
        class_name="nav-wrap",
    )


def hd(url: str) -> str:
    """Requests the largest rendition each store offers so slides stay sharp."""
    for old, new in (
        ("width=700", "width=1400"),
        ("width=533", "width=1200"),
        ("_600x", "_1500x"),
        ("_2000x", "_2000x"),
        ("wid=640", "wid=1400"),
        ("w_544,h_466,ar_7:6", "w_1200,h_1200,ar_1:1"),
        ("w=1200&h=600", "w=1600&h=1600"),
    ):
        url = url.replace(old, new)
    return url


def marquee() -> rx.Component:
    cards = [
        rx.box(
            rx.image(
                src=hd(p.image), alt=p.name, loading="eager", class_name="media-img"
            ),
            class_name="m-card",
        )
        for p in PRODUCTS[:18]
    ]
    return rx.box(
        rx.box(*cards, *cards, class_name="marquee-track"), class_name="marquee fade-up"
    )


def hero() -> rx.Component:
    return rx.box(
        rx.el.h1(
            *lines(
                ("One system.", False),
                ("Clear stock.", False),
                ("Complete control.", False),
            )
        ),
        rx.el.p(
            T(
                "Quantix brings stock, sales and purchasing into one live workspace, so what you see is always what you have."
            ),
            class_name="hero-sub fade-up",
        ),
        rx.el.p(
            T("Now stocking"),
            " ",
            rx.el.span(
                "gaming mice",
                class_name="typed",
                custom_attrs={
                    "data-typed": "gaming mice|mechanical keyboards|headphones|portable speakers"
                },
            ),
            class_name="hero-typed fade-up",
        ),
        rx.hstack(
            cta_link(T("Open Quantix"), "/login"),
            rx.link(
                T("See how it works"),
                href="#features",
                class_name="link-quiet tap-link",
                underline="none",
            ),
            spacing="5",
            justify="center",
            align="center",
            margin_top="2rem",
            wrap="wrap",
            class_name="fade-up",
        ),
        marquee(),
        class_name="hero",
    )


def stat(value: int, suffix: str, label: str, delay: str) -> rx.Component:
    return rx.vstack(
        rx.el.div(
            "0",
            class_name="stat-num",
            custom_attrs={"data-count": str(value), "data-suffix": suffix},
        ),
        rx.text(label, color=MUTED, size="3"),
        spacing="2",
        align="start",
        class_name=f"reveal {delay}",
    )


def promise(title: str, text: str, delay: str) -> rx.Component:
    return rx.vstack(
        rx.heading(T(title), size="5", letter_spacing="-0.03em"),
        rx.text(T(text), color=MUTED, size="3"),
        spacing="2",
        align="start",
        class_name=f"promise reveal {delay}",
    )


def stats() -> rx.Component:
    return rx.box(
        rx.grid(
            promise(
                "Pay when it arrives",
                "Cash on delivery, or GCash, Maya, card and bank transfer.",
                "",
            ),
            promise(
                "Free vouchers",
                "Pick one at checkout. Every customer can use them.",
                "d1",
            ),
            promise(
                "Cancel before it ships",
                "Track each parcel from your phone, from 1 to 3 days away.",
                "d2",
            ),
            columns=rx.breakpoints(initial="1", md="3"),
            spacing="7",
            class_name="section",
        ),
        class_name="stats",
    )


def feature_column(title: str, text: str, items: tuple, delay: str) -> rx.Component:
    return rx.box(
        rx.heading(T(title), size="8", letter_spacing="-0.05em"),
        rx.text(T(text), color=MUTED, margin_y="1rem", size="3"),
        rx.el.ul(*[rx.el.li(T(i)) for i in items], style={"padding": 0, "margin": 0}),
        class_name=f"col-card reveal {delay}",
    )


def features() -> rx.Component:
    return rx.box(
        rx.el.h2(
            T("Everything a stockroom needs. Nothing it doesn't."),
            class_name="big reveal-words",
            style={"maxWidth": "46rem", "margin": "1rem 0 3.5rem"},
        ),
        rx.grid(
            *[feature_column(*s, d) for s, d in zip(SECTIONS, ("", "d1", "d2"))],
            columns=rx.breakpoints(initial="1", md="3"),
            spacing="7",
        ),
        id="features",
        class_name="section",
    )


def product_tile(sku: str, delay: str) -> rx.Component:
    p = next(item for item in PRODUCTS if item.sku == sku)
    return rx.link(
        rx.box(
            rx.box(
                rx.image(
                    src=hd(p.image), alt=p.name, loading="eager", class_name="media-img"
                ),
                class_name="work-stage",
            ),
            rx.box(
                rx.vstack(
                    rx.text(p.brand, size="1", color=MUTED),
                    rx.text(pn(p.name), weight="medium", class_name="clamp-2"),
                    rx.text(f"₱{p.price:,.2f}", size="2", weight="bold"),
                    spacing="1",
                    align="start",
                ),
                rx.icon("arrow-up-right", size=20),
                class_name="work-meta",
            ),
            class_name=f"work-card reveal {delay}",
        ),
        href="/login",
        underline="none",
        color="inherit",
    )


def products() -> rx.Component:
    return rx.box(
        rx.flex(
            rx.el.h2(T("Featured stock"), class_name="big reveal-words"),
            rx.spacer(),
            cta_link(T("Browse the shop"), "/login"),
            align="end",
            wrap="wrap",
            gap="4",
            margin_bottom="3rem",
            class_name="section-head",
        ),
        rx.grid(
            *[product_tile(sku, d) for sku, d in zip(FEATURED, ("", "d1", "", "d1"))],
            columns=rx.breakpoints(initial="1", sm="2"),
            spacing="5",
            class_name="work-grid",
        ),
        id="products",
        class_name="section",
    )


def faq() -> rx.Component:
    return rx.box(
        rx.el.h2(
            T("Questions, answered."),
            class_name="big reveal-words",
            style={"marginBottom": "2.5rem"},
        ),
        rx.accordion.root(
            *[
                rx.accordion.item(header=T(q), content=rx.text(T(a), color=MUTED))
                for q, a in FAQ
            ],
            type="single",
            collapsible=True,
            variant="ghost",
            width="100%",
            class_name="faq reveal",
        ),
        id="faq",
        class_name="section",
        style={"maxWidth": "52rem"},
    )


def cta() -> rx.Component:
    return rx.box(
        rx.el.h2(
            T("Your stock is better than it looks."),
            class_name="big reveal-words",
            style={"maxWidth": "40rem", "margin": "0 auto"},
        ),
        rx.el.p(
            T("Sign in with the demo accounts and explore both roles in a minute."),
            style={"opacity": 0.65, "margin": "1.25rem 0 2rem"},
        ),
        cta_link(T("Open Quantix"), "/login", light=True),
        class_name="cta reveal",
    )


def footer() -> rx.Component:
    return rx.flex(
        brand(),
        rx.spacer(),
        rx.hstack(
            rx.link(
                T("Terms of service"),
                href="/terms",
                underline="none",
                class_name="foot-link",
                size="2",
                color=MUTED,
            ),
            rx.link(
                T("Privacy policy"),
                href="/privacy",
                underline="none",
                class_name="foot-link",
                size="2",
                color=MUTED,
            ),
            rx.link(
                T("Content policy"),
                href="/content-policy",
                underline="none",
                class_name="foot-link",
                size="2",
                color=MUTED,
            ),
            spacing="4",
            wrap="wrap",
        ),
        rx.text(T("© 2026 Quantix. Built with Reflex."), size="2", color=MUTED),
        class_name="footer",
        align="center",
        wrap="wrap",
        gap="3",
    )


def landing_page() -> rx.Component:
    return rx.box(
        rx.box(rx.image(src="/logo-inverse.svg", alt="Quantix"), id="qx-loader"),
        nav(),
        hero(),
        stats(),
        features(),
        products(),
        faq(),
        cta(),
        footer(),
        class_name="landing",
    )
