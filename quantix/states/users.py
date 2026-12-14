import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import UserAdminView, UserStats
from .auth import AuthState
from .base import LiveMixin, offload

ROLE_FILTERS = {"all": "", "user": "user", "admin": "admin"}
STATUS_FILTERS = {"all": "", "active": "active", "suspended": "suspended"}


def _first(value: str | list[str]) -> str:
    return value if isinstance(value, str) else value[0]


class UsersState(LiveMixin, AuthState):
    users: list[UserAdminView] = []
    totals: UserStats = UserStats()
    query: str = ""
    role_filter: str = "all"
    status_filter: str = "all"
    selected_id: int = 0
    recent: list[dict[str, str]] = []
    temp_password: str = ""
    error: str = ""
    add_open: bool = False
    add_role: str = "user"

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        self.users, self.totals = services.common.parallel(
            lambda: services.users.list_users(
                self.query,
                ROLE_FILTERS[self.role_filter],
                STATUS_FILTERS[self.status_filter],
            ),
            services.users.stats,
        )
        if self.selected_id:
            self.recent = services.users.recent_orders(self.selected_id)

    @rx.var(cache=True)
    def selected(self) -> UserAdminView:
        return next(
            (u for u in self.users if u.id == self.selected_id), UserAdminView()
        )

    @rx.var(cache=True)
    def detail_open(self) -> bool:
        return self.selected_id > 0

    @rx.var(cache=True)
    def is_self(self) -> bool:
        return self.selected_id == self.user_id

    @rx.event
    @offload
    def set_query(self, value: str):
        self.query = value[:60]
        self._refresh()

    @rx.event
    @offload
    def set_role_filter(self, value: str | list[str]):
        self.role_filter = _first(value)
        self._refresh()

    @rx.event
    @offload
    def set_status_filter(self, value: str | list[str]):
        self.status_filter = _first(value)
        self._refresh()

    @rx.event
    @offload
    def open_user(self, user_id: int):
        if not self.is_admin:
            return
        self.selected_id, self.temp_password, self.error = user_id, "", ""
        self.recent = services.users.recent_orders(user_id)

    @rx.event
    def set_detail_open(self, value: bool):
        if not value:
            self.selected_id, self.temp_password, self.error = 0, "", ""

    @rx.event
    def set_add_open(self, value: bool):
        self.add_open, self.error = value, ""
        self.add_role = "user"

    @rx.event
    def set_add_role(self, value: str | list[str]):
        self.add_role = _first(value)

    def _finish(self, error: str, done: str):
        self.error = say(self, error) if error else ""
        if error:
            return rx.toast.error(self.error)
        self._refresh()
        return rx.toast.success(say(self, done))

    @rx.event
    @offload
    def change_role(self, role: str):
        if not self.is_admin:
            return
        return self._finish(
            services.users.set_role(self.user_id, self.selected_id, role),
            "Role updated.",
        )

    @rx.event
    @offload
    def toggle_suspended(self):
        if not self.is_admin:
            return
        suspend = not self.selected.suspended
        return self._finish(
            services.users.set_suspended(self.user_id, self.selected_id, suspend),
            "Account suspended." if suspend else "Account reactivated.",
        )

    @rx.event
    @offload
    def sign_out_user(self):
        if not self.is_admin:
            return
        return self._finish(
            services.users.sign_out_everywhere(self.user_id, self.selected_id),
            "Signed out on every device.",
        )

    @rx.event
    @offload
    def reset_password(self):
        if not self.is_admin:
            return
        error, temporary = services.users.reset_password(self.user_id, self.selected_id)
        self.temp_password = temporary
        return self._finish(error, "Password reset. Share the temporary password now.")

    @rx.event
    @offload
    def add_user(self, form: dict[str, str]):
        if not self.is_admin:
            return
        error = services.users.add_user(
            self.user_id,
            form.get("username", ""),
            form.get("password", ""),
            form.get("name", ""),
            form.get("email", ""),
            self.add_role,
        )
        if not error:
            self.add_open = False
        return self._finish(error, "Account created.")
