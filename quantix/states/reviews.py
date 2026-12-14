import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import ProductView, ReviewSummary, ReviewView
from .auth import AuthState
from .base import LiveMixin
from .gallery import GalleryMixin
from .review_actions import ReviewMixin
from .review_draft import ReviewDraftMixin
from .shop import ShopState


class ProductDetailState(
    GalleryMixin, ReviewDraftMixin, ReviewMixin, LiveMixin, AuthState
):
    found: bool = True
    reviews: list[ReviewView] = []
    summary: ReviewSummary = ReviewSummary()
    eligible: bool = False
    sort: str = "recent"
    media_only: bool = False
    related: list[ProductView] = []
    qty: int = 1
    desc_open: bool = False

    @rx.var(cache=True)
    def visible_reviews(self) -> list[ReviewView]:
        items = [r for r in self.reviews if r.has_media or not self.media_only]
        if self.sort == "helpful":
            items.sort(key=lambda r: r.helpful_count, reverse=True)
        return items

    @rx.var(cache=True)
    def description_lines(self) -> list[str]:
        return [
            line.strip()
            for line in self.product.description.split("\n")
            if line.strip()
        ]

    @rx.var(cache=True)
    def has_reviewed(self) -> bool:
        return any(r.mine for r in self.reviews)

    def _product_id(self) -> int:
        raw = str(self.router.page.params.get("product_id", ""))
        return int(raw) if raw.isdigit() else 0

    def _scope(self) -> str:
        return str(self._product_id())

    def _refresh(self) -> None:
        if not self.is_authenticated:
            return
        pid = self._product_id()
        product = services.get_product(pid)
        if product is not None and product.archived and not self.is_admin:
            product = None
        self.found = product is not None
        if product is None:
            return
        if self.product.id != product.id:
            self.qty, self.desc_open, self.photo = 1, False, 0
        self.product = product
        uid, buyer = self.user_id, self.is_customer
        self.related, self.reviews, self.summary, self.eligible = (
            services.common.parallel(
                lambda: services.related_products(pid),
                lambda: services.list_reviews(pid, uid),
                lambda: services.review_summary(pid),
                lambda: buyer and services.can_review(uid, pid),
            )
        )

    @rx.event
    def set_sort(self, value: str | list[str]):
        self.sort = value if isinstance(value, str) else value[0]

    @rx.event
    def set_media_only(self, value: bool):
        self.media_only = value

    @rx.event
    def change_qty(self, delta: int):
        self.qty = max(1, min(self.qty + delta, max(self.product.stock, 1)))

    @rx.event
    def toggle_description(self):
        self.desc_open = not self.desc_open

    @rx.event
    async def add_to_cart(self):
        if not self.is_customer:
            return
        shop = await self.get_state(ShopState)
        key = str(self.product.id)
        room = self.product.stock - shop.cart.get(key, 0)
        if room <= 0:
            return rx.toast.warning(say(self, "No more stock available for this item."))
        added = min(self.qty, room)
        shop.cart[key] = shop.cart.get(key, 0) + added
        self.qty = 1
        return rx.toast.success(
            f"Added {added} × {self.product.name} to cart.", duration=1800
        )


class ReviewsState(ReviewMixin, LiveMixin, AuthState):
    reviews: list[ReviewView] = []
    filter: str = "all"

    @rx.var(cache=True)
    def visible(self) -> list[ReviewView]:
        return [r for r in self.reviews if self.filter == "all" or not r.replied]

    @rx.var(cache=True)
    def needs_reply(self) -> int:
        return sum(not r.replied for r in self.reviews)

    def _refresh(self) -> None:
        if self.is_admin:
            self.reviews = services.list_reviews(None, None)

    @rx.event
    def set_filter(self, value: str | list[str]):
        self.filter = value if isinstance(value, str) else value[0]
