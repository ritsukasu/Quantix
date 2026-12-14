"""Support, split by who is using it: customers get a help centre and their own requests, admins get the inbox."""

import reflex as rx

from .. import services
from ..i18n import say
from .auth import AuthState
from .base import LiveMixin, offload
from .help_center import HelpCenterMixin
from .sync import push_to_admins
from .tickets import TicketMixin


class HelpState(HelpCenterMixin, TicketMixin, LiveMixin, AuthState):
    order_codes: list[str] = []
    order_code: str = "No order"
    subject: str = ""
    help_view: str = "help"

    def _refresh(self) -> None:
        if not self.is_authenticated:
            return
        uid, customer = self.user_id, self.is_customer
        self.tickets, orders = services.common.parallel(
            lambda: services.support.list_tickets(uid),
            lambda: services.list_orders(uid, 50) if customer else [],
        )
        if customer:
            self.order_codes = ["No order", *[o.code for o in orders]]
        self._forget_missing_selection()

    @rx.event
    def show_contact(self):
        self.help_view, self.error = "list", ""

    @rx.event
    def show_help(self):
        self.help_view = "help"

    @rx.event
    def set_category(self, value: str):
        self.category = value

    @rx.event
    def set_order_code(self, value: str):
        self.order_code = value

    @rx.event
    def set_subject(self, value: str):
        self.subject = value

    @rx.event
    def set_body(self, value: str):
        self.body = value

    @rx.event
    def pick(self, ticket_id: int):
        self.selected, self.reply, self.error = ticket_id, "", ""
        self.help_view = "chat"

    @rx.event
    def open_ticket(self, ticket_id: int):
        self.selected, self.reply, self.error = ticket_id, "", ""
        self.help_view = "chat"

    @rx.event
    def go_chat(self):
        self.help_view, self.error = "list", ""
        return rx.redirect("/support" if self.is_admin else "/help")

    @rx.event
    def start_new(self):
        self.selected, self.error = 0, ""
        self.help_view = "new"

    @rx.event
    @offload
    def submit(self):
        if not self.is_customer:
            return
        code = "" if self.order_code == "No order" else self.order_code
        first_line = " ".join(self.body.split())
        subject = self.subject.strip() or (
            first_line[:70].rstrip() + ("…" if len(first_line) > 70 else "")
        )
        ticket_id, error = services.support.create_ticket(
            self.user_id, self.category, code, subject, self.body
        )
        if error:
            self.error = say(self, error)
            return
        self.subject, self.body, self.error = "", "", ""
        self._refresh()
        push_to_admins()
        self.selected = ticket_id
        self.help_view = "chat"
        return rx.toast.success(
            say(self, "Request sent. We usually reply within a day.")
        )
