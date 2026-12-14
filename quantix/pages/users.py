import reflex as rx

from ..components import (
    dialog_title,
    segmented,
    MUTED,
    card,
    confirm_dialog,
    empty_state,
    pill,
    shell,
    skeleton_table,
)
from ..i18n import T
from ..schemas import UserAdminView
from ..states.users import UsersState
from .admin import count_tile, data_table

S = UsersState


def _avatar(user, size: str = "3") -> rx.Component:
    return rx.cond(
        user.avatar_url != "",
        rx.avatar(
            src=rx.cond(
                user.avatar_url.startswith("http"),
                user.avatar_url,
                rx.get_upload_url(user.avatar_url),
            ),
            fallback=user.initial,
            size=size,
            radius="full",
        ),
        rx.avatar(fallback=user.initial, size=size, radius="full", variant="solid"),
    )


def _role_pill(user) -> rx.Component:
    return rx.cond(
        user.role == "admin", pill(T("Admin"), "ink"), pill(T("Customer"), "gray")
    )


def _status_pill(user) -> rx.Component:
    return rx.cond(
        user.suspended, pill(T("Suspended"), "red"), pill(T("Active"), "green")
    )


def _identity(user: UserAdminView) -> rx.Component:
    return rx.hstack(
        _avatar(user),
        rx.vstack(
            rx.text(user.name, size="2", weight="medium", class_name="clamp-1"),
            rx.text("@" + user.username, size="1", color=MUTED, class_name="clamp-1"),
            spacing="0",
            align="start",
            min_width="0",
        ),
        align="center",
        spacing="3",
        min_width="0",
    )


def _manage(user: UserAdminView) -> rx.Component:
    return rx.button(
        T("Manage"),
        size="1",
        variant="soft",
        color_scheme="gray",
        on_click=S.open_user(user.id),
    )


def _dash() -> rx.Component:
    return rx.text("—", size="2", color=MUTED)


def _row(user: UserAdminView) -> rx.Component:
    return rx.table.row(
        rx.table.cell(_identity(user)),
        rx.table.cell(_role_pill(user)),
        rx.table.cell(_status_pill(user)),
        rx.table.cell(rx.cond(user.role == "admin", _dash(), rx.text(user.orders, size="2"))),
        rx.table.cell(
            rx.cond(user.role == "admin", _dash(), rx.text(user.spent, size="2", weight="medium"))
        ),
        rx.table.cell(rx.text(user.last_active, size="2", color=MUTED)),
        rx.table.cell(_manage(user)),
        align="center",
    )


def _card(user: UserAdminView) -> rx.Component:
    return rx.vstack(
        rx.hstack(
            _identity(user), rx.spacer(), _manage(user), align="center", width="100%"
        ),
        rx.text(user.email, size="1", color=MUTED, class_name="clamp-1"),
        rx.hstack(_role_pill(user), _status_pill(user), spacing="2", wrap="wrap"),
        rx.hstack(
            rx.cond(
                user.role == "admin",
                rx.fragment(),
                rx.hstack(
                    rx.text(user.orders, " ", T("Orders"), size="1", color=MUTED),
                    rx.text(user.spent, size="1", weight="medium"),
                    spacing="3",
                ),
            ),
            rx.spacer(),
            rx.text(user.last_active, size="1", color=MUTED),
            width="100%",
        ),
        spacing="2",
        align="stretch",
        class_name="user-card",
    )


def _filters() -> rx.Component:
    return rx.flex(
        rx.input(
            rx.input.slot(rx.icon("search", size=16)),
            placeholder=T("Search name, username or email"),
            value=S.query,
            on_change=S.set_query,
            debounce_timeout=250,
            width=rx.breakpoints(initial="100%", sm="18rem"),
        ),
        segmented(
            [(T("All"), "all"), (T("Customers"), "user"), (T("Admins"), "admin")],
            S.role_filter,
            S.set_role_filter,
        ),
        rx.select.root(
            rx.select.trigger(),
            rx.select.content(
                rx.select.item(T("Any status"), value="all"),
                rx.select.item(T("Active"), value="active"),
                rx.select.item(T("Suspended"), value="suspended"),
            ),
            value=S.status_filter,
            on_change=S.set_status_filter,
        ),
        rx.spacer(),
        align="center",
        wrap="wrap",
        class_name="toolbar",
        margin_bottom="1.25rem",
    )


def _fact(label: str, value) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="1", color=MUTED),
        rx.text(
            rx.cond(value != "", value, "-"),
            size="2",
            weight="medium",
            word_break="break-word",
        ),
        spacing="0",
        align="start",
        min_width="0",
    )


