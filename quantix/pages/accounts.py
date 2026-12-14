import reflex as rx

from ..theme import WHITE

from ..components import MUTED, brand, shell
from ..i18n import T
from ..states.accounts import AccountState
from .auth import hero, leave_trigger
from .widgets import password_input


def _feedback() -> rx.Component:
    s = AccountState
    return rx.vstack(
        rx.cond(
            s.problem != "",
            rx.callout(
                s.problem, icon="triangle-alert", color_scheme="red", width="100%"
            ),
        ),
        rx.cond(
            s.notice != "",
            rx.callout(s.notice, icon="mail-check", color_scheme="green", width="100%"),
        ),
        rx.cond(
            s.demo_code != "",
            rx.box(
                rx.text(
                    "Demo mode: no mail server is set up, so your code is shown here.",
                    size="1",
                    color=MUTED,
                ),
                rx.heading(
                    s.demo_code,
                    size="7",
                    letter_spacing="0.3em",
                    class_name="demo-code",
                ),
                class_name="demo-code-box",
            ),
        ),
        spacing="3",
        width="100%",
    )


def _code_input() -> rx.Component:
    return rx.input(
        name="code",
        placeholder="6-digit code",
        size="3",
        width="100%",
        required=True,
        max_length=6,
        input_mode="numeric",
        auto_complete="one-time-code",
        class_name="code-input",
    )


def verify_page() -> rx.Component:
    s = AccountState
    return shell(
        rx.box(
            rx.vstack(
                rx.heading(T("Verify your email"), size="6", letter_spacing="-0.04em"),
                rx.text(
                    T(
                        "Optional. A verified email lets you recover your account if you forget your password. Codes work for 15 minutes."
                    ),
                    color=MUTED,
                    size="2",
                ),
                rx.button(
                    rx.icon("mail", size=16),
                    T("Send me a code"),
                    on_click=s.send_verify,
                    variant="soft",
                    color_scheme="gray",
                    type="button",
                ),
                rx.form(
                    rx.vstack(
                        _code_input(),
                        rx.button(
                            T("Verify email"), size="3", width="100%", type="submit"
                        ),
                        spacing="3",
                    ),
                    on_submit=s.confirm_verify,
                    width="100%",
                ),
                _feedback(),
                spacing="4",
                align="start",
                width="100%",
            ),
            class_name="card narrow-card",
        ),
        title=T("Email verification"),
        subtitle="",
        admin=False,
    )


def _step_one() -> rx.Component:
    return rx.form(
        rx.vstack(
            rx.text(
                T(
                    "Enter your username or the email on your account. We will send a six-digit code."
                ),
                color=MUTED,
                size="2",
            ),
            rx.input(
                name="identifier",
                placeholder=T("Username or email"),
                size="3",
                width="100%",
                required=True,
            ),
            rx.button(T("Send code"), size="3", width="100%", type="submit"),
            spacing="3",
            align="start",
            width="100%",
        ),
        on_submit=AccountState.request_reset,
        width="100%",
    )


def _step_two() -> rx.Component:
    return rx.form(
        rx.vstack(
            _code_input(),
            password_input("new", T("New password (8+ characters)")),
            password_input("confirm", T("Repeat new password")),
            rx.button(T("Change password"), size="3", width="100%", type="submit"),
            rx.button(
                T("Use a different account"),
                variant="ghost",
                color_scheme="gray",
                type="button",
                on_click=AccountState.back_to_step_one,
            ),
            spacing="3",
            align="stretch",
            width="100%",
        ),
        on_submit=AccountState.finish_reset,
        width="100%",
    )


def forgot_page() -> rx.Component:
    s = AccountState
    return rx.grid(
        rx.desktop_only(hero()),
        rx.flex(
            rx.vstack(
                rx.mobile_and_tablet(leave_trigger(brand())),
                rx.link(
                    rx.hstack(
                        rx.icon("arrow-left", size=16),
                        rx.text(T("Back to sign in"), size="2", color=MUTED),
                        align="center",
                        spacing="2",
                    ),
                    href="/login",
                    underline="none",
                ),
                rx.heading(
                    T("Reset your password"), size="8", letter_spacing="-0.045em"
                ),
                rx.cond(s.step == 1, _step_one(), _step_two()),
                _feedback(),
                class_name="auth-form",
                width="100%",
                max_width="32rem",
                spacing="4",
                align="start",
            ),
            justify="center",
            align="start",
            class_name="auth-pane",
            padding="2.5rem 2rem",
            min_height="100vh",
            background=WHITE,
        ),
        columns="1",
        class_name="auth-split",
    )
