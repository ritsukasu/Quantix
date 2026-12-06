import hashlib
import hmac
import os
import secrets

_ITERATIONS = 200_000


def _digest(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _ITERATIONS).hex()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    return f"{salt}${_digest(password, salt)}"


def verify_password(password: str, stored: str) -> bool:
    salt, _, digest = stored.partition("$")
    return hmac.compare_digest(_digest(password, salt), digest)


class SecurityHeaders:
    """ASGI middleware: boring, standard browser protections on every backend response."""

    HEADERS = (
        (b"x-content-type-options", b"nosniff"),
        (b"x-frame-options", b"DENY"),
        (b"referrer-policy", b"strict-origin-when-cross-origin"),
        (b"permissions-policy", b"camera=(), microphone=(), geolocation=(), payment=()"),
        (b"cross-origin-opener-policy", b"same-origin"),
    )
    API_CSP = b"default-src 'none'; frame-ancestors 'none'"
    PAGE_CSP = b"frame-ancestors 'none'"

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        secure = dict(scope.get("headers") or []).get(b"x-forwarded-proto") == b"https"

        async def add_headers(message):
            if message["type"] == "http.response.start":
                present = {k.lower() for k, _ in message.get("headers", [])}
                extra = [h for h in self.HEADERS if h[0] not in present]
                kind = dict(message.get("headers", [])).get(b"content-type", b"")
                data = kind.startswith((b"application/json", b"text/plain"))
                extra.append((b"content-security-policy", self.API_CSP if data else self.PAGE_CSP))
                if secure:
                    extra.append((b"strict-transport-security", b"max-age=31536000; includeSubDomains"))
                message["headers"] = [*message.get("headers", []), *extra]
            await send(message)

        await self.app(scope, receive, add_headers)


def content_security_policy() -> str:
    import reflex as rx

    api = rx.config.get_config().api_url.rstrip("/")
    ws = api.replace("https://", "wss://").replace("http://", "ws://")
    extra = os.getenv("QUANTIX_CSP_CONNECT", "").split()
    connect = " ".join(["'self'", api, ws, *extra])
    return "; ".join(
        (
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'",
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
            "font-src 'self' data: https://fonts.gstatic.com",
            f"img-src 'self' data: blob: https: {api}",
            f"media-src 'self' blob: https: {api}",
            f"connect-src {connect}",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
        )
    )
