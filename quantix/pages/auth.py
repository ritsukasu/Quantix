import reflex as rx

from ..theme import WHITE

from ..catalog_seed import PRODUCTS
from ..components import MUTED, brand, segmented
from ..i18n import T, language_picker
from ..states.auth import AuthState
from .widgets import password_input


def _note(name: str) -> rx.Component:
    return rx.cond(
        AuthState.missing[name] != "",
        rx.hstack(
            rx.icon("circle-alert", size=14),
            rx.text(AuthState.missing[name], size="1"),
            class_name="field-note",
            align="center",
            spacing="1",
        ),
    )


def _input(name: str, placeholder: str, **props) -> rx.Component:
    return rx.vstack(
        rx.input(
            name=name,
            placeholder=placeholder,
            size="3",
            width="100%",
            on_change=AuthState.clear_field(name),
            class_name=rx.cond(AuthState.missing[name] != "", "field-bad", ""),
            **props,
        ),
        _note(name),
        spacing="1",
        width="100%",
        align="stretch",
    )


def _secret(name: str, placeholder: str, **props) -> rx.Component:
    return rx.vstack(
        password_input(
            name,
            placeholder,
            required=False,
            on_change=AuthState.clear_field(name),
            class_name=rx.cond(AuthState.missing[name] != "", "field-bad", ""),
            **props,
        ),
        _note(name),
        spacing="1",
        width="100%",
        align="stretch",
    )


def _error() -> rx.Component:
    return rx.cond(
        AuthState.error != "",
        rx.callout(
            AuthState.error, icon="triangle-alert", color_scheme="red", width="100%"
        ),
    )


def _login_form() -> rx.Component:
    return rx.form(
        rx.vstack(
            _label(T("Username")),
            _input("username", T("Username or email"), auto_complete="username"),
            _label(T("Password")),
            _secret(
                "password", T("Enter your password"), auto_complete="current-password"
            ),
            _error(),
            rx.button(T("sign_in"), size="3", width="100%", type="submit"),
            rx.link(
                T("Forgot your password?"),
                href="/forgot-password",
                size="2",
                color=MUTED,
                class_name="tap-link",
            ),
            spacing="3",
        ),
        on_submit=AuthState.login,
        no_validate=True,
        width="100%",
    )


def _label(text: str) -> rx.Component:
    return rx.text(text, size="2", weight="medium", margin_bottom="-0.4rem")


def _section(title: str) -> rx.Component:
    return rx.text(
        title, size="1", weight="medium", class_name="lbl", margin_top="0.5rem"
    )


def _register_form() -> rx.Component:
    return rx.form(
        rx.vstack(
            _section(T("Personal details")),
            _input("full_name", T("Full name")),
            rx.grid(
                _input("email", T("Email address"), type="email"),
                _input("phone", T("Contact number"), input_mode="tel", max_length=13),
                columns=rx.breakpoints(initial="1", sm="2"),
                spacing="3",
                width="100%",
            ),
            _section(T("Delivery address")),
            _input("address", T("Street address, Barangay")),
            rx.grid(
                _input("city", T("City / municipality")),
                _input("province", T("Province")),
                _input(
                    "postal_code", T("Postal code"), max_length=4, input_mode="numeric"
                ),
                columns=rx.breakpoints(initial="1", sm="3"),
                spacing="3",
                width="100%",
            ),
            _section(T("Account")),
            _label(T("Username")),
            _input(
                "new_username",
                T("Pick a username (letters, numbers, . or _)"),
                auto_complete="off",
                max_length=30,
            ),
            _label(T("Password")),
            _secret(
                "new_password",
                T("Password (8+ characters)"),
                auto_complete="new-password",
            ),
            _error(),
            rx.text(
                T("By creating an account you agree to the"),
                " ",
                rx.link(T("Terms of service"), href="/terms", underline="always"),
                " ",
                T("and"),
                " ",
                rx.link(T("Privacy policy"), href="/privacy", underline="always"),
                ".",
                size="1",
                color=MUTED,
            ),
            rx.button(T("create_account"), size="3", width="100%", type="submit"),
            spacing="3",
            align="stretch",
        ),
        on_submit=AuthState.register,
        no_validate=True,
        width="100%",
    )


