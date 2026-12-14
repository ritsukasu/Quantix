import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import TicketView
from .auth import AuthState
from .base import LiveMixin, offload
from .tickets import TicketMixin


class InboxState(TicketMixin, LiveMixin, AuthState):
    filter: str = "all"

    @rx.var(cache=True)
    def visible(self) -> list[TicketView]:
        if self.filter == "archived":
            return [t for t in self.tickets if t.status == "archived"]
        if self.filter == "open":
            return [t for t in self.tickets if t.status not in ("resolved", "archived")]
        return [t for t in self.tickets if t.status != "archived"]

    def _refresh(self) -> None:
        if not self.is_admin:
            return
        self.tickets = services.support.list_tickets(None)
        self._forget_missing_selection()

    @rx.event
    def set_filter(self, value: str | list[str]):
        self.filter = value if isinstance(value, str) else value[0]

    @rx.event
    def pick(self, ticket_id: int):
        self.selected, self.reply, self.error = ticket_id, "", ""

    @rx.event
    @offload
    def archive(self):
        if not self.is_admin:
            return
        services.support.set_status(self.selected, self.user_id, True, "archived")
        self.selected = 0
        self._refresh()
        return rx.toast.success(say(self, "Conversation archived."))

    @rx.event
    @offload
    def unarchive(self):
        if not self.is_admin:
            return
        services.support.set_status(self.selected, self.user_id, True, "resolved")
        self._refresh()
        return rx.toast.success(say(self, "Moved back to the inbox."))
