"""The review a customer is writing on a product page: stars, text, attached media and posting it."""

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import MediaView
from .base import offload
from .sync import push_to_admins
from .uploads import store_uploads


class ReviewDraftMixin(rx.State, mixin=True):
    """Needs the host state to provide `product` and `_refresh`."""

    draft_rating: int = 0
    draft_body: str = ""
    draft_anonymous: bool = False
    staged: list[MediaView] = []
    form_error: str = ""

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
        saved, problems = await store_uploads(
            files, services.reviews.MAX_MEDIA - len(self.staged)
        )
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
            self.user_id,
            self.product.id,
            self.draft_rating,
            self.draft_body,
            list(self.staged),
            self.draft_anonymous,
        )
        if error:
            self.form_error = error
            return
        self.draft_rating, self.draft_body, self.staged, self.form_error = 0, "", [], ""
        self.draft_anonymous = False
        self._refresh()
        push_to_admins()
        return rx.toast.success(say(self, "Thanks for your review!"))
