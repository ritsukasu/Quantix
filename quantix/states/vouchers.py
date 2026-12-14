"""The voucher picker dialog of the cart. It reads the cart's `voucher`, `vouchers` and `has_voucher`."""

import reflex as rx

from ..i18n import say


class VoucherPickerMixin(rx.State, mixin=True):
    voucher_open: bool = False
    voucher_draft: str = ""
    voucher_code: str = ""
    voucher_error: str = ""
    voucher_panel: bool = False

    @rx.event
    def open_vouchers(self):
        self.voucher_draft = self.voucher if self.has_voucher else ""
        self.voucher_code, self.voucher_error = "", ""
        self.voucher_open = True

    @rx.event
    def set_voucher_code(self, value: str):
        self.voucher_code = value

    @rx.event
    def set_voucher_open(self, value: bool):
        self.voucher_open = value

    @rx.event
    def draft_voucher(self, code: str):
        self.voucher_draft = "" if self.voucher_draft == code else code
        self.voucher_error = ""

    @rx.event
    def apply_voucher_code(self):
        """Type a code like on Shopee: it must be an active voucher this cart qualifies for."""
        code = self.voucher_code.strip().upper()
        if not code:
            return
        match = next((v for v in self.vouchers if v.code.upper() == code), None)
        if match is None:
            self.voucher_error = say(self, "That voucher code does not exist.")
        elif not match.eligible:
            self.voucher_error = say(self, match.reason)
        else:
            self.voucher_draft, self.voucher_code, self.voucher_error = (
                match.code,
                "",
                "",
            )

    @rx.event
    def confirm_vouchers(self):
        self.voucher = self.voucher_draft
        self.voucher_open = False

    @rx.event
    def toggle_voucher_panel(self):
        self.voucher_panel = not self.voucher_panel
