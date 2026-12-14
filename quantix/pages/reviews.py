import reflex as rx

from ..theme import AMBER, STAR_OFF, GREEN_D, DASH_EDGE

from ..components import (
    segmented,
    MUTED,
    card,
    confirm_dialog,
    empty_state,
    pill,
    product_image,
    shell,
    skeleton_list,
)
from ..i18n import T, pn
from ..schemas import MediaView, RatingBar, ReviewView
from ..states.auth import AuthState
from ..states.reviews import ReviewsState

STAR = AMBER
UPLOAD_TYPES = {
    "image/png": [".png"],
    "image/jpeg": [".jpg", ".jpeg"],
    "image/webp": [".webp"],
    "image/gif": [".gif"],
    "video/mp4": [".mp4"],
    "video/webm": [".webm"],
    "video/quicktime": [".mov"],
}


def stars(value, size: int = 16) -> rx.Component:
    return rx.hstack(
        *[
            rx.icon(
                "star",
                size=size,
                fill=rx.cond(value >= i, STAR, "none"),
                color=rx.cond(value >= i, STAR, STAR_OFF),
            )
            for i in range(1, 6)
        ],
        spacing="1",
        align="center",
    )


def media_tile(item: MediaView, state) -> rx.Component:
    return rx.cond(
        item.kind == "video",
        rx.box(
            rx.el.video(
                src=item.url, controls=True, preload="metadata", plays_inline=True
            ),
            class_name="media-tile media-video",
        ),
        rx.box(
            rx.image(src=item.url, alt="Review photo", decoding="async"),
            class_name="media-tile",
            on_click=state.open_lightbox(item.url, item.kind),
        ),
    )


def lightbox(state) -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(T("Review media"), style={"display": "none"}),
            rx.cond(
                state.lightbox_kind == "video",
                rx.el.video(
                    src=state.lightbox_url,
                    controls=True,
                    auto_play=True,
                    class_name="lightbox-media",
                ),
                rx.image(
                    src=state.lightbox_url,
                    alt="Review photo",
                    class_name="lightbox-media",
                ),
            ),
            max_width="52rem",
        ),
        open=state.lightbox_url != "",
        on_open_change=state.close_lightbox,
    )


def helpful_button(review: ReviewView, state) -> rx.Component:
    return rx.button(
        rx.icon("thumbs-up", size=14),
        rx.text(T("Helpful"), as_="span"),
        rx.text(f"· {review.helpful_count}", as_="span"),
        size="1",
        radius="medium",
        variant=rx.cond(review.liked, "solid", "soft"),
        color_scheme="gray",
        aria_label=T("Mark as helpful"),
        on_click=state.toggle_like(review.id),
    )


def reply_block(review: ReviewView) -> rx.Component:
    return rx.cond(
        review.replied,
        rx.box(
            rx.hstack(
                rx.icon("badge-check", size=16, color=GREEN_D),
                rx.text(T("Quantix Team"), size="2", weight="medium"),
                rx.text(review.reply_when, size="1", color=MUTED),
                align="center",
                spacing="2",
            ),
            rx.text(review.reply, size="2", margin_top="0.35rem"),
            class_name="reply-block",
        ),
        rx.fragment(),
    )


def admin_reply_controls(review: ReviewView, state) -> rx.Component:
    form = rx.vstack(
        rx.text_area(
            placeholder=T("Reply as Quantix Team"),
            value=state.reply_text,
            on_change=state.set_reply_text,
            rows="3",
            width="100%",
            aria_label=T("Reply to review"),
        ),
        rx.hstack(
            rx.button(
                T("Cancel"),
                size="1",
                variant="soft",
                color_scheme="gray",
                on_click=state.cancel_reply,
            ),
            rx.button(T("Post reply"), size="1", on_click=state.save_reply),
            spacing="2",
        ),
        align="start",
        width="100%",
        margin_top="0.75rem",
    )
    buttons = rx.hstack(
        rx.button(
            rx.icon("reply", size=14),
            rx.cond(review.replied, T("Edit reply"), T("Reply")),
            size="1",
            variant="soft",
            color_scheme="gray",
            radius="medium",
            on_click=state.start_reply(review.id, review.reply),
        ),
        rx.cond(
            review.replied,
            confirm_dialog(
                rx.button(
                    rx.icon("trash-2", size=14),
                    T("Delete reply"),
                    size="1",
                    variant="soft",
                    color_scheme="red",
                    radius="medium",
                ),
                T("Delete this reply?"),
                T("The review stays, but your reply will be removed."),
                T("Delete reply"),
                state.remove_reply(review.id),
                "red",
            ),
            rx.fragment(),
        ),
        confirm_dialog(
            rx.button(
                rx.icon("shield-x", size=14),
                T("Remove review"),
                size="1",
                variant="soft",
                color_scheme="red",
                radius="medium",
            ),
            T("Remove this review?"),
            T(
                "It breaks the content policy. The review is deleted and its author is notified."
            ),
            T("Remove review"),
            state.moderate_remove(review.id),
            "red",
        ),
        spacing="2",
        align="center",
        wrap="wrap",
        margin_top="0.75rem",
        class_name="reply-actions",
    )
    return rx.cond(
        AuthState.is_admin,
        rx.cond(state.reply_target == review.id, form, buttons),
        rx.fragment(),
    )


