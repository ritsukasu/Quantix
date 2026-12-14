import asyncio

import reflex as rx

from .. import services
from ..health import DatabaseBusy
from ..i18n import say
from ..schemas import PaymentOption
from .auth import AuthState
from .shop import ShopState
from .sync import push_to_admins


class CheckoutState(AuthState):
    payment: str = "cod"
    note: str = ""
    address: dict[str, str] = {}
    address_draft: dict[str, str] = {}
    address_open: bool = False
    address_error: str = ""
    placing: bool = False

    @rx.var(cache=True)
    def address_summary(self) -> str:
        a = self.address
        return f"{a.get('address', '')}, {a.get('city', '')}, {a.get('province', '')} {a.get('postal_code', '')}"

    @rx.var(cache=True)
    def address_ready(self) -> bool:
        return services.validate_address(self.address) is None

    @rx.var(cache=True)
    def payment_options(self) -> list[PaymentOption]:
        return list(services.PAYMENT_OPTIONS)

    @rx.event
    async def prepare(self):
        if not self.is_customer:
            return
        profile = await asyncio.to_thread(services.get_profile, self.user_id)
        shop = await self.get_state(ShopState)
        shop.ship_province = profile.province
        self.address = {
            "full_name": profile.full_name,
            "phone": profile.phone,
            "address": profile.address,
            "city": profile.city,
            "province": profile.province,
            "postal_code": profile.postal_code,
        }
        self.payment, self.note, self.placing = "cod", "", False

    @rx.event
    def set_payment(self, value: str):
        self.payment = value

    @rx.event
    def set_note(self, value: str):
        self.note = value[:200]

    @rx.event
    def set_address_open(self, value: bool):
        self.address_open = value
        if value:
            self.address_draft, self.address_error = dict(self.address), ""

    @rx.event
    async def save_address(self, form: dict[str, str]):
        if error := services.validate_address(form):
            self.address_error = error
            return
        self.address = {k: form.get(k, "").strip() for k in self.address}
        self.address_open = False
        shop = await self.get_state(ShopState)
        shop.ship_province = self.address["province"]
        return rx.toast.success(
            say(self, "Delivery address updated for this order."), duration=2000
        )

    @rx.event
    async def place_order(self):
        if not self.is_customer or self.placing:
            return
        shop = await self.get_state(ShopState)
        if not shop._chosen():
            return rx.redirect("/cart")
        self.placing = True
        voucher = shop.voucher if shop._discount() > 0 else ""
        try:
            order_id, code = await asyncio.to_thread(
                services.place_order,
                self.user_id,
                {int(k): v for k, v in shop._chosen().items()},
                self.payment,
                self.address,
                self.note,
                voucher,
            )
        except DatabaseBusy as error:
            self.placing = False
            return rx.toast.warning(str(error), id="db-busy", duration=6000)
        except services.OrderError as error:
            self.placing = False
            await asyncio.to_thread(shop._refresh)
            return rx.toast.error(say(self, str(error)))
        shop.cart = {k: q for k, q in shop.cart.items() if k in shop.skipped}
        shop.skipped, shop.voucher = [], ""
        push_to_admins()
        self.placing = False
        return rx.redirect(f"/order-placed/{order_id}")
