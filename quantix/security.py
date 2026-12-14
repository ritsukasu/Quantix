import hashlib
import hmac
import os
import re
import secrets

_ITERATIONS = 200_000


def _digest(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), _ITERATIONS
    ).hex()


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
        (
            b"permissions-policy",
            b"camera=(), microphone=(), geolocation=(), payment=()",
        ),
        (b"cross-origin-opener-policy", b"same-origin"),
    )
    API_CSP = b"default-src 'none'; frame-ancestors 'none'"
    PAGE_CSP = (
        "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; "
        "img-src 'self' data: blob: https:; media-src 'self' blob: https:; connect-src 'self'{origins}{extra}; "
        "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
    )
    EXTRA_CONNECT = os.getenv("QUANTIX_CSP_CONNECT", "")

    def __init__(self, app):
        from starlette.middleware.gzip import GZipMiddleware

        self.app = GZipMiddleware(app, minimum_size=1024, compresslevel=5)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        scope = {
            **scope,
            "extensions": {
                k: v
                for k, v in (scope.get("extensions") or {}).items()
                if k != "http.response.pathsend"
            },
        }
        secure = dict(scope.get("headers") or []).get(b"x-forwarded-proto") == b"https"
        hashed = scope.get("path", "").startswith("/assets/")
        request_headers = dict(scope.get("headers") or [])
        host = request_headers.get(b"host", b"").decode("latin-1")
        if not re.fullmatch(r"[A-Za-z0-9.\-:\[\]]{1,255}", host):
            host = ""
        secure_page = secure or scope.get("scheme") == "https"
        origins = (
            f" {'https' if secure_page else 'http'}://{host} {'wss' if secure_page else 'ws'}://{host}"
            if host
            else ""
        )
        page_csp = self.PAGE_CSP.format(
            origins=origins, extra=f" {self.EXTRA_CONNECT}".rstrip()
        ).encode()

        async def add_headers(message):
            if message["type"] == "http.response.start":
                present = {k.lower() for k, _ in message.get("headers", [])}
                extra = [h for h in self.HEADERS if h[0] not in present]
                kind = dict(message.get("headers", [])).get(b"content-type", b"")
                data = kind.startswith((b"application/json", b"text/plain"))
                extra.append(
                    (b"content-security-policy", self.API_CSP if data else page_csp)
                )
                if hashed and b"cache-control" not in present:
                    extra.append(
                        (b"cache-control", b"public, max-age=31536000, immutable")
                    )
                if secure:
                    extra.append(
                        (
                            b"strict-transport-security",
                            b"max-age=31536000; includeSubDomains",
                        )
                    )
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
