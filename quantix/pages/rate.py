import reflex as rx

from ..theme import STAR_OFF, DASH_EDGE

from ..components import MUTED, card, empty_state, product_image, shell, skeleton_list
from ..i18n import T, pn
from ..react_libs import motion, sortable_strip, zoom_box
from ..schemas import RateItem
from ..states.rate import RateState as S
from .reviews import STAR, UPLOAD_TYPES

LABELS = ((1, "Poor"), (2, "Fair"), (3, "Average"), (4, "Good"), (5, "Amazing"))


def _stars(item: RateItem, index) -> rx.Component:
    return rx.hstack(
        *[
            rx.icon_button(
                rx.icon(
                    "star",
                    size=30,
                    fill=rx.cond(item.rating >= i, STAR, "none"),
                    color=rx.cond(item.rating >= i, STAR, STAR_OFF),
                ),
                variant="ghost",
                color_scheme="gray",
                class_name="star-pick",
                aria_label=f"Rate {i} stars",
                on_click=S.set_rating(index, i),
            )
            for i in range(1, 6)
        ],
        rx.text(
            rx.match(
                item.rating, *[(n, T(label)) for n, label in LABELS], T("Tap a star")
            ),
            size="2",
            weight="medium",
            class_name=rx.cond(item.rating > 0, "rate-word on", "rate-word"),
        ),
        align="center",
        spacing="1",
        wrap="wrap",
    )


def _media(item: RateItem, index) -> rx.Component:
    return rx.cond(
        item.media.length() > 0,
        rx.vstack(
            sortable_strip(
                rx.foreach(
                    item.media,
                    lambda m, pos: rx.box(
                        zoom_box(
                            rx.cond(
                                m.kind == "video",
                                rx.el.video(src=m.url, muted=True, preload="metadata"),
                                rx.image(
                                    src=m.url, alt=T("Selected photo"), draggable=False
                                ),
                            ),
                        ),
                        rx.icon_button(
                            rx.icon("x", size=12),
                            size="1",
                            radius="medium",
                            variant="solid",
                            color_scheme="gray",
                            high_contrast=True,
                            class_name="staged-x",
                            aria_label=T("Remove file"),
                            on_click=S.remove_media(index, pos),
                        ),
                        class_name="staged-tile",
                    ),
                ),
                items=S.sources[index],
                on_reorder=lambda order: S.reorder_media(index, order),
                class_name="staged-strip",
            ),
            rx.text(
                T("Drag to reorder. The first photo is the cover."),
                size="1",
                color=MUTED,
            ),
            spacing="2",
            align="start",
        ),
    )


def _upload() -> rx.Component:
    return rx.upload(
        rx.hstack(
            rx.icon("camera", size=20),
            rx.vstack(
                rx.text(T("Add photos or videos"), size="2", weight="medium"),
                rx.text(
                    T("Up to 4 files. Photos 5 MB, videos 25 MB."),
                    size="1",
                    color=MUTED,
                ),
                spacing="0",
                align="start",
            ),
            align="center",
            spacing="3",
            justify="center",
        ),
        id="rate-media",
        accept=UPLOAD_TYPES,
        max_files=4,
        max_size=26_214_400,
        multiple=True,
        on_drop=S.handle_upload(rx.upload_files(upload_id="rate-media")),
        class_name="upload-zone rate-upload",
        border=f"1.5px dashed {DASH_EDGE}",
        padding="0.9rem 1rem",
    )


def _item(item: RateItem, index) -> rx.Component:
    return motion(
        card(
            rx.hstack(
                rx.box(
                    product_image(item.image_url, item.name),
                    class_name="thumb order-thumb",
                ),
                rx.text(pn(item.name), size="2", weight="medium", class_name="clamp-2"),
                align="center",
                spacing="3",
                width="100%",
            ),
            rx.hstack(
                rx.text(
                    T("Product quality"),
                    size="2",
                    weight="medium",
                    class_name="rate-label",
                ),
                _stars(item, index),
                align="center",
                gap="3",
                wrap="wrap",
            ),
            rx.text_area(
                placeholder=T(
                    "Share more thoughts on the product to help other buyers."
                ),
                value=item.body,
                on_change=lambda value: S.set_body(index, value),
                on_focus=S.set_active(index),
                rows="4",
                width="100%",
                max_length=1000,
                aria_label=T("Review text"),
            ),
            rx.cond(
                S.active == index,
                _upload(),
                rx.button(
                    rx.icon("camera", size=16),
                    T("Add photos or videos"),
                    variant="outline",
                    color_scheme="gray",
                    size="2",
                    on_click=S.set_active(index),
                    class_name="rate-add",
                ),
            ),
            _media(item, index),
            class_name="card rate-card",
        ),
        delay=index * 0.06,
    )


def _body() -> rx.Component:
    return rx.cond(
        S.found,
        rx.vstack(
            rx.hstack(
                rx.icon("package-check", size=18),
                rx.text(T("Order") + " " + S.code, size="2", color=MUTED),
                align="center",
                spacing="2",
            ),
            rx.foreach(S.items, _item),
            card(
                rx.hstack(
                    rx.vstack(
                        rx.text(T("Post anonymously"), size="2", weight="medium"),
                        rx.text(
                            T(
                                "Your name shows as a masked version, like r***n. The seller still sees a verified purchase."
                            ),
                            size="1",
                            color=MUTED,
                        ),
                        spacing="0",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.switch(
                        checked=S.anonymous,
                        on_change=S.set_anonymous,
                        color_scheme="green",
                        aria_label=T("Post anonymously"),
                    ),
                    align="center",
                    width="100%",
                    gap="3",
                ),
            ),
            rx.cond(
                S.error != "",
                rx.callout(
                    S.error, icon="triangle-alert", color_scheme="red", width="100%"
                ),
            ),
            rx.hstack(
                rx.link(
                    rx.button(
                        T("Cancel"), variant="soft", color_scheme="gray", size="3"
                    ),
                    href="/my-orders",
                ),
                rx.button(
                    rx.icon("send", size=16),
                    T("Submit review"),
                    size="3",
                    on_click=S.submit,
                ),
                justify="end",
                width="100%",
                spacing="3",
            ),
            spacing="4",
            align="stretch",
            width="100%",
        ),
        empty_state(
            "package-x",
            T("Nothing to rate"),
            T("You can rate an order after you have received it."),
        ),
    )


def rate_page() -> rx.Component:
    return shell(
        rx.box(_body(), class_name="rate-wrap"),
        title=T("Rate your order"),
        subtitle=T("Tell other shoppers what you think. Photos help a lot."),
        narrow=True,
        loaded=S.loaded,
        skeleton=skeleton_list(3),
    )
