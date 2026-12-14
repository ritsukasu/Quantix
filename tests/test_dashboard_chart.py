import os

os.environ.setdefault("QUANTIX_ALLOW_SQLITE", "1")

from quantix.product_names import chart_label as _label


def test_chart_label_drops_the_colour_and_keeps_names_short():
    assert _label("Apple AirPods Pro 3 (White)") == "Apple AirPods Pro 3"
    long = _label("ASUS ROG Strix Scope II 96 Wireless Gaming Keyboard (Black)")
    assert len(long) <= 21 and long.endswith("\u2026")
    assert _label("Logitech G502") == "Logitech G502"
