"""Form helpers shared by every screen that signs people in or registers them: required fields and the leave-page prompt."""

import reflex as rx

from ..i18n import say

REGISTER_FIELDS = (
    "full_name",
    "email",
    "phone",
    "address",
    "city",
    "province",
    "postal_code",
    "new_username",
    "new_password",
)
FORM_FIELDS = (*REGISTER_FIELDS, "username", "password")


class FormGuardMixin(rx.State, mixin=True):
    """Needs the host state to have an `error` var."""

    missing: dict[str, str] = {k: "" for k in FORM_FIELDS}
    leave_open: bool = False

    @rx.event
    def clear_error(self, _value: str | list[str] = ""):
        self.error = ""
        self.missing = {k: "" for k in FORM_FIELDS}

    @rx.event
    def leave_check(self, has_entries: bool):
        """Leaves straight away unless the visitor has typed something into a form."""
        if has_entries:
            self.leave_open = True
            return
        return rx.redirect("/")

    @rx.event
    def set_leave_open(self, value: bool):
        self.leave_open = value

    @rx.event
    def leave_now(self):
        self.leave_open = False
        return rx.redirect("/")

    def _check_required(self, form: dict[str, str], names: tuple[str, ...]) -> bool:
        blank = {n: (form.get(n, "").strip() == "") for n in names}
        message = say(self, "This field is required.")
        self.missing = {
            **self.missing,
            **{n: (message if b else "") for n, b in blank.items()},
        }
        if any(blank.values()):
            self.error = say(self, "Please fill in the highlighted fields.")
            return False
        return True

    @rx.event
    def clear_field(self, name: str, _value: str = ""):
        if self.missing.get(name):
            self.missing = {**self.missing, name: ""}
