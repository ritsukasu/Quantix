"""Product names in the shopper's language. Brand and model stay as written; only the product type and colour are translated."""

LANGS = ("fil", "ko", "ja", "zh", "es")

KINDS = {
    "": ("", "", "", "", ""),
    "Wireless Gaming Mouse": (
        "Wireless na Gaming Mouse",
        "무선 게이밍 마우스",
        "ワイヤレスゲーミングマウス",
        "无线游戏鼠标",
        "Ratón Gaming Inalámbrico",
    ),
    "Wireless RGB Gaming Mouse": (
        "Wireless na RGB Gaming Mouse",
        "무선 RGB 게이밍 마우스",
        "ワイヤレスRGBゲーミングマウス",
        "无线RGB游戏鼠标",
        "Ratón Gaming Inalámbrico RGB",
    ),
    "RGB MMO Laser Wired Gaming Mouse": (
        "Wired na RGB MMO Laser Gaming Mouse",
        "유선 RGB MMO 레이저 게이밍 마우스",
        "有線RGB MMOレーザーゲーミングマウス",
        "有线RGB MMO激光游戏鼠标",
        "Ratón Gaming Láser RGB MMO con Cable",
    ),
    "RGB Gaming Wired Mouse": (
        "Wired na RGB Gaming Mouse",
        "유선 RGB 게이밍 마우스",
        "有線RGBゲーミングマウス",
        "有线RGB游戏鼠标",
        "Ratón Gaming RGB con Cable",
    ),
    "RGB Wired Gaming Mouse": (
        "Wired na RGB Gaming Mouse",
        "유선 RGB 게이밍 마우스",
        "有線RGBゲーミングマウス",
        "有线RGB游戏鼠标",
        "Ratón Gaming RGB con Cable",
    ),
    "Wired Gaming Mouse": (
        "Wired na Gaming Mouse",
        "유선 게이밍 마우스",
        "有線ゲーミングマウス",
        "有线游戏鼠标",
        "Ratón Gaming con Cable",
    ),
    "Lightweight RGB Gaming Mouse": (
        "Magaan na RGB Gaming Mouse",
        "초경량 RGB 게이밍 마우스",
        "軽量RGBゲーミングマウス",
        "轻量RGB游戏鼠标",
        "Ratón Gaming RGB Ligero",
    ),
    "Wireless Performance Mouse": (
        "Wireless na Performance Mouse",
        "무선 퍼포먼스 마우스",
        "ワイヤレスパフォーマンスマウス",
        "无线高性能鼠标",
        "Ratón Inalámbrico de Alto Rendimiento",
    ),
    "Custom Mechanical Keyboard": (
        "Custom na Mechanical Keyboard",
        "커스텀 기계식 키보드",
        "カスタムメカニカルキーボード",
        "定制机械键盘",
        "Teclado Mecánico Personalizado",
    ),
    "Wireless Mechanical Keyboard": (
        "Wireless na Mechanical Keyboard",
        "무선 기계식 키보드",
        "ワイヤレスメカニカルキーボード",
        "无线机械键盘",
        "Teclado Mecánico Inalámbrico",
    ),
    "Hot-swappable Wireless Mechanical Keyboard": (
        "Hot-swappable na Wireless Mechanical Keyboard",
        "핫스왑 무선 기계식 키보드",
        "ホットスワップ対応ワイヤレスメカニカルキーボード",
        "热插拔无线机械键盘",
        "Teclado Mecánico Inalámbrico Hot-swap",
    ),
    "Ultra-slim Wireless Mechanical Keyboard": (
        "Ultra-slim na Wireless Mechanical Keyboard",
        "초슬림 무선 기계식 키보드",
        "超薄型ワイヤレスメカニカルキーボード",
        "超薄无线机械键盘",
        "Teclado Mecánico Inalámbrico Ultradelgado",
    ),
    "Compact 65% Wireless Mechanical Keyboard": (
        "Compact na 65% Wireless Mechanical Keyboard",
        "컴팩트 65% 무선 기계식 키보드",
        "コンパクト65%ワイヤレスメカニカルキーボード",
        "紧凑65%无线机械键盘",
        "Teclado Mecánico Inalámbrico Compacto 65%",
    ),
    "Wireless Full-Size Mechanical Keyboard": (
        "Wireless na Full-Size Mechanical Keyboard",
        "무선 풀사이즈 기계식 키보드",
        "ワイヤレスフルサイズメカニカルキーボード",
        "无线全尺寸机械键盘",
        "Teclado Mecánico Inalámbrico Tamaño Completo",
    ),
    "Wireless Gaming Keyboard": (
        "Wireless na Gaming Keyboard",
        "무선 게이밍 키보드",
        "ワイヤレスゲーミングキーボード",
        "无线游戏键盘",
        "Teclado Gaming Inalámbrico",
    ),
    "Barebones Mechanical Keyboard": (
        "Barebones na Mechanical Keyboard",
        "베어본 기계식 키보드",
        "ベアボーンメカニカルキーボード",
        "准系统机械键盘",
        "Teclado Mecánico Barebone",
    ),
    "Gaming Keyboard": (
        "Gaming Keyboard",
        "게이밍 키보드",
        "ゲーミングキーボード",
        "游戏键盘",
        "Teclado Gaming",
    ),
    "RGB Mechanical Gaming Keyboard": (
        "RGB na Mechanical Gaming Keyboard",
        "RGB 기계식 게이밍 키보드",
        "RGBメカニカルゲーミングキーボード",
        "RGB机械游戏键盘",
        "Teclado Mecánico Gaming RGB",
    ),
    "Wireless Noise Cancelling Headphones": (
        "Wireless na Noise Cancelling Headphones",
        "무선 노이즈 캔슬링 헤드폰",
        "ワイヤレスノイズキャンセリングヘッドホン",
        "无线降噪耳机",
        "Auriculares Inalámbricos con Cancelación de Ruido",
    ),
    "Headphones": ("Headphones", "헤드폰", "ヘッドホン", "耳机", "Auriculares"),
    "Gaming Headset": (
        "Gaming Headset",
        "게이밍 헤드셋",
        "ゲーミングヘッドセット",
        "游戏耳麦",
        "Auriculares Gaming",
    ),
    "Portable Waterproof Bluetooth Speaker": (
        "Portable na Waterproof Bluetooth Speaker",
        "휴대용 방수 블루투스 스피커",
        "ポータブル防水Bluetoothスピーカー",
        "便携防水蓝牙音箱",
        "Altavoz Bluetooth Portátil Resistente al Agua",
    ),
    "Portable Waterproof Speaker": (
        "Portable na Waterproof Speaker",
        "휴대용 방수 스피커",
        "ポータブル防水スピーカー",
        "便携防水音箱",
        "Altavoz Portátil Resistente al Agua",
    ),
    "Ultra-portable Waterproof Speaker": (
        "Ultra-portable na Waterproof Speaker",
        "초경량 방수 스피커",
        "超ポータブル防水スピーカー",
        "超便携防水音箱",
        "Altavoz Ultraportátil Resistente al Agua",
    ),
    "Bluetooth Speaker": (
        "Bluetooth Speaker",
        "블루투스 스피커",
        "Bluetoothスピーカー",
        "蓝牙音箱",
        "Altavoz Bluetooth",
    ),
    "Party Speaker": (
        "Party Speaker",
        "파티 스피커",
        "パーティースピーカー",
        "派对音箱",
        "Altavoz de Fiesta",
    ),
    "GPS Running Smartwatch": (
        "GPS Running Smartwatch",
        "GPS 러닝 스마트워치",
        "GPSランニングスマートウォッチ",
        "GPS跑步智能手表",
        "Reloj Inteligente GPS para Correr",
    ),
    "GPS Smartwatch": (
        "GPS Smartwatch",
        "GPS 스마트워치",
        "GPSスマートウォッチ",
        "GPS智能手表",
        "Reloj Inteligente GPS",
    ),
}

