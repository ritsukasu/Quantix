import os

os.environ.setdefault("QUANTIX_ALLOW_SQLITE", "1")

import collections
import re

from quantix.catalog_seed import COLORS, PRODUCTS


def test_catalog_is_36_with_balanced_categories():
    assert len(PRODUCTS) == 36
    assert len({p.sku for p in PRODUCTS}) == 36
    counts = collections.Counter(p.category for p in PRODUCTS)
    assert counts == {"Audio": 12, "Keyboards": 11, "Gaming Mice": 11, "Wearables": 2}


def test_every_title_and_description_names_its_colour():
    assert set(COLORS) == {p.sku for p in PRODUCTS}
    for p in PRODUCTS:
        colour = COLORS[p.sku]
        assert re.search(rf"\({re.escape(colour)}\)$", p.name), p.name
        assert f"Colour: {colour}" in p.description, p.sku


def test_prices_and_stock_levels_make_sense():
    for p in PRODUCTS:
        assert p.price > 0 and p.stock >= 0
        assert 0 < p.low < p.high
        assert p.compare_at == 0 or p.compare_at > p.price


def test_colour_is_read_from_the_title():
    from quantix.services.catalog import colour_of

    assert colour_of("Bose QuietComfort Ultra Headphones (2nd Gen) (Olive Green)") == "Olive Green"
    assert colour_of("JBL Flip 7 Portable Waterproof Bluetooth Speaker (Black and Orange)") == "Black and Orange"
    assert colour_of("Bose SoundLink Flex (2nd Gen)") == ""
    assert colour_of("Plain name") == ""
    assert all(colour_of(p.name) == COLORS[p.sku] for p in PRODUCTS)