def _order_line(order: dict) -> rx.Component:
    return rx.hstack(
        rx.text(order["code"], size="2", weight="medium"),
        rx.text(order["when"], size="1", color=MUTED),
        rx.spacer(),
        rx.text(order["total"], size="2"),
        width="100%",
        align="center",
        padding_y="0.4rem",
        border_bottom="1px solid var(--line)",
    )


def _tool(title: str, hint: str, action: rx.Component) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(title, size="2", weight="medium"),
            rx.text(hint, size="1", color=MUTED),
            spacing="0",
            align="start",
        ),
        rx.spacer(),
        action,
        align="center",
        spacing="4",
        padding_y="0.75rem",
        border_bottom="1px solid var(--line)",
        width="100%",
    )


def _temp_password() -> rx.Component:
    return rx.cond(
        S.temp_password != "",
        rx.vstack(
            rx.text(
                T("Temporary password. It is shown once, so share it now."),
                size="2",
                weight="medium",
            ),
            rx.hstack(
                rx.code(S.temp_password, size="4"),
                rx.spacer(),
                rx.button(
                    rx.icon("copy", size=14),
                    T("Copy"),
                    size="1",
                    variant="soft",
                    on_click=[
                        rx.set_clipboard(S.temp_password),
                        rx.toast.success(T("Copied")),
                    ],
                ),
                width="100%",
                align="center",
            ),
            class_name="temp-pass",
            width="100%",
            spacing="2",
            align="stretch",
        ),
        rx.fragment(),
    )


def _tools() -> rx.Component:
    return rx.cond(
        S.is_self,
        rx.text(
            T("This is your account. Manage it from Profile."),
            size="2",
            color=MUTED,
            margin_top="1rem",
        ),
        rx.vstack(
            _tool(
                T("Role"),
                T("Admins can open every admin screen."),
                rx.cond(
                    S.selected.role == "admin",
                    confirm_dialog(
                        rx.button(
                            T("Make customer"),
                            size="2",
                            variant="soft",
                            color_scheme="gray",
                        ),
                        T("Remove admin access?"),
                        T("They will lose access to the admin screens right away."),
                        T("Make customer"),
                        S.change_role("user"),
                    ),
                    confirm_dialog(
                        rx.button(
                            T("Make admin"),
                            size="2",
                            variant="soft",
                            color_scheme="gray",
                        ),
                        T("Give admin access?"),
                        T("They will be able to manage stock, orders and other users."),
                        T("Make admin"),
                        S.change_role("admin"),
                    ),
                ),
            ),
            _tool(
                T("Access"),
                T("A suspended account can't sign in, and signs out everywhere."),
                rx.cond(
                    S.selected.suspended,
                    rx.button(T("Reactivate"), size="2", on_click=S.toggle_suspended),
                    confirm_dialog(
                        rx.button(
                            T("Suspend"), size="2", color_scheme="red", variant="soft"
                        ),
                        T("Suspend this account?"),
                        T(
                            "They are signed out now and can't sign in until you reactivate the account."
                        ),
                        T("Suspend"),
                        S.toggle_suspended,
                        color="red",
                    ),
                ),
            ),
            _tool(
                T("Password"),
                T("Creates a temporary password and signs them out."),
                confirm_dialog(
                    rx.button(
                        T("Reset password"),
                        size="2",
                        variant="soft",
                        color_scheme="gray",
                    ),
                    T("Reset this password?"),
                    T(
                        "Their current password stops working. You will get a temporary one to share."
                    ),
                    T("Reset password"),
                    S.reset_password,
                ),
            ),
            _tool(
                T("Sessions"),
                T("Ends every signed-in device for this account."),
                confirm_dialog(
                    rx.button(
                        T("Sign out everywhere"),
                        size="2",
                        variant="soft",
                        color_scheme="gray",
                    ),
                    T("Sign this account out?"),
                    T("Every device they are signed in on is signed out."),
                    T("Sign out"),
                    S.sign_out_user,
                ),
            ),
            _temp_password(),
            spacing="0",
            align="stretch",
            width="100%",
        ),
    )


