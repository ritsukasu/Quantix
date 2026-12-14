import reflex as rx

from .. import services
from ..i18n import say
from .base import offload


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
            return rx.toast.info(
                say(self, "Only customers can mark reviews as helpful.")
            )
        if services.toggle_like(review_id, self.user_id) is None:
            return rx.toast.info(
                say(self, "You can't mark your own review as helpful.")
            )
        self._refresh()

    @rx.event
    @offload
    def set_my_rating(self, review_id: int, stars: int):
        if self.is_customer and services.set_review_rating(
            review_id, self.user_id, stars
        ):
            self._refresh()
            return rx.toast.success(say(self, "Your rating was updated."))

    @rx.event
    @offload
    def delete_review(self, review_id: int):
        if self.is_customer and services.delete_review(review_id, self.user_id):
            self._refresh()
            return rx.toast.info(say(self, "Your review was deleted."))

    @rx.event
    @offload
    def moderate_remove(self, review_id: int):
        if self.is_admin and services.remove_review(review_id):
            self._refresh()
            return rx.toast.info(say(self, "Review removed. The author was notified."))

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
