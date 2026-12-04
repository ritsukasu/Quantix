import reflex as rx

from .. import help_content

from ..i18n import say

from .. import services
from ..schemas import TicketMessage, TicketView
from .auth import AuthState
from .base import offload
from .base import LiveMixin
from .sync import push_to_admins


class SupportState(LiveMixin, AuthState):
    tickets: list[TicketView] = []
    order_codes: list[str] = []
    selected: int = 0
    category: str = services.support.CATEGORIES[0]
    order_code: str = "No order"
    subject: str = ""
    body: str = ""
    reply: str = ""
    error: str = ""
    filter: str = "all"
    help_view: str = "help"
    help_query: str = ""
    help_topic: str = ""

    @rx.var
    def categories(self) -> list[str]:
        return list(services.support.CATEGORIES)

    @rx.var
    def category_tiles(self) -> list[dict[str, str]]:
        return [{"name": c, "icon": help_content.CATEGORY_ICONS.get(c, "message-circle")} for c in services.support.CATEGORIES]

    @rx.var
    def quick_questions(self) -> list[str]:
        return [q for q, _ in help_content.QUICK]

    @rx.var
    def visible(self) -> list[TicketView]:
        if self.filter == "archived":
            return [t for t in self.tickets if t.status == "archived"]
        if self.filter == "open":
            return [t for t in self.tickets if t.status not in ("resolved", "archived")]
        return [t for t in self.tickets if t.status != "archived"]

    @rx.var
    def current(self) -> TicketView:
        return next((t for t in self.tickets if t.id == self.selected), TicketView())

    @rx.var
    def messages_rev(self) -> list[TicketMessage]:
        """Newest first: the chat box is laid out bottom-up so it always sits at the latest message."""
        return list(reversed(self.current.messages))

    @rx.var
    def has_current(self) -> bool:
        return any(t.id == self.selected for t in self.tickets)

    @rx.var
    def waiting(self) -> int:
        return sum(t.status not in ("resolved", "archived") for t in self.tickets)

    def _refresh(self) -> None:
        if not self.is_authenticated:
            return
        uid, admin, customer = self.user_id, self.is_admin, self.is_customer
        self.tickets, orders = services.common.parallel(
            lambda: services.support.list_tickets(None if admin else uid),
            lambda: services.list_orders(uid, 50) if customer else [],
        )
        if customer:
            self.order_codes = ["No order", *[o.code for o in orders]]
        if self.selected and not any(t.id == self.selected for t in self.tickets):
            self.selected = 0

    @rx.var
    def topics(self) -> list[dict[str, str]]:
        return [{"key": k, "icon": i, "title": t, "hint": h} for k, i, t, h in help_content.TOPICS]

    @rx.var
    def faqs(self) -> list[dict[str, str]]:
        needle = self.help_query.strip().lower()
        out = []
        for cat, q, a in help_content.FAQS:
            if self.help_topic and cat != self.help_topic:
                continue
            if needle and needle not in q.lower() and needle not in a.lower():
                continue
            out.append({"q": q, "a": a})
        return out

    @rx.var
    def help_title(self) -> str:
        for key, _, title, _ in help_content.TOPICS:
            if key == self.help_topic:
                return title
        return "Popular questions" if not self.help_query.strip() else "Search results"

    @rx.event
    def set_help_query(self, value: str):
        self.help_query = value[:80]
        if value:
            self.help_topic = ""

    @rx.event
    def pick_topic(self, key: str):
        self.help_topic = "" if self.help_topic == key else key
        self.help_query = ""

    @rx.event
    def show_contact(self):
        self.help_view, self.error = "list", ""

    @rx.event
    def show_help(self):
        self.help_view = "help"

    @rx.event
    def set_filter(self, value: str | list[str]):
        self.filter = value if isinstance(value, str) else value[0]

    @rx.event
    def set_category(self, value: str):
        self.category = value

    @rx.event
    def use_quick(self, text: str):
        """A one-tap starter: fills the message and picks the matching topic."""
        for q, cat in help_content.QUICK:
            if q == text:
                self.body, self.category = q, cat
                return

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
    def set_reply(self, value: str):
        self.reply = value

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
        subject = self.subject.strip() or (first_line[:70].rstrip() + ("…" if len(first_line) > 70 else ""))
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
        return rx.toast.success(say(self, "Request sent. We usually reply within a day."))

    @rx.event
    @offload
    def send_reply(self):
        if not self.selected:
            return
        error = services.support.add_message(self.selected, self.user_id, self.is_admin, self.reply)
        if error:
            self.error = say(self, error)
            return
        self.reply, self.error = "", ""
        self._refresh()
        push_to_admins()

    @rx.event
    def send_reply_form(self, form: dict):
        self.reply = str(form.get("reply", ""))
        return SupportState.send_reply

    @rx.event
    @offload
    def resolve(self):
        services.support.set_status(self.selected, self.user_id, self.is_admin, "resolved")
        self._refresh()
        return rx.toast.success(say(self, "Marked as resolved."))

    @rx.event
    @offload
    def reopen(self):
        services.support.set_status(self.selected, self.user_id, self.is_admin, "open")
        self._refresh()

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