def detail_dialog() -> rx.Component:
    u = S.selected
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(T("Manage user"), style={"display": "none"}),
            rx.hstack(
                _avatar(u, "5"),
                rx.vstack(
                    rx.heading(u.name, size="5"),
                    rx.text("@" + u.username, size="2", color=MUTED),
                    rx.hstack(_role_pill(u), _status_pill(u), spacing="2"),
                    spacing="1",
                    align="start",
                    min_width="0",
                ),
                spacing="4",
                align="center",
                margin_bottom="1.25rem",
            ),
            rx.grid(
                _fact(T("Email"), u.email),
                _fact(T("Phone"), u.phone),
                _fact(T("Address"), u.address),
                _fact(T("Joined"), u.joined),
                _fact(T("Last active"), u.last_active),
                rx.cond(u.role == "admin", rx.fragment(), _fact(T("Spent"), u.spent)),
                columns=rx.breakpoints(initial="2", sm="3"),
                spacing="4",
                width="100%",
            ),
            rx.heading(
                T("Recent orders"),
                size="3",
                margin_top="1.5rem",
                margin_bottom="0.25rem",
            ),
            rx.cond(
                S.recent.length() > 0,
                rx.foreach(S.recent, _order_line),
                rx.text(T("No orders yet."), size="2", color=MUTED, padding_y="0.5rem"),
            ),
            rx.heading(T("Tools"), size="3", margin_top="1.5rem"),
            _tools(),
            rx.hstack(
                rx.dialog.close(
                    rx.button(T("Close"), variant="soft", color_scheme="gray")
                ),
                justify="end",
                margin_top="1.25rem",
            ),
            max_width="38rem",
        ),
        open=S.detail_open,
        on_open_change=S.set_detail_open,
    )


def _text_field(label: str, name: str, **props) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="2", weight="medium"),
        rx.input(name=name, width="100%", **props),
        spacing="2",
        align="stretch",
        width="100%",
    )


def add_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            dialog_title(T("Add user")),
            rx.dialog.description(
                T("Create an account for staff or a customer."), size="2", color=MUTED
            ),
            rx.form(
                rx.vstack(
                    _text_field(
                        T("Username"),
                        "username",
                        required=True,
                        min_length=3,
                        auto_complete="off",
                    ),
                    _text_field(T("Full name"), "name", auto_complete="off"),
                    _text_field(T("Email"), "email", type="email", auto_complete="off"),
                    _text_field(
                        T("Temporary password"),
                        "password",
                        type="password",
                        required=True,
                        min_length=8,
                        auto_complete="new-password",
                    ),
                    rx.vstack(
                        rx.text(T("Role"), size="2", weight="medium"),
                        segmented(
                            [(T("Customer"), "user"), (T("Admin"), "admin")],
                            S.add_role,
                            S.set_add_role,
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.cond(
                        S.error != "",
                        rx.text(S.error, size="2", color="var(--red-11)"),
                        rx.fragment(),
                    ),
                    rx.hstack(
                        rx.dialog.close(
                            rx.button(
                                T("Cancel"),
                                type="button",
                                variant="soft",
                                color_scheme="gray",
                            )
                        ),
                        rx.button(T("Create account"), type="submit"),
                        justify="end",
                        width="100%",
                    ),
                    spacing="3",
                    align="stretch",
                    margin_top="1rem",
                ),
                on_submit=S.add_user,
                reset_on_submit=True,
            ),
            max_width="30rem",
        ),
        open=S.add_open,
        on_open_change=S.set_add_open,
    )


def users_page() -> rx.Component:
    return shell(
        rx.box(
            count_tile(T("Total users"), S.totals.total),
            count_tile(T("Customers"), S.totals.customers),
            count_tile(T("Admins"), S.totals.admins),
            count_tile(T("Suspended"), S.totals.suspended),
            class_name="count-strip",
        ),
        card(
            _filters(),
            rx.cond(
                S.users.length() > 0,
                rx.fragment(
                    rx.desktop_only(
                        data_table(
                            [
                                T("User"),
                                T("Role"),
                                T("Status"),
                                T("Orders"),
                                T("Spent"),
                                T("Last active"),
                                "",
                            ],
                            rx.foreach(S.users, _row),
                        )
                    ),
                    rx.mobile_and_tablet(
                        rx.vstack(
                            rx.foreach(S.users, _card),
                            spacing="0",
                            align="stretch",
                            width="100%",
                        )
                    ),
                ),
                empty_state(
                    "users", T("No users found"), T("Adjust the search or the filters.")
                ),
            ),
        ),
        detail_dialog(),
        add_dialog(),
        title=T("Users"),
        actions=rx.button(
            rx.icon("user-plus", size=16), T("Add user"), on_click=S.set_add_open(True)
        ),
        loaded=S.loaded,
        skeleton=skeleton_table(8),
        admin=True,
        poll=S.tick,
    )
