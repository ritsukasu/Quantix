import reflex as rx


class PagerMixin(rx.State, mixin=True):
    """Numbered pagination. The host state supplies `page_count`."""

    page: int = 1

    @rx.var(cache=True)
    def page_numbers(self) -> list[int]:
        """Page numbers to show; 0 stands for an ellipsis."""
        total, current = self.page_count, min(self.page, self.page_count)
        if total <= 7:
            return list(range(1, total + 1))
        window = {1, total, *range(max(1, current - 1), min(total, current + 1) + 1)}
        out, previous = [], 0
        for number in sorted(window):
            if number - previous > 1:
                out.append(0)
            out.append(number)
            previous = number
        return out

    @rx.event
    def set_page(self, value: int):
        self.page = max(1, min(value, self.page_count))
