import pytest

from quantix.i18n import LANGS, TEXT
from quantix.i18n_notices import NOTICES, localize


def test_every_notice_has_all_languages_and_matching_placeholders():
    for row in NOTICES:
        assert len(row) == len(LANGS)
        slots = {f"{{{i}}}" for i in range(3) if f"{{{i}}}" in row[0]}
        for text in row[1:]:
            assert {s for s in slots if s in text} == slots, row[0]


@pytest.mark.parametrize(
    "text,lang,expected",
    [
        ("Order QX123 delivered", "es", "Pedido QX123 entregado"),
        ("Order QX123 shipped out", "fil", "Naipadala na ang order QX123"),
        ("Handed to LBC Express", "ja", "LBC Express に引き渡しました"),
        ("Now \u20b92,099, down from \u20b92,999.", "zh", "现价 \u20b92,099，原价 \u20b92,999。"),
        ("Confirm once you have received it.", "ko", "받으셨다면 수령 확인을 눌러 주세요."),
        ("From Joseph Joestar \u00b7 \u20b915,069.00", "es", "De Joseph Joestar \u00b7 \u20b915,069.00"),
        ("Order QX123 delivered", "en", "Order QX123 delivered"),
        ("Something unknown from an admin", "es", "Something unknown from an admin"),
    ],
)
def test_localize(text, lang, expected):
    assert localize(text, TEXT, lang) == expected
