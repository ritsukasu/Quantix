import asyncio

import reflex as rx

from .. import services
from ..i18n import say
from ..schemas import ProfileView
from .auth import AuthState
from .base import LiveMixin, offload


class ProfileState(LiveMixin, AuthState):
    profile: ProfileView = ProfileView()
    form_error: str = ""
    password_error: str = ""
    uploading: bool = False
    section: str = "profile"

    @rx.var(cache=True)
    def genders(self) -> list[str]:
        return list(services.GENDERS)

    def _refresh(self) -> None:
        if self.is_customer:
            self.profile = services.get_profile(self.user_id)

    @rx.event
    async def tick(self, _timestamp: str):
        if (ended := await self._aexpire()) is not None:
            return ended

    @rx.event
    def set_section(self, value: str):
        self.section = value
        self.form_error = self.password_error = ""

    @rx.event
    @offload
    def save(self, form: dict[str, str]):
        if not self.is_customer:
            return
        current = self.profile
        form = {
            "full_name": current.full_name,
            "email": current.email,
            "phone": current.phone,
            "gender": current.gender,
            "birthdate": current.birthdate,
            "address": current.address,
            "city": current.city,
            "province": current.province,
            "postal_code": current.postal_code,
            **form,
        }
        if error := services.update_profile(self.user_id, form):
            self.form_error = error
            return
        self.form_error = ""
        self.full_name = form.get("full_name", "").strip()
        self.email_verified = services.accounts.is_verified(self.user_id)
        self._refresh()
        return rx.toast.success(say(self, "Profile saved."))

    @rx.event
    @offload
    def change_password(self, form: dict[str, str]):
        if not self.is_customer:
            return
        error = services.change_password(
            self.user_id,
            form.get("current", ""),
            form.get("new", ""),
            form.get("confirm", ""),
        )
        if error:
            self.password_error = error
            return
        services.revoke_others(self.user_id, self._token)
        self.password_error = ""
        return [
            rx.toast.success(
                say(self, "Password updated. Other devices were signed out.")
            ),
            rx.clear_selected_files("avatar"),
        ]

    @rx.event
    async def upload_avatar(self, files: list[rx.UploadFile]):
        if not self.is_customer or not files:
            return
        try:
            url = await asyncio.to_thread(
                services.save_avatar, self.user_id, await files[0].read()
            )
        except ValueError as error:
            return rx.toast.error(say(self, str(error)))
        await asyncio.to_thread(services.set_avatar, self.user_id, url)
        self.avatar = url
        await asyncio.to_thread(self._refresh)
        return [
            rx.toast.success(say(self, "Profile picture updated.")),
            rx.clear_selected_files("avatar"),
        ]

    @rx.event
    @offload
    def remove_avatar(self):
        if self.is_customer:
            services.set_avatar(self.user_id, "")
            self.avatar = ""
            self._refresh()