HD_SIZES = (
    ("sony.com.ph/image", "wid=640", "wid=1400"),
    ("keychron.ph/cdn", "width=700", "width=1600"),
    ("resource.logitech.com", "w_544,h_466", "w_1200,h_1029"),
)


def _hd(url: str) -> str:
    """Asks the image host for a larger rendition so the big tiles stay sharp."""
    for host, small, large in HD_SIZES:
        if host in url:
            return url.replace(small, large)
    return url


def _tiles() -> rx.Component:
    picks = [PRODUCTS[i] for i in (11, 0, 5, 13, 2, 17)]
    return rx.box(
        *[
            rx.box(
                rx.image(
                    src=_hd(item.image),
                    alt=item.name,
                    loading="eager",
                    class_name="media-img",
                ),
                class_name="tile",
            )
            for item in picks
        ],
        class_name="auth-grid",
    )


def hero() -> rx.Component:
    return rx.box(
        leave_trigger(brand(inverse=True)),
        rx.box(_tiles(), margin_y="2rem"),
        rx.vstack(
            rx.heading(
                T("Every item, every order, in one calm place."),
                size="8",
                color=WHITE,
                letter_spacing="-0.045em",
                max_width="30rem",
            ),
            rx.text(
                T("Stock, sales and purchasing that stay in sync."),
                color="rgba(255,255,255,.6)",
            ),
            spacing="3",
            align="start",
        ),
        class_name="auth-hero",
    )


HAS_ENTRIES_JS = "Array.from(document.querySelectorAll('form input')).some(i => i.value.trim() !== '')"


def leave_trigger(*children: rx.Component) -> rx.Component:
    """Goes back to the welcome page, asking first only if the visitor typed something."""
    return rx.box(
        *children,
        on_click=rx.call_script(HAS_ENTRIES_JS, callback=AuthState.leave_check),
        cursor="pointer",
        role="link",
        tab_index=0,
        aria_label=T("Back to the Quantix welcome page"),
        class_name="leave-link",
    )


def leave_dialog() -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(T("Leave this page?")),
            rx.alert_dialog.description(
                T(
                    "You've started filling in your details. If you leave now, they won't be saved."
                ),
                size="2",
                color=MUTED,
            ),
            rx.hstack(
                rx.alert_dialog.cancel(
                    rx.button(T("Stay here"), variant="soft", color_scheme="gray")
                ),
                rx.alert_dialog.action(
                    rx.button(T("Leave"), on_click=AuthState.leave_now)
                ),
                justify="end",
                margin_top="1.25rem",
            ),
            max_width="26rem",
        ),
        open=AuthState.leave_open,
        on_open_change=AuthState.set_leave_open,
    )


def login_page() -> rx.Component:
    return rx.grid(
        leave_dialog(),
        rx.desktop_only(hero()),
        rx.flex(
            rx.vstack(
                rx.mobile_and_tablet(leave_trigger(brand())),
                rx.hstack(
                    leave_trigger(
                        rx.hstack(
                            rx.icon("arrow-left", size=16),
                            rx.text(T("Back to home"), size="2", color=MUTED),
                            align="center",
                            spacing="2",
                        )
                    ),
                    rx.spacer(),
                    language_picker("1"),
                    align="center",
                    width="100%",
                ),
                rx.heading(
                    T("Welcome to Quantix"), size="8", letter_spacing="-0.045em"
                ),
                rx.text(T("auth_hint"), color=MUTED),
                segmented(
                    [(T("sign_in"), "login"), (T("create_account"), "register")],
                    AuthState.auth_tab,
                    AuthState.set_auth_tab,
                    fill=True,
                ),
                rx.cond(
                    AuthState.auth_tab == "login",
                    _login_form(),
                    _register_form(),
                ),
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
