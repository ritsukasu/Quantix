"""What a support conversation needs, whoever is reading it: the list, the open thread, replying and closing."""

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import TicketMessage, TicketView
from .base import offload
from .sync import push_to_admins


class TicketMixin(rx.State, mixin=True):
    tickets: list[TicketView] = []
    selected: int = 0
    reply: str = ""
    error: str = ""

    @rx.var(cache=True)
    def current(self) -> TicketView:
        return next((t for t in self.tickets if t.id == self.selected), TicketView())

    @rx.var(cache=True)
    def messages_rev(self) -> list[TicketMessage]:
        """Newest first: the chat box is laid out bottom-up so it always sits at the latest message."""
        return list(reversed(self.current.messages))

    @rx.var(cache=True)
    def has_current(self) -> bool:
        return any(t.id == self.selected for t in self.tickets)

    @rx.var(cache=True)
    def waiting(self) -> int:
        return sum(t.status not in ("resolved", "archived") for t in self.tickets)

    def _forget_missing_selection(self) -> None:
        if self.selected and not any(t.id == self.selected for t in self.tickets):
            self.selected = 0

    @rx.event
    def set_reply(self, value: str):
        self.reply = value

    @rx.event
    @offload
    def send_reply(self):
        if not self.selected:
            return
        error = services.support.add_message(
            self.selected, self.user_id, self.is_admin, self.reply
        )
        if error:
            self.error = say(self, error)
            return
        self.reply, self.error = "", ""
        self._refresh()
        push_to_admins()

    @rx.event
    def send_reply_form(self, form: dict):
        self.reply = str(form.get("reply", ""))
        return type(self).send_reply

    @rx.event
    @offload
    def resolve(self):
        services.support.set_status(
            self.selected, self.user_id, self.is_admin, "resolved"
        )
        self._refresh()
        return rx.toast.success(say(self, "Marked as resolved."))

    @rx.event
    @offload
    def reopen(self):
        services.support.set_status(self.selected, self.user_id, self.is_admin, "open")
        self._refresh()
