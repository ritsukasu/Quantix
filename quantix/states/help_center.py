import reflex as rx

from .. import help_content, services


class HelpCenterMixin(rx.State, mixin=True):
    """Searchable help topics and quick-start questions."""

    help_query: str = ""
    help_topic: str = ""
    category: str = services.support.CATEGORIES[0]
    body: str = ""

    @rx.var(cache=True)
    def categories(self) -> list[str]:
        return list(services.support.CATEGORIES)

    @rx.var(cache=True)
    def category_tiles(self) -> list[dict[str, str]]:
        return [
            {"name": c, "icon": help_content.CATEGORY_ICONS.get(c, "message-circle")}
            for c in services.support.CATEGORIES
        ]

    @rx.var(cache=True)
    def quick_questions(self) -> list[str]:
        return [q for q, _ in help_content.QUICK]

    @rx.var(cache=True)
    def topics(self) -> list[dict[str, str]]:
        return [
            {"key": k, "icon": i, "title": t, "hint": h}
            for k, i, t, h in help_content.TOPICS
        ]

    @rx.var(cache=True)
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

    @rx.var(cache=True)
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
    def use_quick(self, text: str):
        """A one-tap starter: fills the message and picks the matching topic."""
        for q, cat in help_content.QUICK:
            if q == text:
                self.body, self.category = q, cat
                return
