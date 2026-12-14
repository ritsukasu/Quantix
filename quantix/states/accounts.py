import reflex as rx

from .. import services
from ..i18n import say
from .auth import AuthState
from .base import offload


class AccountState(AuthState):
    """Email verification and password reset screens."""

    code: str = ""
    identifier: str = ""
    step: int = 1
    notice: str = ""
    problem: str = ""
    demo_code: str = ""

    @rx.var(cache=True)
    def mail_ready(self) -> bool:
        return services.mailer.configured()

    def _reset_form(self) -> None:
        self.code = ""
        self.notice, self.problem, self.demo_code = "", "", ""

    def _show(self, sent: services.accounts.Sent, ok_text: str) -> None:
        self.problem = sent.error
        self.notice = ok_text if sent.ok else ""
        self.demo_code = sent.demo_code

    @rx.event
    def open_verify(self):
        self._reset_form()
        if self.email_verified:
            return rx.redirect("/shop")

    @rx.event
    @offload
    def send_verify(self):
        if not self.is_customer:
            return
        self._show(
            services.accounts.send_verification(self.user_id),
            "We sent a six-digit code to your email.",
        )

    @rx.event
    @offload
    def confirm_verify(self, form: dict[str, str]):
        if not self.is_customer:
            return
        if error := services.accounts.verify_email(self.user_id, form.get("code", "")):
            self.problem = say(self, error)
            return
        self.email_verified = True
        self._reset_form()
        return [rx.toast.success(say(self, "Email verified.")), rx.redirect("/shop")]

    @rx.event
    def open_forgot(self):
        self._reset_form()
        self.step, self.identifier = 1, ""

    @rx.event
    @offload
    def request_reset(self, form: dict[str, str]):
        self.identifier = form.get("identifier", "").strip()
        sent = services.accounts.start_reset(self.identifier)
        self._show(sent, "")
        if not sent.error:
            self.step = 2
            self.notice = "If an account matches, a six-digit code is on its way to the email on file."

    @rx.event
    def back_to_step_one(self):
        self._reset_form()
        self.step = 1

    @rx.event
    @offload
    def finish_reset(self, form: dict[str, str]):
        if error := services.accounts.finish_reset(
            self.identifier,
            form.get("code", ""),
            form.get("new", ""),
            form.get("confirm", ""),
        ):
            self.problem = say(self, error)
            return
        self._reset_form()
        self.step, self.identifier = 1, ""
        return [
            rx.toast.success(say(self, "Password changed. Sign in with the new one.")),
            rx.redirect("/login"),
        ]