COLORS = {
    "Black": ("Itim", "블랙", "ブラック", "黑色", "Negro"),
    "White": ("Puti", "화이트", "ホワイト", "白色", "Blanco"),
    "Carbon Black": (
        "Carbon na Itim",
        "카본 블랙",
        "カーボンブラック",
        "碳黑色",
        "Negro Carbón",
    ),
    "Graphite": ("Graphite", "그래파이트", "グラファイト", "石墨灰", "Grafito"),
    "Olive Green": (
        "Olive Green",
        "올리브 그린",
        "オリーブグリーン",
        "橄榄绿",
        "Verde Oliva",
    ),
    "Camo": ("Camo", "카모", "カモ", "迷彩", "Camuflaje"),
    "Blue": ("Asul", "블루", "ブルー", "蓝色", "Azul"),
    "Blue Dusk": (
        "Blue Dusk",
        "블루 더스크",
        "ブルーダスク",
        "暮光蓝",
        "Azul Crepúsculo",
    ),
    "Black and Orange": (
        "Itim at Kahel",
        "블랙 앤 오렌지",
        "ブラック＆オレンジ",
        "黑橙色",
        "Negro y Naranja",
    ),
}

# brand and model, product type, specs kept as written, colour
CATALOG = (
    ("Logitech G PRO X SUPERLIGHT 2", "Wireless Gaming Mouse", "", "White"),
    ("Logitech G502 X PLUS LIGHTSPEED", "Wireless RGB Gaming Mouse", "", "Black"),
    ("ASUS ROG Harpe II Ace", "Wireless Gaming Mouse", "", "Black"),
    ("Glorious Model O 2", "Wireless Gaming Mouse", "", "White"),
    ("Redragon Impact M908", "RGB MMO Laser Wired Gaming Mouse", "", "Black"),
    (
        "Keychron Q1",
        "Custom Mechanical Keyboard",
        "(QMK, Gateron G Pro Red)",
        "Carbon Black",
    ),
    ("Keychron K8 Pro QMK/VIA", "Wireless Mechanical Keyboard", "", "Black"),
    ("Keychron K2", "Hot-swappable Wireless Mechanical Keyboard", "", "Black"),
    ("Keychron K3", "Ultra-slim Wireless Mechanical Keyboard", "(75%)", "Black"),
    ("Keychron K6", "Compact 65% Wireless Mechanical Keyboard", "", "Black"),
    ("Redragon Wyvern K761 PRO", "Wireless Full-Size Mechanical Keyboard", "", "Black"),
    ("Sony WH-1000XM5", "Wireless Noise Cancelling Headphones", "", "Black"),
    ("Sony WH-CH720N", "Wireless Noise Cancelling Headphones", "", "Black"),
    ("Bose QuietComfort Ultra", "Headphones", "(2nd Gen)", "Olive Green"),
    ("SteelSeries Arctis Nova 7 Wireless Gen 2", "Gaming Headset", "", "Black"),
    ("JBL Charge 6", "Portable Waterproof Bluetooth Speaker", "", "Black"),
    ("JBL PartyBox Ultimate 2", "Party Speaker", "", "Black"),
    ("Garmin Forerunner 265", "GPS Running Smartwatch", "", "Black"),
    ("Logitech MX Master 3S", "Wireless Performance Mouse", "", "Graphite"),
    ("SteelSeries Aerox 5", "Wireless Gaming Mouse", "", "Black"),
    ("Glorious Model D 2", "Wireless Gaming Mouse", "", "Black"),
    ("Redragon M612 Predator", "RGB Gaming Wired Mouse", "", "Black"),
    ("Logitech G915 X LIGHTSPEED TKL", "Wireless Gaming Keyboard", "", "Black"),
    ("ASUS ROG Strix Scope II 96", "Wireless Gaming Keyboard", "", "Black"),
    ("Glorious GMMK PRO 75%", "Barebones Mechanical Keyboard", "", "Black"),
    ("SteelSeries Apex Pro Mini", "Gaming Keyboard", "", "Black"),
    ("JBL Flip 7", "Portable Waterproof Bluetooth Speaker", "", "Black and Orange"),
    ("JBL Go 5 Ultra", "Portable Waterproof Speaker", "", "Black"),
    ("JBL Clip 5", "Ultra-portable Waterproof Speaker", "", "Camo"),
    ("JBL Xtreme 5", "Portable Waterproof Bluetooth Speaker", "", "Blue"),
    ("Bose SoundLink Flex", "Bluetooth Speaker", "(2nd Gen)", "Blue Dusk"),
    ("Apple AirPods Pro 3", "", "", "White"),
    ("Garmin Venu 3", "GPS Smartwatch", "", "Black"),
    ("Redragon K552 Kumara", "RGB Mechanical Gaming Keyboard", "", "Black"),
    ("Redragon Cobra M711", "RGB Wired Gaming Mouse", "", "Black"),
    ("Redragon Storm M808", "Lightweight RGB Gaming Mouse", "", "Black"),
)


