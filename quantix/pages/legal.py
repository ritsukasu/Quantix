"""Public policy pages: terms, privacy and the content policy."""

import reflex as rx

from ..components import MUTED, brand
from ..i18n import T, language_picker

UPDATED = "December 13, 2026"

TERMS = (
    (
        "About this store",
        "Quantix is a demonstration store built as a school project. Prices are in Philippine pesos. Orders, payments and deliveries here are simulated: no real money moves and nothing is shipped.",
    ),
    (
        "Your account",
        "You are responsible for your username and password and for what happens under your account. Give accurate details. An administrator may suspend an account that breaks these terms or the content policy.",
    ),
    (
        "Orders",
        "An order is accepted when stock is available at checkout. Stock is reserved when you place the order and returned if the order is cancelled. Prices and stock can change at any time before you place an order.",
    ),
    (
        "Payments",
        "Payment methods shown at checkout run in demo mode. Do not enter real card or bank details anywhere in this app.",
    ),
    (
        "Reviews and messages",
        "What you post must follow the content policy. You keep ownership of your reviews and photos, and you allow Quantix to display them on the product page.",
    ),
    (
        "Changes",
        "These terms can change. The date at the top shows the latest version. Using the store after a change means you accept it.",
    ),
)

PRIVACY = (
    (
        "What we collect",
        "Your name, email address, contact number, delivery address, username and a salted hash of your password. We also keep your orders, reviews, support messages, language choice and notifications.",
    ),
    (
        "Why we collect it",
        "To sign you in, process and deliver orders, show your order history, answer your messages and keep the store safe. We do not sell your data and we do not show third-party advertising.",
    ),
    (
        "Who can see it",
        "You can see your own data. Store administrators can see customer details and orders so they can fulfil them. Your reviews show your name, or a masked name if you post anonymously.",
    ),
    (
        "Where it is kept",
        "In the store's database and file storage, which are hosted with Supabase. Sessions are stored so you stay signed in, and they end when you sign out or an administrator suspends the account.",
    ),
    (
        "Your choices",
        "You can edit your profile, delete your own reviews and ask an administrator through Help and support to correct or delete your account and data.",
    ),
    (
        "Security",
        "Passwords are hashed, sign-in attempts are rate limited, and pages are served with security headers. No system is perfectly secure, so use a password you do not use elsewhere.",
    ),
)

CONTENT = (
    (
        "Who can review",
        "Only customers who received a product can review it, once per product. Reviews show a Verified purchase mark.",
    ),
    (
        "Be honest and useful",
        "Write about your own experience with the product, its delivery and its condition. Do not post reviews for products you did not buy, in exchange for payment, or to push a competitor down.",
    ),
    (
        "Not allowed",
        "Hate speech, harassment or threats. Offensive or sexual language. Links, email addresses and phone numbers. Other people's personal details. Spam and advertising. Photos or videos you do not own, or that show other people without their consent.",
    ),
    (
        "Automatic checks",
        "Reviews and seller replies are checked when you post. If a post contains links, contact details or offensive words, it is rejected and you are told why so you can fix it.",
    ),
    (
        "Removal",
        "An administrator can remove a review that breaks these rules. The author is notified. Sellers cannot edit a customer's review. They can only reply to it, publicly.",
    ),
    (
        "Report a problem",
        "To report a review or a message, open Help and support, describe the problem and name the product. An administrator will look at it.",
    ),
)


def _section(title: str, body: str) -> rx.Component:
    return rx.vstack(
        rx.heading(T(title), size="4", weight="medium"),
        rx.text(T(body), size="3", color=MUTED, line_height="1.7"),
        spacing="1",
        align="start",
    )


def _legal_page(title: str, intro: str, items) -> rx.Component:
    return rx.box(
        rx.flex(
            rx.link(brand(), href="/", underline="none"),
            rx.spacer(),
            language_picker("1"),
            align="center",
            class_name="legal-bar",
        ),
        rx.box(
            rx.heading(T(title), size="8", weight="medium", letter_spacing="-0.04em"),
            rx.text(
                T("Last updated") + " " + UPDATED,
                size="2",
                color=MUTED,
                margin_top="0.5rem",
            ),
            rx.text(T(intro), size="3", margin_top="1.25rem", line_height="1.7"),
            rx.vstack(
                *[_section(*item) for item in items],
                spacing="5",
                align="start",
                margin_top="2rem",
            ),
            rx.flex(
                rx.link(T("Terms of service"), href="/terms", underline="none"),
                rx.link(T("Privacy policy"), href="/privacy", underline="none"),
                rx.link(T("Content policy"), href="/content-policy", underline="none"),
                rx.link(T("Back to home"), href="/", underline="none"),
                class_name="legal-links",
                wrap="wrap",
                gap="4",
            ),
            class_name="legal-body",
        ),
        class_name="legal-page",
    )


def terms_page() -> rx.Component:
    return _legal_page(
        "Terms of service",
        "By creating an account or placing an order you agree to these terms.",
        TERMS,
    )


def privacy_page() -> rx.Component:
    return _legal_page(
        "Privacy policy",
        "This explains what personal data Quantix keeps and how it is used.",
        PRIVACY,
    )


def content_policy_page() -> rx.Component:
    return _legal_page(
        "Content policy",
        "These rules apply to reviews, seller replies, photos, videos and support messages.",
        CONTENT,
    )
