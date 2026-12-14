import asyncio
from dataclasses import replace

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import RateItem
from .auth import AuthState
from .sync import push_to_admins
from .uploads import store_uploads


class RateState(AuthState):
    order_id: int = 0
    code: str = ""
    items: list[RateItem] = []
    active: int = 0
    anonymous: bool = False
    error: str = ""
    loaded: bool = False
    found: bool = True

    @rx.event
    async def load(self):
        if (ended := await self._aexpire()) is not None:
            return ended
        raw = str(self.router.page.params.get("order_id", ""))
        order_id = int(raw) if raw.isdigit() else 0
        self.loaded = False
        self.order_id, self.active, self.anonymous, self.error = order_id, 0, False, ""
        uid = self.user_id
        order, items = await asyncio.to_thread(
            lambda: services.common.parallel(
                lambda: services.get_order(order_id, uid),
                lambda: services.rate_items(order_id, uid),
            )
        )
        self.found = order is not None and bool(items)
        self.code = order.code if order else ""
        self.items = items
        self.loaded = True

    def _edit(self, index: int, **changes) -> None:
        if 0 <= index < len(self.items):
            items = list(self.items)
            items[index] = replace(items[index], **changes)
            self.items = items

    @rx.var(cache=True)
    def sources(self) -> list[list[str]]:
        return [[m.source for m in item.media] for item in self.items]

    @rx.event
    def reorder_media(self, index: int, order: list[str]):
        if 0 <= index < len(self.items):
            by_source = {m.source: m for m in self.items[index].media}
            if set(order) == set(by_source):
                self._edit(index, media=[by_source[s] for s in order])

    @rx.event
    def set_rating(self, index: int, stars: int):
        self._edit(index, rating=stars)
        self.error = ""

    @rx.event
    def set_body(self, index: int, value: str):
        self._edit(index, body=value[: services.reviews.MAX_BODY])

    @rx.event
    def set_active(self, index: int):
        self.active = index

    @rx.event
    def set_anonymous(self, value: bool):
        self.anonymous = value

    @rx.event
    async def handle_upload(self, files: list[rx.UploadFile]):
        if not self.is_customer or not 0 <= self.active < len(self.items):
            return
        index = self.active
        current = list(self.items[index].media)
        saved, problems = await store_uploads(
            files, services.reviews.MAX_MEDIA - len(current)
        )
        self._edit(index, media=[*current, *saved])
        for problem in problems:
            yield rx.toast.error(problem)

    @rx.event
    def remove_media(self, index: int, position: int):
        if 0 <= index < len(self.items):
            media = list(self.items[index].media)
            if 0 <= position < len(media):
                media.pop(position)
                self._edit(index, media=media)

    @rx.event
    async def submit(self):
        if not self.is_customer:
            return
        error = await asyncio.to_thread(
            services.review_order,
            self.order_id,
            self.user_id,
            list(self.items),
            self.anonymous,
        )
        if error:
            self.error = say(self, error)
            return
        push_to_admins()
        return [
            rx.toast.success(say(self, "Thanks for your review!")),
            rx.redirect(f"/my-orders/{self.order_id}"),
        ]