def _compose(prefix: str, kind: str, specs: str, color: str, index: int | None) -> str:
    kind_text = kind if index is None else KINDS[kind][index]
    color_text = color if index is None else COLORS[color][index]
    return " ".join(
        part for part in (prefix, kind_text, specs, f"({color_text})") if part
    )


def _build() -> dict[str, dict[str, str]]:
    book: dict[str, dict[str, str]] = {code: {} for code in LANGS}
    for prefix, kind, specs, color in CATALOG:
        english = _compose(prefix, kind, specs, color, None)
        for index, code in enumerate(LANGS):
            book[code][english] = _compose(prefix, kind, specs, color, index)
    return book


NAMES = _build()


def localize(name: str, lang: str) -> str:
    return NAMES.get(lang, {}).get(name, name)


from functools import lru_cache  # noqa: E402


@lru_cache(maxsize=512)
def haystack(name: str) -> str:
    """Lower-case English name plus every translation, so a search in any language finds the product."""
    return " ".join([name, *(NAMES[code].get(name, "") for code in LANGS)]).lower()


NOUNS = {
    "mouse": ("Mouse", "마우스", "マウス", "鼠标", "Ratón"),
    "keyboard": ("Keyboard", "키보드", "キーボード", "键盘", "Teclado"),
    "headphones": ("Headphones", "헤드폰", "ヘッドホン", "耳机", "Auriculares"),
    "headset": ("Headset", "헤드셋", "ヘッドセット", "耳麦", "Auriculares"),
    "earbuds": (
        "Earbuds",
        "이어버드",
        "イヤホン",
        "耳塞",
        "Auriculares Intrauriculares",
    ),
    "speaker": ("Speaker", "스피커", "スピーカー", "音箱", "Altavoz"),
    "smartwatch": (
        "Smartwatch",
        "스마트워치",
        "スマートウォッチ",
        "智能手表",
        "Reloj Inteligente",
    ),
    "webcam": ("Webcam", "웹캠", "ウェブカメラ", "网络摄像头", "Cámara Web"),
    "monitor": ("Monitor", "모니터", "モニター", "显示器", "Monitor"),
    "mousepad": (
        "Mousepad",
        "마우스패드",
        "マウスパッド",
        "鼠标垫",
        "Alfombrilla de Ratón",
    ),
    "charger": ("Charger", "충전기", "充電器", "充电器", "Cargador"),
    "microphone": ("Microphone", "마이크", "マイク", "麦克风", "Micrófono"),
}
MODIFIERS = {
    "wireless": ("Wireless", "무선", "ワイヤレス", "无线", "Inalámbrico"),
    "wired": ("Wired", "유선", "有線", "有线", "con Cable"),
    "gaming": ("Gaming", "게이밍", "ゲーミング", "游戏", "Gaming"),
    "mechanical": ("Mechanical", "기계식", "メカニカル", "机械", "Mecánico"),
    "rgb": ("RGB", "RGB", "RGB", "RGB", "RGB"),
    "bluetooth": ("Bluetooth", "블루투스", "Bluetooth", "蓝牙", "Bluetooth"),
    "portable": ("Portable", "휴대용", "ポータブル", "便携", "Portátil"),
    "waterproof": ("Waterproof", "방수", "防水", "防水", "Resistente al Agua"),
    "compact": ("Compact", "컴팩트", "コンパクト", "紧凑", "Compacto"),
    "ultra-slim": ("Ultra-slim", "초슬림", "超薄型", "超薄", "Ultradelgado"),
    "noise": ("Noise", "노이즈", "ノイズ", "降噪", "Cancelación de Ruido"),
    "cancelling": ("Cancelling", "캔슬링", "キャンセリング", "", ""),
}
SPACED = {"ko": " ", "ja": "", "zh": "", "fil": " ", "es": " "}
EXTRA_COLORS = {
    "red": ("Pula", "레드", "レッド", "红色", "Rojo"),
    "green": ("Berde", "그린", "グリーン", "绿色", "Verde"),
    "pink": ("Pink", "핑크", "ピンク", "粉色", "Rosa"),
    "silver": ("Silver", "실버", "シルバー", "银色", "Plata"),
    "gray": ("Abo", "그레이", "グレー", "灰色", "Gris"),
    "grey": ("Abo", "그레이", "グレー", "灰色", "Gris"),
    "gold": ("Gold", "골드", "ゴールド", "金色", "Dorado"),
    "purple": ("Lila", "퍼플", "パープル", "紫色", "Morado"),
    "orange": ("Kahel", "오렌지", "オレンジ", "橙色", "Naranja"),
    "yellow": ("Dilaw", "옐로", "イエロー", "黄色", "Amarillo"),
}


