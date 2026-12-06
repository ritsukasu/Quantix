import asyncio
from pathlib import Path
from uuid import uuid4

import reflex as rx

from ..i18n import say

from .. import services
from ..services.media import CONVERT, normalize_video
from ..schemas import MediaView, ProductView, ReviewSummary, ReviewView
from .auth import AuthState
from .base import offload
from .base import LiveMixin
from .shop import ShopState

MEDIA_TYPES = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
    ".gif": "image",
    ".mp4": "video",
    ".webm": "video",
    ".mov": "video",
}
MAX_IMAGE_BYTES, MAX_VIDEO_BYTES = 5 * 2**20, 25 * 2**20

async def store_uploads(files: list[rx.UploadFile], room: int) -> tuple[list[MediaView], list[str]]:
    """Saves accepted photos and videos to the upload folder. Returns the saved files and any problems."""
    saved: list[MediaView] = []
    problems: list[str] = []
    folder = rx.get_upload_dir()
    for file in files:
        if len(saved) >= room:
            problems.append(f"You can attach up to {services.reviews.MAX_MEDIA} files.")
            break
        suffix = Path(file.filename or "").suffix.lower()
        kind = MEDIA_TYPES.get(suffix)
        if kind is None:
            problems.append(f"{file.filename}: only photos and videos are allowed.")
            continue
        data = await file.read()
        limit = MAX_IMAGE_BYTES if kind == "image" else MAX_VIDEO_BYTES
        if len(data) > limit:
            problems.append(f"{file.filename} is too large ({limit // 2**20} MB max).")
            continue
        name = f"{uuid4().hex}{suffix}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
        if kind == "video":
            ready = await asyncio.to_thread(normalize_video, folder / name)
            if ready.suffix.lower() in CONVERT and not ready.stem.endswith("-web"):
                problems.append("Video saved, but its sound could not be prepared. Install ffmpeg (pip install -r requirements.txt) and upload again.")
            name = ready.name
        try:
            name = await asyncio.to_thread(services.storage.keep, folder / name, "reviews")
        except services.storage.StorageError as error:
            problems.append(str(error))
            continue
        saved.append(MediaView(services.reviews.media_url(name), kind, name))
    return saved, problems


class ReviewMixin(rx.State, mixin=True):
    """Likes, admin replies, deletion and the media lightbox shared by review screens."""

    lightbox_url: str = ""
    lightbox_kind: str = "image"
    reply_target: int = 0
    reply_text: str = ""

    @rx.event
    def open_lightbox(self, url: str, kind: str):
        self.lightbox_url, self.lightbox_kind = url, kind

    @rx.event
    def close_lightbox(self, _is_open: bool = False):
        self.lightbox_url = ""

    @rx.event
    @offload
    def toggle_like(self, review_id: int):
        if not self.is_customer:
            return rx.toast.info(say(self, "Only customers can mark reviews as helpful."))
        if services.toggle_like(review_id, self.user_id) is None:
            return rx.toast.info(say(self, "You can't mark your own review as helpful."))
        self._refresh()

    @rx.event
    @offload
    def set_my_rating(self, review_id: int, stars: int):
        if self.is_customer and services.set_review_rating(review_id, self.user_id, stars):
            self._refresh()
            return rx.toast.success(say(self, "Your rating was updated."))

    @rx.event
    @offload
    def delete_review(self, review_id: int):
        if self.is_customer and services.delete_review(review_id, self.user_id):
            self._refresh()
            return rx.toast.info(say(self, "Your review was deleted."))

    @rx.event
    def start_reply(self, review_id: int, current: str):
        if self.is_admin:
            self.reply_target, self.reply_text = review_id, current

    @rx.event
    def cancel_reply(self):
        self.reply_target, self.reply_text = 0, ""

    @rx.event
    def set_reply_text(self, value: str):
        self.reply_text = value

    @rx.event
    @offload
    def save_reply(self):
        if not self.is_admin:
            return
        if error := services.reply_to_review(self.reply_target, self.reply_text):
            return rx.toast.error(say(self, error))
        self.reply_target, self.reply_text = 0, ""
        self._refresh()
        return rx.toast.success(say(self, "Reply posted."))

    @rx.event
    @offload
    def remove_reply(self, review_id: int):
        if self.is_admin:
            services.delete_reply(review_id)
            self._refresh()
            return rx.toast.info(say(self, "Reply removed."))