def review_card(review: ReviewView, state, show_product: bool = False) -> rx.Component:
    product_row = (
        rx.link(
            rx.hstack(
                rx.box(
                    product_image(review.product_image, review.product_name),
                    class_name="thumb",
                ),
                rx.text(pn(review.product_name), size="2", weight="medium"),
                align="center",
                spacing="3",
            ),
            href=f"/product/{review.product_id}",
            underline="none",
            color="inherit",
        )
        if show_product
        else rx.fragment()
    )
    return rx.box(
        product_row,
        rx.hstack(
            rx.box(review.initials, class_name="avatar-dot"),
            rx.vstack(
                rx.text(review.author, weight="medium", size="2"),
                rx.hstack(
                    stars(review.rating, 14),
                    rx.text(review.created, size="1", color=MUTED),
                    align="center",
                    spacing="2",
                ),
                spacing="1",
                align="start",
            ),
            rx.spacer(),
            rx.cond(
                review.verified, pill(T("Verified purchase"), "green"), rx.fragment()
            ),
            align="center",
            spacing="3",
            wrap="wrap",
            width="100%",
            margin_top=rx.cond(show_product, "0.9rem", "0"),
        ),
        rx.text(review.body, size="2", margin_top="0.85rem", line_height="1.6"),
        rx.cond(
            review.has_media,
            rx.box(
                rx.foreach(review.media, lambda m: media_tile(m, state)),
                class_name="media-row",
            ),
            rx.fragment(),
        ),
        rx.hstack(
            helpful_button(review, state),
            rx.cond(
                review.mine,
                rx.hstack(
                    rx.text(T("Edit rating"), size="1", color=MUTED),
                    *[
                        rx.box(
                            rx.cond(
                                review.rating >= i,
                                rx.icon("star", size=16, fill=STAR, color=STAR),
                                rx.icon("star", size=16, color=STAR_OFF),
                            ),
                            class_name="star-pick",
                            role="button",
                            aria_label=f"{i} stars",
                            on_click=state.set_my_rating(review.id, i),
                        )
                        for i in range(1, 6)
                    ],
                    spacing="1",
                    align="center",
                ),
                rx.fragment(),
            ),
            rx.cond(
                review.mine,
                confirm_dialog(
                    rx.button(
                        rx.icon("trash-2", size=14),
                        T("Delete"),
                        size="1",
                        variant="ghost",
                        color_scheme="red",
                    ),
                    T("Delete your review?"),
                    T(
                        "This removes your review, photos and likes. You can write a new one afterwards."
                    ),
                    T("Delete review"),
                    state.delete_review(review.id),
                    "red",
                ),
                rx.fragment(),
            ),
            spacing="3",
            margin_top="0.9rem",
            align="center",
        ),
        reply_block(review),
        admin_reply_controls(review, state),
        class_name="card review-card",
    )


def rating_bar(bar: RatingBar) -> rx.Component:
    return rx.hstack(
        rx.text(f"{bar.stars}", size="1", min_width="0.7rem"),
        rx.icon("star", size=12, fill=STAR, color=STAR),
        rx.box(
            rx.box(class_name="bar-fill2", width=f"{bar.pct}%"), class_name="bar-track"
        ),
        rx.text(
            bar.count, size="1", color=MUTED, min_width="1.5rem", text_align="right"
        ),
        align="center",
        spacing="2",
        width="100%",
    )


def summary_card(state) -> rx.Component:
    s = state.summary
    return card(
        rx.cond(
            s.count > 0,
            rx.vstack(
                rx.hstack(
                    rx.text(s.avg_label, class_name="rating-big"),
                    rx.vstack(
                        stars(s.rounded, 18),
                        rx.text(
                            rx.cond(
                                s.count == 1,
                                T("1 review"),
                                s.count.to_string() + " " + T("reviews"),
                            ),
                            size="2",
                            color=MUTED,
                        ),
                        spacing="1",
                        align="start",
                    ),
                    align="center",
                    spacing="4",
                ),
                rx.vstack(
                    rx.foreach(s.bars, rating_bar),
                    spacing="2",
                    width="100%",
                    margin_top="0.75rem",
                ),
                align="start",
                width="100%",
            ),
            empty_state(
                "message-square",
                T("No reviews yet"),
                T("Be the first to share your experience."),
            ),
        ),
    )


