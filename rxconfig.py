import os

import reflex as rx

origins = [o for o in os.getenv("QUANTIX_ORIGINS", "").split(",") if o.strip()]

config = rx.Config(
    show_built_with_reflex=False,
    app_name="quantix",
    **({"cors_allowed_origins": origins} if origins else {}),
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(
                appearance="light", accent_color="gray", gray_color="gray", radius="medium", scaling="105%"
            )
        ),
    ],
)
