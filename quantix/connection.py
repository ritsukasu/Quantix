"""Reconnecting pill and database notice shown on every page."""

import reflex as rx
from reflex_components_core.core.banner import has_too_many_connection_errors

from . import health


class HealthState(rx.State):
    """Mirrors the database failsafe (health.py) so every page can show one honest notice."""

    db_status: str = "ok"

    @rx.event
    def check(self, _timestamp: str = ""):
        current = health.status()
        if current != self.db_status:
            self.db_status = current


def database_notice() -> rx.Component:
    return rx.fragment(
        rx.moment(interval=4000, on_change=HealthState.check, display="none"),
        rx.cond(
            HealthState.db_status != "ok",
            rx.box(
                rx.box(class_name="conn-dot warn"),
                rx.cond(
                    HealthState.db_status == "down",
                    rx.fragment(
                        rx.text(
                            "Quantix can't reach its database.",
                            size="2",
                            weight="medium",
                        ),
                        rx.text(
                            "Showing saved data. It reconnects by itself.",
                            size="2",
                            class_name="conn-sub",
                        ),
                    ),
                    rx.fragment(
                        rx.text(
                            "The database is slow right now.", size="2", weight="medium"
                        ),
                        rx.text(
                            "Showing your last loaded data.",
                            size="2",
                            class_name="conn-sub",
                        ),
                    ),
                ),
                class_name="db-notice",
                role="status",
                aria_live="polite",
            ),
        ),
    )


def connection_notice() -> rx.Component:
    return rx.fragment(database_notice(), _reconnecting())


def _reconnecting() -> rx.Component:
    return rx.cond(
        has_too_many_connection_errors,
        rx.box(
            rx.box(class_name="conn-dot"),
            rx.text("Reconnecting to Quantix…", size="2", weight="medium"),
            rx.text("Your cart and orders are safe.", size="2", class_name="conn-sub"),
            class_name="conn-notice",
            role="status",
            aria_live="polite",
        ),
    )
