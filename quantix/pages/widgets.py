import reflex as rx

from ..i18n import T


class _Reveal(rx.ComponentState):
    visible: bool = False

    @rx.event
    def toggle(self):
        self.visible = not self.visible

    @classmethod
    def get_component(cls, name: str, placeholder: str = "", **props) -> rx.Component:
        return rx.box(
            rx.input(
                name=name,
                placeholder=placeholder,
                type=rx.cond(cls.visible, "text", "password"),
                size=props.pop("size", "3"),
                width="100%",
                required=props.pop("required", True),
                auto_complete=props.pop(
                    "auto_complete",
                    "new-password"
                    if name in ("new", "confirm")
                    else "current-password",
                ),
                **props,
            ),
            rx.icon_button(
                rx.cond(
                    cls.visible, rx.icon("eye-off", size=17), rx.icon("eye", size=17)
                ),
                type="button",
                variant="ghost",
                color_scheme="gray",
                aria_label=rx.cond(cls.visible, T("Hide password"), T("Show password")),
                on_click=cls.toggle,
                class_name="eye-btn",
            ),
            class_name="pw-wrap",
        )


password_input = _Reveal.create
