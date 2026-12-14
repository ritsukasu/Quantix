"""Reflex wrappers for the React libraries bundled in assets/qx-react.jsx."""

import reflex as rx

LIBS = [
    "framer-motion@11.11.17",
    "react-virtuoso@4.12.0",
    "@dnd-kit/core@6.1.0",
    "@dnd-kit/sortable@8.0.0",
    "@dnd-kit/utilities@3.2.2",
    "react-medium-image-zoom@5.2.10",
]


class _Local(rx.Component):
    library = "$/public/qx-react"
    lib_dependencies: list[str] = LIBS


class Motion(_Local):
    """Spring fade-and-rise entrance (framer-motion)."""

    tag = "Motion"
    delay: rx.Var[int | float]
    y: rx.Var[int]
    scale: rx.Var[int | float]


class VirtualList(_Local):
    """Window-virtualized list (react-virtuoso): only visible rows are mounted."""

    tag = "VirtualList"
    row_gap: rx.Var[int]


class SortableStrip(_Local):
    """Drag-to-reorder strip (dnd-kit). `items` are row ids; `on_reorder` receives the new order."""

    tag = "SortableStrip"
    items: rx.Var[list[str]]
    on_reorder: rx.EventHandler[lambda order: [order]]


class ZoomBox(_Local):
    """Click-to-zoom wrapper for images (react-medium-image-zoom)."""

    tag = "ZoomBox"


motion = Motion.create
virtual_list = VirtualList.create
sortable_strip = SortableStrip.create
zoom_box = ZoomBox.create