def _color(text: str, index: int) -> str | None:
    key = text.strip()
    for table in (COLORS, {k.lower(): v for k, v in COLORS.items()}, EXTRA_COLORS):
        if key in table:
            return table[key][index]
        if key.lower() in table:
            return table[key.lower()][index]
    return None


def _kind(words: list[str], index: int) -> str | None:
    """Translate a phrase made only of known modifiers and one noun, such as 'Wireless Gaming Mouse'."""
    if not words or words[-1].lower() not in NOUNS:
        return None
    mods = [w.lower() for w in words[:-1]]
    if any(m not in MODIFIERS for m in mods):
        return None
    code = LANGS[index]
    noun = NOUNS[words[-1].lower()][index]
    parts = [MODIFIERS[m][index] for m in mods if MODIFIERS[m][index]]
    if code == "es":
        after = [p for p in parts if p in ("con Cable",)]
        return " ".join([noun, *[p for p in parts if p not in after], *after])
    if code == "fil":
        return " ".join([parts[0], "na", *parts[1:], noun]) if parts else noun
    return SPACED[code].join([*parts, noun])


def learn(name: str) -> None:
    """Translate a product added after launch with the same glossary. Brand and model stay as typed."""
    if not name or name in NAMES["ko"]:
        return
    body, color = name, ""
    if name.endswith(")") and "(" in name:
        body, _, tail = name.rpartition("(")
        body, color = body.strip(), tail[:-1]
    words = body.split()
    prefix, kind = "", ""
    for cut in range(len(words)):
        if _kind(words[cut:], 0) is not None:
            prefix, kind = " ".join(words[:cut]), " ".join(words[cut:])
            break
    if not kind and not (color and _color(color, 0)):
        return
    for index, code in enumerate(LANGS):
        kind_text = _kind(kind.split(), index) if kind else ""
        color_text = (_color(color, index) or color) if color else ""
        pieces = [prefix, kind_text or kind, f"({color_text})" if color else ""]
        NAMES[code][name] = " ".join(p for p in pieces if p)
        if not kind:
            NAMES[code][name] = " ".join(p for p in (body, f"({color_text})") if p)


def chart_label(name: str, limit: int = 21) -> str:
    """Short axis label: the colour in brackets goes, long names are cut with an ellipsis."""
    base = name.rsplit(" (", 1)[0] if name.endswith(")") else name
    return base if len(base) <= limit else base[: limit - 1].rstrip() + "\u2026"
