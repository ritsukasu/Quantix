import asyncio
import time

import reflex as rx

from ..i18n import LANGS, LangState, say

from .. import services

SESSION_RECHECK = 30.0
REGISTER_FIELDS = (
    "full_name", "email", "phone", "address", "city", "province", "postal_code", "new_username", "new_password",
)
FORM_FIELDS = (*REGISTER_FIELDS, "username", "password")


class AuthState(rx.State):
    user_id: int = 0
    username: str = ""
    full_name: str = ""
    role: str = ""
    avatar: str = ""
    error: str = ""
    missing: dict[str, str] = {k: "" for k in FORM_FIELDS}
    leave_open: bool = False
    email_verified: bool = True
    _token: str = ""
    _language: str = ""
    _checked: float = 0.0

    @rx.var
    def is_authenticated(self) -> bool:
        return self.user_id > 0

    @rx.var
    def is_admin(self) -> bool:
        return self.role == "admin"

    @rx.var
    def is_customer(self) -> bool:
        return self.role == "user"

    @rx.var
    def initial(self) -> str:
        return (self.full_name or self.username)[:1].upper()

    @rx.var
    def home_path(self) -> str:
        return self._home() if self.is_authenticated else "/login"

    def _home(self) -> str:
        return "/dashboard" if self.role == "admin" else "/shop"

    def _sign_in(self, identity: services.auth.Identity) -> None:
        self.user_id, self.username, self.role, self.full_name = identity
        uid = self.user_id
        self._token, profile, self.email_verified = services.common.parallel(
            lambda: services.create_session(uid),
            lambda: services.get_profile(uid),
            lambda: services.accounts.is_verified(uid),
        )
        self.avatar = profile.avatar_url
        self._language = profile.language
        self._checked = time.time()
        self.error = ""

    def _expire(self, force: bool = False):
        """Signs the visitor out when their server-side session is gone or has expired."""
        if self.user_id <= 0:
            return None
        if not force and time.time() - self._checked < SESSION_RECHECK:
            return None
        identity = services.validate_session(self._token)
        if identity is None:
            self.user_id, self.username, self.role, self.full_name = 0, "", "", ""
            self._token = ""
            return [
                rx.toast.warning(say(self, "Your session has ended. Please sign in again.")),
                rx.redirect("/login"),
            ]
        self.user_id, self.username, self.role, self.full_name = identity
        self._checked = time.time()
        return None

    async def _aexpire(self, force: bool = False):
        """_expire without freezing the server while the database answers."""
        return await asyncio.to_thread(self._expire, force)

    @rx.event
    def clear_error(self, _value: str | list[str] = ""):
        self.error = ""
        self.missing = {k: "" for k in FORM_FIELDS}

    @rx.event
    def leave_check(self, has_entries: bool):
        """Leaves straight away unless the visitor has typed something into a form."""
        if has_entries:
            self.leave_open = True
            return
        return rx.redirect("/")

    @rx.event
    def set_leave_open(self, value: bool):
        self.leave_open = value

    @rx.event
    def leave_now(self):
        self.leave_open = False
        return rx.redirect("/")

    def _check_required(self, form: dict[str, str], names: tuple[str, ...]) -> bool:
        blank = {n: (form.get(n, "").strip() == "") for n in names}
        message = say(self, "This field is required.")
        self.missing = {**self.missing, **{n: (message if b else "") for n, b in blank.items()}}
        if any(blank.values()):
            self.error = say(self, "Please fill in the highlighted fields.")
            return False
        return True

    @rx.event
    def clear_field(self, name: str, _value: str = ""):
        if self.missing.get(name):
            self.missing = {**self.missing, name: ""}

    async def _apply_language(self) -> None:
        """Signed-in visitors get their own saved language; first sign-in saves the one they were using."""
        lang = await self.get_state(LangState)
        if self._language in LANGS:
            lang.lang = self._language
        else:
            self._language = lang.lang if lang.lang in LANGS else "en"
            await asyncio.to_thread(services.set_language, self.user_id, self._language)

    @rx.event
    async def login(self, form: dict[str, str]):
        if not self._check_required(form, ("username", "password")):
            return
        try:
            identity = await asyncio.to_thread(
                services.authenticate, form.get("username", ""), form.get("password", "")
            )
        except services.AuthLocked as locked:
            self.error = say(self, str(locked))
            return
        if identity is None:
            self.error = say(self, "Invalid username or password.")
            return
        await asyncio.to_thread(self._sign_in, identity)
        await self._apply_language()
        return rx.redirect(self._home())

    @rx.event
    async def register(self, form: dict[str, str]):
        username, password = form.get("new_username", ""), form.get("new_password", "")
        if not self._check_required(form, REGISTER_FIELDS):
            return
        if error := await asyncio.to_thread(services.create_user, username, password, form):
            self.error = say(self, error)
            return
        await asyncio.to_thread(lambda: self._sign_in(services.authenticate(username, password)))
        await self._apply_language()
        return [
            rx.toast.success(say(self, "Account created. Welcome to Quantix!") + " @" + username.strip().lower()),
            rx.redirect("/shop"),
        ]

    @rx.event
    async def logout(self):
        token = self._token
        self.reset()
        (await self.get_state(LangState)).lang = "en"
        yield rx.redirect("/login")
        await asyncio.to_thread(services.revoke_session, token)

    @rx.event
    async def guard_guest(self):
        if (ended := await self._aexpire()) is not None:
            return ended
        if self.is_authenticated:
            return rx.redirect(self._home())

    @rx.event
    async def guard_authenticated(self):
        if (ended := await self._aexpire()) is not None:
            return ended
        if not self.is_authenticated:
            return rx.redirect("/login")

    @rx.event
    async def guard_admin(self):
        if (ended := await self._aexpire()) is not None:
            return ended
        if not self.is_authenticated:
            return rx.redirect("/login")
        if not self.is_admin:
            return rx.redirect("/shop")

    @rx.event
    async def guard_customer(self):
        if (ended := await self._aexpire()) is not None:
            return ended
        if not self.is_authenticated:
            return rx.redirect("/login")
        if not self.is_customer:
            return rx.redirect("/dashboard")


async def bg_session(state) -> tuple[bool, list | None]:
    """Session check for background pollers: the database is asked without holding the state lock,
    so a click is never queued behind a slow poll. Returns (signed_in, events_if_session_ended)."""
    async with state:
        if state.user_id <= 0:
            return False, None
        if time.time() - state._checked < SESSION_RECHECK:
            return True, None
        token = state._token
    identity = await asyncio.to_thread(services.validate_session, token)
    async with state:
        if state._token != token:
            return False, None
        if identity is None:
            state.user_id, state.username, state.role, state.full_name = 0, "", "", ""
            state._token = ""
            return False, [
                rx.toast.warning(say(state, "Your session has ended. Please sign in again.")),
                rx.redirect("/login"),
            ]
        state.user_id, state.username, state.role, state.full_name = identity
        state._checked = time.time()
    return True, None
