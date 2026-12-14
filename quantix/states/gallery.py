import reflex as rx

from ..schemas import ProductView


class GalleryMixin(rx.State, mixin=True):
    """Photo carousel for the product detail page."""

    product: ProductView = ProductView()
    photo: int = 0

    @rx.var(cache=True)
    def current_photo(self) -> str:
        images = self.product.images
        return images[min(self.photo, len(images) - 1)] if images else ""

    @rx.var(cache=True)
    def photo_label(self) -> str:
        return f"{min(self.photo, max(len(self.product.images) - 1, 0)) + 1} / {max(len(self.product.images), 1)}"

    @rx.event
    def set_photo(self, index: int):
        self.photo = index

    @rx.event
    def step_photo(self, delta: int):
        total = max(len(self.product.images), 1)
        self.photo = (self.photo + delta) % total