def write_review(state) -> rx.Component:
    pick = rx.hstack(
        *[
            rx.icon_button(
                rx.icon(
                    "star",
                    size=26,
                    fill=rx.cond(state.draft_rating >= i, STAR, "none"),
                    color=rx.cond(state.draft_rating >= i, STAR, STAR_OFF),
                ),
                variant="ghost",
                color_scheme="gray",
                class_name="star-pick",
                aria_label=f"Rate {i} stars",
                on_click=state.set_draft_rating(i),
            )
            for i in range(1, 6)
        ],
        spacing="1",
    )
    staged = rx.foreach(
        state.staged,
        lambda item, index: rx.box(
            rx.cond(
                item.kind == "video",
                rx.el.video(src=item.url, muted=True, preload="metadata"),
                rx.image(src=item.url, alt="Selected photo"),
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
                on_click=state.remove_staged(index),
            ),
            class_name="staged-tile",
        ),
    )
    return card(
        rx.heading(T("Write a review"), size="4"),
        rx.text(
            T(
                "You received this product, so your review will show a verified purchase badge."
            ),
            size="2",
            color=MUTED,
        ),
        rx.vstack(
            pick,
            rx.text_area(
                placeholder=T("What did you like or dislike? How is the quality?"),
                value=state.draft_body,
                on_change=state.set_draft_body,
                rows="4",
                width="100%",
                aria_label=T("Review text"),
            ),
            rx.upload(
                rx.vstack(
                    rx.icon("image-plus", size=22),
                    rx.text(T("Add photos or videos"), size="2", weight="medium"),
                    rx.text(
                        T("Up to 4 files. Photos 5 MB, videos 25 MB."),
                        size="1",
                        color=MUTED,
                    ),
                    spacing="1",
                    align="center",
                ),
                id="review-media",
                accept=UPLOAD_TYPES,
                max_files=4,
                max_size=26_214_400,
                multiple=True,
                on_drop=state.handle_upload(rx.upload_files(upload_id="review-media")),
                class_name="upload-zone",
                border=f"1.5px dashed {DASH_EDGE}",
            ),
            rx.cond(
                state.staged.length() > 0,
                rx.hstack(staged, wrap="wrap", spacing="2"),
                rx.fragment(),
            ),
            rx.cond(
                state.form_error != "",
                rx.callout(
                    state.form_error,
                    icon="triangle-alert",
                    color_scheme="red",
                    width="100%",
                ),
            ),
            rx.checkbox(
                T("Post anonymously"),
                checked=state.draft_anonymous,
                on_change=state.set_draft_anonymous,
                color_scheme="green",
            ),
            rx.text(
                T(
                    "Your name shows as a masked version, like r***n. The seller still sees a verified purchase."
                ),
                size="1",
                color=MUTED,
            ),
            rx.text(
                T("By posting you agree to the"),
                " ",
                rx.link(
                    T("Content policy"), href="/content-policy", underline="always"
                ),
                ".",
                size="1",
                color=MUTED,
            ),
            rx.button(T("Submit review"), size="3", on_click=state.submit_review),
            spacing="3",
            align="stretch",
            width="100%",
            margin_top="1rem",
        ),
    )


def reviews_list(state) -> rx.Component:
    return rx.vstack(
        rx.flex(
            segmented(
                [(T("Newest"), "recent"), (T("Most helpful"), "helpful")],
                state.sort,
                state.set_sort,
            ),
            rx.spacer(),
            rx.hstack(
                rx.switch(
                    checked=state.media_only,
                    on_change=state.set_media_only,
                    aria_label=T("Only reviews with media"),
                ),
                rx.text(T("With photos or videos"), size="2"),
                align="center",
                spacing="2",
            ),
            align="center",
            wrap="wrap",
            gap="3",
            width="100%",
        ),
        rx.cond(
            state.visible_reviews.length() > 0,
            rx.vstack(
                rx.foreach(state.visible_reviews, lambda r: review_card(r, state)),
                spacing="3",
                align="stretch",
                width="100%",
                class_name="stagger",
            ),
            card(
                empty_state(
                    "message-square",
                    T("No reviews to show"),
                    T("Reviews appear here once customers share them."),
                )
            ),
        ),
        spacing="3",
        align="stretch",
        width="100%",
    )


def reviews_page() -> rx.Component:
    s = ReviewsState
    return shell(
        rx.vstack(
            rx.flex(
                segmented(
                    [(T("All reviews"), "all"), (T("Needs reply"), "needs_reply")],
                    s.filter,
                    s.set_filter,
                )
            ),
            rx.cond(
                s.visible.length() > 0,
                rx.vstack(
                    rx.foreach(
                        s.visible, lambda r: review_card(r, s, show_product=True)
                    ),
                    spacing="3",
                    align="stretch",
                    width="100%",
                    class_name="stagger",
                ),
                card(
                    empty_state(
                        "circle-check",
                        T("All caught up"),
                        T("No reviews need a reply."),
                    )
                ),
            ),
            lightbox(s),
            spacing="4",
            align="stretch",
            width="100%",
        ),
        title=T("Reviews"),
        subtitle=s.needs_reply.to_string()
        + " "
        + T("awaiting your reply. Only admins can reply."),
        admin=True,
        loaded=s.loaded,
        skeleton=skeleton_list(4),
        poll=s.tick,
    )