class ProductDetailState(ReviewMixin, LiveMixin, AuthState):
    product: ProductView = ProductView()
    found: bool = True
    reviews: list[ReviewView] = []
    summary: ReviewSummary = ReviewSummary()
    eligible: bool = False
    sort: str = "recent"
    media_only: bool = False
    draft_rating: int = 0
    draft_body: str = ""
    draft_anonymous: bool = False
    staged: list[MediaView] = []
    form_error: str = ""
    related: list[ProductView] = []
    qty: int = 1
    desc_open: bool = False
    photo: int = 0

    @rx.var
    def visible_reviews(self) -> list[ReviewView]:
        items = [r for r in self.reviews if r.has_media or not self.media_only]
        if self.sort == "helpful":
            items.sort(key=lambda r: r.helpful_count, reverse=True)
        return items

    @rx.var
    def description_lines(self) -> list[str]:
        return [line.strip() for line in self.product.description.split("\n") if line.strip()]

    @rx.var
    def current_photo(self) -> str:
        images = self.product.images
        return images[min(self.photo, len(images) - 1)] if images else ""

    @rx.var
    def photo_label(self) -> str:
        return f"{min(self.photo, max(len(self.product.images) - 1, 0)) + 1} / {max(len(self.product.images), 1)}"

    @rx.event
    def set_photo(self, index: int):
        self.photo = index

    @rx.event
    def step_photo(self, delta: int):
        total = max(len(self.product.images), 1)
        self.photo = (self.photo + delta) % total

    @rx.var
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
        self.related, self.reviews, self.summary, self.eligible = services.common.parallel(
            lambda: services.related_products(pid),
            lambda: services.list_reviews(pid, uid),
            lambda: services.review_summary(pid),
            lambda: buyer and services.can_review(uid, pid),
        )

    @rx.event
    def set_sort(self, value: str | list[str]):
        self.sort = value if isinstance(value, str) else value[0]

    @rx.event
    def set_media_only(self, value: bool):
        self.media_only = value

    @rx.event
    def set_draft_rating(self, stars: int):
        self.draft_rating = stars

    @rx.event
    def set_draft_anonymous(self, value: bool):
        self.draft_anonymous = value

    @rx.event
    def set_draft_body(self, value: str):
        self.draft_body = value

    @rx.event
    async def handle_upload(self, files: list[rx.UploadFile]):
        if not self.is_customer:
            yield rx.toast.error(say(self, "Sign in to attach photos."))
            return
        saved, problems = await store_uploads(files, services.reviews.MAX_MEDIA - len(self.staged))
        self.staged = [*self.staged, *saved]
        for problem in problems:
            yield rx.toast.error(problem)

    @rx.event
    def remove_staged(self, index: int):
        if 0 <= index < len(self.staged):
            self.staged.pop(index)

    @rx.event
    @offload
    def submit_review(self):
        if not self.is_customer:
            return
        error = services.add_review(
            self.user_id, self.product.id, self.draft_rating, self.draft_body, list(self.staged), self.draft_anonymous
        )
        if error:
            self.form_error = error
            return
        self.draft_rating, self.draft_body, self.staged, self.form_error = 0, "", [], ""
        self.draft_anonymous = False
        self._refresh()
        return rx.toast.success(say(self, "Thanks for your review!"))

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
        return rx.toast.success(f"Added {added} × {self.product.name} to cart.", duration=1800)


class ReviewsState(ReviewMixin, LiveMixin, AuthState):
    reviews: list[ReviewView] = []
    filter: str = "all"

    @rx.var
    def visible(self) -> list[ReviewView]:
        return [r for r in self.reviews if self.filter == "all" or not r.replied]

    @rx.var
    def needs_reply(self) -> int:
        return sum(not r.replied for r in self.reviews)

    def _refresh(self) -> None:
        if self.is_admin:
            self.reviews = services.list_reviews(None, None)

    @rx.event
    def set_filter(self, value: str | list[str]):
        self.filter = value if isinstance(value, str) else value[0]
