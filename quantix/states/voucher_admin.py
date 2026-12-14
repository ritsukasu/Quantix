"""Creating, pausing and limiting vouchers on the promotions screen. Needs the host state's `_refresh`."""

import reflex as rx

from .. import services
from ..i18n import say
from .base import offload


class VoucherAdminMixin(rx.State, mixin=True):
    v_kind: str = "fixed"
    v_error: str = ""
    v_form_open: bool = False
    limit_id: int = 0
    limit_per: str = "1"
    limit_quota: str = "0"
    limit_error: str = ""

    @rx.event
    def set_v_kind(self, value: str):
        self.v_kind = value

    @rx.event
    @offload
    def add_voucher(self, form: dict[str, str]):
        if not self.is_admin:
            return
        error = services.promotions.save_voucher(
            form.get("code", ""),
            form.get("title", ""),
            self.v_kind,
            form.get("value", ""),
            form.get("min_spend", ""),
            form.get("cap", ""),
            form.get("uses", "1"),
            form.get("quota", "0"),
        )
        self.v_error = error
        if error:
            return
        self._refresh()
        return rx.toast.success(say(self, "Voucher created. Customers were notified."))

    @rx.event
    def set_limit_per(self, value: str):
        self.limit_per = value

    @rx.event
    def set_limit_quota(self, value: str):
        self.limit_quota = value

    @rx.event
    def open_limits(self, voucher_id: int):
        row = next((v for v in self.vouchers if v.id == voucher_id), None)
        if row:
            self.limit_id, self.limit_per, self.limit_quota, self.limit_error = (
                row.id,
                str(row.per_user),
                str(row.quota),
                "",
            )

    @rx.event
    def close_limits(self, _open: bool = False):
        self.limit_id = 0

    @rx.event
    @offload
    def save_limits(self, form: dict[str, str]):
        if not self.is_admin or not self.limit_id:
            return
        try:
            per_user, quota = (
                int(form.get("per_user") or 1),
                int(form.get("quota") or 0),
            )
        except ValueError:
            self.limit_error = "Use whole numbers."
            return
        self.limit_error = services.vouchers.set_limits(self.limit_id, per_user, quota)
        if self.limit_error:
            return
        self.limit_id = 0
        self._refresh()
        return rx.toast.success(say(self, "Voucher limits saved."))

    @rx.event
    @offload
    def grant_uses(self, form: dict[str, str]):
        if not self.is_admin or not self.limit_id:
            return
        try:
            extra = int(form.get("extra") or 0)
        except ValueError:
            self.limit_error = "Use a whole number."
            return
        self.limit_error = services.vouchers.grant_uses(
            self.limit_id, form.get("username", ""), extra
        )
        if self.limit_error:
            return
        return rx.toast.success(say(self, "Extra uses saved for that customer."))

    @rx.event
    def toggle_v_form(self):
        self.v_form_open = not self.v_form_open

    @rx.event
    @offload
    def toggle_voucher(self, voucher_id: int):
        if self.is_admin:
            services.promotions.toggle_voucher(voucher_id)
            self._refresh()

    @rx.event
    @offload
    def delete_voucher(self, voucher_id: int):
        if self.is_admin:
            services.promotions.delete_voucher(voucher_id)
            self._refresh()
