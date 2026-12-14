import reflex as rx

from ..theme import AMBER_D, GREEN_D

from ..components import (
    MUTED,
    card,
    empty_state,
    pill,
    product_image,
    qty_stepper,
    shell,
    skeleton_list,
    stock_badge,
)
from ..i18n import T, pn
from ..states.auth import AuthState
from ..states.reviews import ProductDetailState
from .reviews import lightbox, reviews_list, stars, summary_card, write_review


def _crumbs() -> rx.Component:
    p = ProductDetailState.product
    home = rx.cond(AuthState.is_admin, "/inventory", "/shop")
    return rx.hstack(
        rx.link(T("p_home"), href=home, size="2", color=MUTED, underline="none"),
        rx.icon("chevron-right", size=14, color=MUTED),
        rx.text(p.category, size="2", color=MUTED),
        rx.icon("chevron-right", size=14, color=MUTED),
        rx.text(pn(p.name), size="2", class_name="clamp-1", min_width="0"),
        align="center",
        spacing="2",
        wrap="nowrap",
        min_width="0",
    )


def _price_block() -> rx.Component:
    p = ProductDetailState.product
    return rx.vstack(
        rx.hstack(
            rx.heading(p.price_label, size="8", letter_spacing="-0.04em"),
            rx.cond(
                p.compare_label != "",
                rx.hstack(
                    rx.text(
                        p.compare_label, color=MUTED, text_decoration="line-through"
                    ),
                    pill(p.discount_label, "red"),
                    align="center",
                    spacing="2",
                ),
                rx.fragment(),
            ),
            align="end",
            spacing="3",
            wrap="wrap",
        ),
        rx.hstack(
            rx.icon("coins", size=15, color=AMBER_D),
            rx.text(
                T("Earn")
                + " "
                + p.points.to_string()
                + " "
                + T("points with this purchase"),
                size="2",
                color=MUTED,
            ),
            align="center",
            spacing="2",
        ),
        spacing="2",
        align="start",
    )


def _description() -> rx.Component:
    s = ProductDetailState
    p = s.product
    return rx.vstack(
        rx.cond(
            s.desc_open,
            rx.vstack(
                rx.foreach(
                    s.description_lines,
                    lambda line: rx.cond(
                        line.startswith("•"),
                        rx.hstack(
                            rx.icon(
                                "check",
                                size=15,
                                color=GREEN_D,
                                flex_shrink="0",
                                margin_top="3px",
                            ),
                            rx.text(line.replace("• ", "").replace("•", ""), size="2"),
                            align="start",
                            spacing="2",
                        ),
                        rx.text(line, size="2"),
                    ),
                ),
                spacing="2",
                align="start",
            ),
            rx.text(p.short_description, size="2", color=MUTED),
        ),
        rx.button(
            rx.cond(s.desc_open, T("p_less"), T("p_more")),
            rx.icon(rx.cond(s.desc_open, "chevron-up", "chevron-down"), size=15),
            variant="ghost",
            color_scheme="gray",
            size="2",
            on_click=s.toggle_description,
        ),
        spacing="2",
        align="start",
        width="100%",
    )


def _assurance(icon: str, title, text) -> rx.Component:
    return rx.hstack(
        rx.icon(icon, size=18),
        rx.vstack(
            rx.text(title, size="2", weight="medium"),
            rx.text(text, size="1", color=MUTED),
            spacing="0",
            align="start",
        ),
        align="center",
        spacing="3",
    )


def _buy_box() -> rx.Component:
    s = ProductDetailState
    p = s.product
    return rx.cond(
        AuthState.is_customer,
        rx.vstack(
            rx.hstack(
                rx.text(T("p_qty"), size="2", weight="medium"),
                qty_stepper(s.qty, s.change_qty(-1), s.change_qty(1)),
                rx.text(
                    p.stock.to_string() + " " + T("available"),
                    size="1",
                    class_name="stock-note",
                ),
                align="center",
                spacing="3",
            ),
            rx.button(
                rx.icon("shopping-cart", size=18),
                T("p_add"),
                size="3",
                radius="medium",
                disabled=p.stock <= 0,
                on_click=s.add_to_cart,
                class_name="cta-add",
            ),
            rx.vstack(
                _assurance("truck", T("perk1_t"), T("perk1_s")),
                _assurance("banknote", T("perk2_t"), T("perk2_s")),
                _assurance("shield-check", T("perk3_t"), T("perk3_s")),
                spacing="3",
                align="start",
                class_name="assurances",
            ),
            spacing="4",
            align="start",
        ),
        rx.link(
            rx.button(
                rx.icon("pencil", size=16),
                T("Manage in inventory"),
                size="3",
                radius="medium",
                variant="soft",
                color_scheme="gray",
            ),
            href="/inventory",
        ),
    )


def info_panel() -> rx.Component:
    s = ProductDetailState
    p = s.product
    return rx.vstack(
        rx.hstack(
            pill(T("p_ship"), "green"),
            stock_badge(p.status, admin=False),
            spacing="2",
        ),
        rx.heading(
            pn(p.name),
            size="7",
            letter_spacing="-0.04em",
            line_height="1.1",
            class_name="pdp-title",
        ),
        rx.hstack(
            rx.cond(
                p.brand != "",
                rx.hstack(
                    rx.text(T("Brand:"), size="2", color=MUTED),
                    rx.text(p.brand, size="2", weight="medium"),
                    spacing="1",
                ),
                rx.fragment(),
            ),
            rx.text("SKU: " + p.sku, size="2", color=MUTED),
            rx.cond(
                s.summary.count > 0,
                rx.hstack(
                    stars(s.summary.rounded, 15),
                    rx.link(
                        s.summary.avg_label
                        + " · "
                        + s.summary.count.to_string()
                        + " "
                        + T("reviews"),
                        href="#reviews",
                        color=MUTED,
                        size="2",
                    ),
                    align="center",
                    spacing="2",
                ),
                rx.text(T("p_none"), size="2", color=MUTED),
            ),
            spacing="4",
            wrap="wrap",
            align="center",
        ),
        _description(),
        _price_block(),
        _buy_box(),
        spacing="4",
        align="start",
        width="100%",
    )


