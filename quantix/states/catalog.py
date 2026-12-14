"""Storefront catalogue: the product list, search box and category filter."""

import json

import reflex as rx

from .. import product_names, services
from ..schemas import ProductView
from .auth import AuthState


class CatalogState(AuthState):
    _products: list[ProductView] = []

    search_history: str = rx.LocalStorage("[]", name="quantix_search")

    search_open: bool = False

    query: str = ""

    category: str = "All"

    @rx.var(cache=True)
    def categories(self) -> list[str]:
        return ["All", *sorted({p.category for p in self._products})]

    @rx.var(cache=True)
    def visible(self) -> list[ProductView]:
        needle = self.query.lower()
        return [
            p
            for p in self._products
            if self.category in ("All", p.category)
            and needle in product_names.haystack(p.name)
        ]

    @rx.var(cache=True)
    def recent_searches(self) -> list[str]:
        try:
            terms = json.loads(self.search_history)
        except ValueError:
            return []
        return [t for t in terms if isinstance(t, str)][:8]

    @rx.var(cache=True)
    def suggestions(self) -> list[str]:
        needle = self.query.strip().lower()
        if not needle:
            return []
        names = [
            p.name for p in self._products if needle in product_names.haystack(p.name)
        ]
        return names[:6]

    @rx.var(cache=True)
    def show_search_panel(self) -> bool:
        return self.search_open and (
            len(self.recent_searches) > 0 or len(self.suggestions) > 0
        )

    def _remember(self, term: str):
        term = term.strip()
        if not term:
            return
        kept = [t for t in self.recent_searches if t.lower() != term.lower()]
        self.search_history = json.dumps([term, *kept][:8])

    @rx.event
    def open_search(self):
        self.search_open = True

    @rx.event
    def close_search(self):
        self.search_open = False

    @rx.event
    def choose_search(self, term: str):
        self.query = term
        self._remember(term)
        self.search_open = False
        return rx.redirect("/shop")

    @rx.event
    def forget_search(self, term: str):
        self.search_history = json.dumps([t for t in self.recent_searches if t != term])

    @rx.event
    def clear_searches(self):
        self.search_history = "[]"

    @rx.event
    def search_key(self, key: str):
        if key == "Enter":
            self._remember(self.query)
            self.search_open = False
            return rx.redirect("/shop")
        if key == "Escape":
            self.search_open = False

    @rx.event
    def set_query(self, value: str):
        self.query = value

    @rx.event
    def reset_search(self):
        if self.query or self.search_open:
            self.query = ""
            self.search_open = False

    @rx.event
    def set_category(self, value: str):
        self.category = value

    def _load_products(self) -> None:
        self._products = services.list_products(active_only=True)