def related_card(p) -> rx.Component:
    return rx.link(
        rx.box(
            rx.box(product_image(p.image_url, p.name), class_name="rel-media"),
            rx.vstack(
                rx.hstack(
                    rx.text(p.price_label, weight="bold", size="2"),
                    rx.cond(
                        p.compare_label != "",
                        rx.text(
                            p.compare_label,
                            size="1",
                            color=MUTED,
                            text_decoration="line-through",
                        ),
                        rx.fragment(),
                    ),
                    align="center",
                    spacing="2",
                ),
                rx.text(pn(p.name), size="2", class_name="clamp-2"),
                spacing="1",
                align="start",
                padding="0.6rem 0.2rem 0.2rem",
            ),
            class_name="card rel-card hover-lift",
        ),
        href=f"/product/{p.id}",
        underline="none",
        color="inherit",
        class_name="rel-link",
    )


def related_section() -> rx.Component:
    s = ProductDetailState
    return rx.cond(
        s.related.length() > 0,
        rx.box(
            rx.heading(
                T("p_also"), size="6", letter_spacing="-0.04em", margin_bottom="1rem"
            ),
            rx.box(rx.foreach(s.related, related_card), class_name="rel-row"),
            margin_top="3rem",
            width="100%",
        ),
        rx.fragment(),
    )


def review_section() -> rx.Component:
    s = ProductDetailState
    return rx.box(
        rx.heading(
            T("p_reviews"), size="6", letter_spacing="-0.04em", margin_bottom="1rem"
        ),
        rx.grid(
            rx.vstack(summary_card(s), align="stretch", spacing="4", width="100%"),
            rx.vstack(
                rx.cond(
                    s.eligible,
                    write_review(s),
                    rx.cond(
                        AuthState.is_customer,
                        card(
                            rx.hstack(
                                rx.icon("info", size=18),
                                rx.text(
                                    rx.cond(
                                        s.has_reviewed,
                                        T("Thanks for reviewing this product."),
                                        T(
                                            "Only customers who received this product can review it."
                                        ),
                                    ),
                                    size="2",
                                ),
                                align="center",
                                spacing="3",
                            )
                        ),
                        rx.fragment(),
                    ),
                ),
                reviews_list(s),
                spacing="4",
                align="stretch",
                width="100%",
            ),
            columns=rx.breakpoints(initial="1", lg="1fr 2fr"),
            spacing="5",
            width="100%",
        ),
        id="reviews",
        margin_top="3rem",
        width="100%",
    )


def gallery() -> rx.Component:
    s = ProductDetailState
    many = s.product.images.length() > 1
    return rx.vstack(
        rx.box(
            rx.box(
                product_image(s.current_photo, s.product.name),
                class_name="zoom-inner",
                key=s.current_photo,
            ),
            rx.cond(
                many,
                rx.fragment(
                    rx.icon_button(
                        rx.icon("chevron-left", size=18),
                        variant="soft",
                        color_scheme="gray",
                        radius="medium",
                        aria_label=T("Previous photo"),
                        on_click=s.step_photo(-1),
                        class_name="gal-arrow gal-prev",
                    ),
                    rx.icon_button(
                        rx.icon("chevron-right", size=18),
                        variant="soft",
                        color_scheme="gray",
                        radius="medium",
                        aria_label=T("Next photo"),
                        on_click=s.step_photo(1),
                        class_name="gal-arrow gal-next",
                    ),
                    rx.box(s.photo_label, class_name="gal-count"),
                ),
            ),
            class_name="product-hero zoom-stage",
        ),
        rx.cond(
            many,
            rx.box(
                rx.foreach(
                    s.product.images,
                    lambda url, i: rx.box(
                        product_image(url, s.product.name),
                        class_name=rx.cond(
                            s.photo == i, "gal-thumb active", "gal-thumb"
                        ),
                        on_click=s.set_photo(i),
                        role="button",
                        aria_label=T("Show photo"),
                    ),
                ),
                class_name="gal-strip",
            ),
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def product_page() -> rx.Component:
    s = ProductDetailState
    return shell(
        rx.cond(
            s.found,
            rx.vstack(
                _crumbs(),
                rx.grid(
                    gallery(),
                    info_panel(),
                    columns=rx.breakpoints(initial="1", sm="1fr 1fr"),
                    spacing="6",
                    width="100%",
                    align_items="start",
                ),
                related_section(),
                review_section(),
                lightbox(s),
                spacing="4",
                align="stretch",
                width="100%",
            ),
            card(
                empty_state(
                    "package-x",
                    T("Product not found"),
                    T("It may have been removed from the catalog."),
                )
            ),
        ),
        title="",
        subtitle="",
        admin=None,
        loaded=s.loaded,
        skeleton=skeleton_list(3),
        poll=s.tick,
    )
