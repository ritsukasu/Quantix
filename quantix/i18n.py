"""Interface languages. Every key carries all six languages, so a screen never mixes them."""

import asyncio

import reflex as rx

from . import product_names

LANGS = ("en", "fil", "ko", "ja", "zh", "es")
NAMES = {
    "en": "English",
    "fil": "Filipino",
    "ko": "한국어",
    "ja": "日本語",
    "zh": "中文",
    "es": "Español",
}
BY_NAME = {v: k for k, v in NAMES.items()}

_ROWS: dict[str, tuple[str, str, str, str, str, str]] = {
    "nav_shop": ("Shop", "Tindahan", "쇼핑", "ショップ", "商城", "Tienda"),
    "nav_cart": ("Cart", "Cart", "장바구니", "カート", "购物车", "Carrito"),
    "nav_orders": (
        "My orders",
        "Mga order ko",
        "내 주문",
        "注文履歴",
        "我的订单",
        "Mis pedidos",
    ),
    "nav_notifications": (
        "Notifications",
        "Mga abiso",
        "알림",
        "通知",
        "通知",
        "Avisos",
    ),
    "nav_profile": (
        "Profile",
        "Profile",
        "프로필",
        "プロフィール",
        "个人资料",
        "Perfil",
    ),
    "nav_dashboard": (
        "Dashboard",
        "Dashboard",
        "대시보드",
        "ダッシュボード",
        "仪表板",
        "Panel",
    ),
    "nav_users": ("Users", "Mga user", "사용자", "ユーザー", "用户", "Usuarios"),
    "nav_analytics": (
        "Analytics",
        "Analytics",
        "분석",
        "分析",
        "数据分析",
        "Analíticas",
    ),
    "nav_inventory": ("Inventory", "Imbentaryo", "재고", "在庫", "库存", "Inventario"),
    "nav_admin_orders": ("Orders", "Mga order", "주문", "注文", "订单", "Pedidos"),
    "nav_purchasing": (
        "Purchasing",
        "Pagbili ng stock",
        "구매 발주",
        "仕入れ",
        "采购",
        "Compras",
    ),
    "nav_promotions": (
        "Promotions",
        "Mga promo",
        "프로모션",
        "プロモーション",
        "促销",
        "Promociones",
    ),
    "nav_support": ("Support", "Suporta", "고객 지원", "サポート", "客服", "Soporte"),
    "nav_help": ("Help", "Tulong", "도움말", "ヘルプ", "帮助", "Ayuda"),
    "nav_reviews": ("Reviews", "Mga review", "리뷰", "レビュー", "评价", "Reseñas"),
    "logout": (
        "Log out",
        "Mag-log out",
        "로그아웃",
        "ログアウト",
        "退出登录",
        "Cerrar sesión",
    ),
    "language": ("Language", "Wika", "언어", "言語", "语言", "Idioma"),
    "sign_in": (
        "Sign in",
        "Mag-sign in",
        "로그인",
        "ログイン",
        "登录",
        "Iniciar sesión",
    ),
    "open_app": (
        "Open app",
        "Buksan ang app",
        "앱 열기",
        "アプリを開く",
        "打开应用",
        "Abrir la app",
    ),
    "create_account": (
        "Create account",
        "Gumawa ng account",
        "회원가입",
        "アカウント作成",
        "创建账号",
        "Crear cuenta",
    ),
    "auth_hint": (
        "Sign in, or create a customer account to start ordering.",
        "Mag-sign in o gumawa ng customer account para makapag-order.",
        "로그인하거나 고객 계정을 만들어 주문을 시작하세요.",
        "ログインするか、お客様アカウントを作成して注文を始めましょう。",
        "登录或创建顾客账号即可开始下单。",
        "Inicia sesión o crea una cuenta de cliente para pedir.",
    ),
    "l_features": ("Features", "Mga feature", "기능", "機能", "功能", "Funciones"),
    "l_products": ("Products", "Mga produkto", "상품", "商品", "商品", "Productos"),
    "l_faq": ("FAQ", "FAQ", "자주 묻는 질문", "よくある質問", "常见问题", "Preguntas"),
    "shop_sub": (
        "Live stock that updates as other customers check out.",
        "Live na stock na nag-a-update habang nag-che-check out ang iba.",
        "다른 고객이 결제할 때마다 실시간으로 갱신되는 재고입니다.",
        "他のお客様の購入に合わせて在庫がリアルタイムで更新されます。",
        "库存会随其他顾客的下单实时更新。",
        "Existencias en vivo que se actualizan mientras otros compran.",
    ),
    "search": (
        "Search products",
        "Maghanap ng produkto",
        "상품 검색",
        "商品を検索",
        "搜索商品",
        "Buscar productos",
    ),
    "perk1_t": (
        "Nationwide delivery",
        "Delivery sa buong bansa",
        "전국 배송",
        "全国配送",
        "全国配送",
        "Envío a todo el país",
    ),
    "perk1_s": (
        "1 to 3 days, tracked to your door",
        "1 hanggang 3 araw, may tracking hanggang pinto mo",
        "1~3일, 문 앞까지 추적",
        "1〜3日、玄関まで追跡",
        "1至3天，全程追踪",
        "De 1 a 3 días, con seguimiento",
    ),
    "perk2_t": (
        "Cash on delivery",
        "Cash on delivery",
        "현금 결제(착불)",
        "代金引換",
        "货到付款",
        "Pago contra entrega",
    ),
    "perk2_s": (
        "Or GCash, Maya, card, bank",
        "O GCash, Maya, card, bangko",
        "또는 GCash, Maya, 카드, 은행",
        "GCash、Maya、カード、銀行も可",
        "或 GCash、Maya、银行卡、转账",
        "O GCash, Maya, tarjeta, banco",
    ),
    "perk3_t": (
        "Stock you can trust",
        "Stock na maaasahan",
        "믿을 수 있는 재고",
        "信頼できる在庫",
        "可靠的库存",
        "Stock confiable",
    ),
    "perk3_s": (
        "Live counts, no oversell",
        "Live na bilang, walang oversell",
        "실시간 수량, 초과 판매 없음",
        "リアルタイム在庫、売り越しなし",
        "实时数量，不超卖",
        "Conteo en vivo, sin sobreventa",
    ),
    "nothing": (
        "Nothing matches",
        "Walang tumugma",
        "일치하는 상품이 없습니다",
        "該当なし",
        "没有匹配项",
        "Sin resultados",
    ),
    "nothing_sub": (
        "Try another search or category.",
        "Subukan ang ibang hanap o kategorya.",
        "다른 검색어나 카테고리를 시도해 보세요.",
        "別の検索語やカテゴリをお試しください。",
        "试试其他关键词或分类。",
        "Prueba otra búsqueda o categoría.",
    ),
    "add": ("Add", "Idagdag", "담기", "追加", "加入", "Añadir"),
    "in_stock": (
        "In stock",
        "May stock",
        "재고 있음",
        "在庫あり",
        "有货",
        "Disponible",
    ),
    "low_stock": (
        "Low stock",
        "Paubos na",
        "재고 부족",
        "残りわずか",
        "库存紧张",
        "Pocas unidades",
    ),
    "out_stock": ("Out of stock", "Ubos na", "품절", "在庫切れ", "缺货", "Agotado"),
    "v_title": ("Vouchers", "Mga voucher", "쿠폰", "クーポン", "优惠券", "Cupones"),
    "v_hint": (
        "Free for every customer. Tap one to use it.",
        "Libre para lahat ng customer. I-tap para gamitin.",
        "모든 고객에게 무료예요. 눌러서 사용하세요.",
        "全てのお客様に無料。タップして使用できます。",
        "所有顾客免费领取，点击即可使用。",
        "Gratis para todos. Toca uno para usarlo.",
    ),
    "v_row": ("Voucher", "Voucher", "쿠폰 할인", "クーポン割引", "优惠券", "Cupón"),
    "v_applied": ("Applied", "Nagamit na", "적용됨", "適用中", "已使用", "Aplicado"),
    "v_use": ("Use", "Gamitin", "사용", "使う", "使用", "Usar"),
    "cart_sub": (
        "Review items and check out.",
        "Suriin ang mga item at mag-check out.",
        "상품을 확인하고 결제하세요.",
        "内容を確認してお会計へ。",
        "核对商品并结算。",
        "Revisa los artículos y paga.",
    ),
    "summary": (
        "Order summary",
        "Buod ng order",
        "주문 요약",
        "ご注文内容",
        "订单摘要",
        "Resumen del pedido",
    ),
    "items": ("Items", "Mga item", "상품 수", "点数", "商品数", "Artículos"),
    "subtotal": ("Subtotal", "Subtotal", "상품 금액", "小計", "小计", "Subtotal"),
    "shipping": ("Shipping", "Shipping", "배송비", "送料", "运费", "Envío"),
    "eta_in": (
        "Estimated delivery in",
        "Tinatayang delivery sa loob ng",
        "예상 배송 기간",
        "お届け目安",
        "预计送达时间",
        "Entrega estimada en",
    ),
    "total": ("Total", "Kabuuan", "합계", "合計", "合计", "Total"),
    "checkout": (
        "Check out",
        "Mag-check out",
        "결제하기",
        "お会計へ",
        "去结算",
        "Pagar",
    ),
    "cart_empty": (
        "Your cart is empty",
        "Walang laman ang cart mo",
        "장바구니가 비어 있습니다",
        "カートは空です",
        "购物车是空的",
        "Tu carrito está vacío",
    ),
    "cart_empty_sub": (
        "Add something from the shop.",
        "Magdagdag ng item mula sa tindahan.",
        "쇼핑에서 상품을 담아 보세요.",
        "ショップから商品を追加しましょう。",
        "去商城挑选商品吧。",
        "Añade algo desde la tienda.",
    ),
    "orders_sub": (
        "Track parcels, cancel or confirm receipt.",
        "I-track ang parcel, mag-cancel o kumpirmahin ang pagtanggap.",
        "배송을 추적하고, 취소하거나 수령을 확인하세요.",
        "荷物の追跡、キャンセル、受け取り確認ができます。",
        "追踪包裹、取消订单或确认收货。",
        "Sigue tus paquetes, cancela o confirma la recepción.",
    ),
    "tab_all": ("All", "Lahat", "전체", "すべて", "全部", "Todos"),
    "tab_pay": (
        "To pay",
        "Babayaran",
        "결제 대기",
        "支払い待ち",
        "待付款",
        "Por pagar",
    ),
    "tab_ship": (
        "To ship",
        "Ipapadala",
        "배송 준비",
        "発送待ち",
        "待发货",
        "Por enviar",
    ),
    "tab_receive": (
        "To receive",
        "Matatanggap",
        "배송 중",
        "受取待ち",
        "待收货",
        "Por recibir",
    ),
    "tab_done": ("Completed", "Tapos na", "완료", "完了", "已完成", "Completados"),
    "tab_cancel": (
        "Cancelled",
        "Kinansela",
        "취소됨",
        "キャンセル",
        "已取消",
        "Cancelados",
    ),
    "st_shipped": ("Shipped", "Naipadala", "배송 중", "発送済み", "已发货", "Enviado"),
    "st_delivered": (
        "Delivered",
        "Naihatid",
        "배송 완료",
        "配達済み",
        "已送达",
        "Entregado",
    ),
    "order_total": (
        "Order total",
        "Kabuuan ng order",
        "주문 합계",
        "注文合計",
        "订单总额",
        "Total del pedido",
    ),
    "order_received": (
        "Order received",
        "Natanggap ko na",
        "수령 확인",
        "受け取り済み",
        "确认收货",
        "Pedido recibido",
    ),
    "view_details": (
        "View details",
        "Tingnan ang detalye",
        "상세 보기",
        "詳細を見る",
        "查看详情",
        "Ver detalles",
    ),
    "no_orders": (
        "No orders here",
        "Walang order dito",
        "주문이 없습니다",
        "注文はありません",
        "暂无订单",
        "Sin pedidos",
    ),
    "no_orders_sub": (
        "Orders you place will show up here.",
        "Dito lalabas ang mga order mo.",
        "주문하신 상품이 여기에 표시됩니다.",
        "ご注文はここに表示されます。",
        "你下的订单会显示在这里。",
        "Tus pedidos aparecerán aquí.",
    ),
    "profile_sub": (
        "Your details, delivery address and security.",
        "Iyong detalye, address ng delivery at seguridad.",
        "내 정보, 배송지, 보안 설정입니다.",
        "お客様情報、お届け先、セキュリティ。",
        "你的资料、收货地址与安全设置。",
        "Tus datos, dirección de entrega y seguridad.",
    ),
    "personal": (
        "Personal details",
        "Personal na detalye",
        "개인 정보",
        "個人情報",
        "个人信息",
        "Datos personales",
    ),
    "full_name": (
        "Full name",
        "Buong pangalan",
        "이름",
        "氏名",
        "姓名",
        "Nombre completo",
    ),
    "email": ("Email", "Email", "이메일", "メール", "邮箱", "Correo"),
    "phone": (
        "Contact number",
        "Contact number",
        "연락처",
        "電話番号",
        "联系电话",
        "Teléfono",
    ),
    "delivery_addr": (
        "Delivery address",
        "Address ng delivery",
        "배송지",
        "お届け先",
        "收货地址",
        "Dirección de entrega",
    ),
    "street": (
        "Street address, Barangay",
        "Street address, Barangay",
        "상세 주소, 바랑가이",
        "番地・バランガイ",
        "街道地址、Barangay",
        "Calle y Barangay",
    ),
    "city": (
        "City / municipality",
        "Lungsod / munisipalidad",
        "시/군",
        "市・町",
        "城市/市镇",
        "Ciudad / municipio",
    ),
    "province": ("Province", "Probinsya", "도/지방", "州", "省", "Provincia"),
    "postal": (
        "Postal code",
        "Postal code",
        "우편번호",
        "郵便番号",
        "邮政编码",
        "Código postal",
    ),
    "save": (
        "Save changes",
        "I-save ang mga pagbabago",
        "변경 사항 저장",
        "変更を保存",
        "保存更改",
        "Guardar cambios",
    ),
    "password": (
        "Password",
        "Password",
        "비밀번호",
        "パスワード",
        "密码",
        "Contraseña",
    ),
    "update_pw": (
        "Update password",
        "I-update ang password",
        "비밀번호 변경",
        "パスワードを更新",
        "更新密码",
        "Cambiar contraseña",
    ),
    "p_home": ("Home", "Home", "홈", "ホーム", "首页", "Inicio"),
    "p_qty": ("Quantity", "Dami", "수량", "数量", "数量", "Cantidad"),
    "p_add": (
        "Add to cart",
        "Idagdag sa cart",
        "장바구니 담기",
        "カートに入れる",
        "加入购物车",
        "Añadir al carrito",
    ),
    "p_more": (
        "See full description",
        "Basahin ang buong deskripsyon",
        "상세 설명 보기",
        "説明をすべて見る",
        "查看完整描述",
        "Ver descripción completa",
    ),
    "p_less": (
        "Show less",
        "Ipakita nang mas maikli",
        "간단히 보기",
        "閉じる",
        "收起",
        "Ver menos",
    ),
    "p_reviews": (
        "Customer reviews",
        "Mga review ng customer",
        "고객 리뷰",
        "お客様のレビュー",
        "顾客评价",
        "Reseñas de clientes",
    ),
    "p_also": (
        "You may also like",
        "Baka magustuhan mo rin",
        "추천 상품",
        "おすすめ商品",
        "你可能还喜欢",
        "También te puede gustar",
    ),
    "p_ship": (
        "Ships nationwide",
        "Nagde-deliver sa buong bansa",
        "전국 배송",
        "全国発送",
        "全国发货",
        "Envíos a todo el país",
    ),
    "p_none": (
        "No reviews yet",
        "Wala pang review",
        "아직 리뷰가 없습니다",
        "レビューはまだありません",
        "暂无评价",
        "Aún sin reseñas",
    ),
    "p_sub": (
        "Details, ratings and customer reviews.",
        "Detalye, rating at review ng mga customer.",
        "상세 정보, 평점, 고객 리뷰입니다.",
        "詳細、評価、お客様のレビュー。",
        "详情、评分与顾客评价。",
        "Detalles, valoraciones y reseñas.",
    ),
    "co_sub": (
        "Confirm address, payment and items.",
        "Kumpirmahin ang address, bayad at mga item.",
        "배송지, 결제 수단, 상품을 확인하세요.",
        "お届け先・お支払い・商品をご確認ください。",
        "确认地址、支付方式和商品。",
        "Confirma dirección, pago y artículos.",
    ),
    "co_payment": (
        "Payment method",
        "Paraan ng pagbabayad",
        "결제 수단",
        "お支払い方法",
        "支付方式",
        "Método de pago",
    ),
    "co_place": (
        "Place order",
        "I-place ang order",
        "주문하기",
        "注文を確定",
        "提交订单",
        "Realizar pedido",
    ),
    "co_reserved": (
        "Your order is reserved. Complete payment to confirm it.",
        "Naka-reserve na ang order mo. Bayaran ito para makumpirma.",
        "주문이 예약되었습니다. 결제를 완료해 확정하세요.",
        "ご注文は確保されています。お支払いを完了して確定してください。",
        "订单已为你保留，请完成付款以确认。",
        "Tu pedido está reservado. Completa el pago para confirmarlo.",
    ),
}

_ROWS["title_shop"] = _ROWS["nav_shop"]
_ROWS["title_cart"] = _ROWS["nav_cart"]
_ROWS["title_orders"] = _ROWS["nav_orders"]
_ROWS["title_profile"] = _ROWS["nav_profile"]
_ROWS["title_checkout"] = ("Checkout", "Checkout", "결제", "お会計", "结算", "Pago")

from .i18n_book import BOOK  # noqa: E402

TEXT: dict[str, dict[str, str]] = {
    key: dict(zip(LANGS, values, strict=True)) for key, values in _ROWS.items()
}
from .i18n_messages import MESSAGES  # noqa: E402
from .i18n_notices import NOTICES  # noqa: E402

TEXT.update({row[0]: dict(zip(LANGS, row, strict=True)) for row in (*BOOK, *MESSAGES, *NOTICES)})


class LangState(rx.State):
    """The language lives in the open tab, so it survives logging out; accounts also save theirs."""

    lang: str = rx.SessionStorage("en", name="quantix_lang")
    picked: str = rx.SessionStorage("", name="quantix_lang_picked")

    @rx.var
    def tr(self) -> dict[str, str]:
        code = self.lang if self.lang in LANGS else "en"
        return {key: row.get(code, row["en"]) for key, row in TEXT.items()}

    @rx.var(cache=False)
    def pname(self) -> dict[str, str]:
        return product_names.NAMES.get(self.lang, {})

    @rx.var
    def code(self) -> str:
        return (self.lang if self.lang in LANGS else "en").upper()

    @rx.event
    async def set_code(self, code: str):
        if code not in LANGS:
            return
        self.lang = code
        self.picked = code
        from . import services
        from .states.auth import AuthState

        auth = await self.get_state(AuthState)
        if auth.user_id > 0 and auth._language != code:
            auth._language = code
            await asyncio.to_thread(services.set_language, auth.user_id, code)


def say(state, text: str) -> str:
    """Server-side message in the visitor's language (read from their browser setting); English if unknown."""
    try:
        lang = state._get_state_from_cache(LangState).lang
    except Exception:
        lang = "en"
    return TEXT.get(text, {}).get(lang if lang in LANGS else "en", text)


def pn(name):
    """A product name in the shopper's language. Brand and model stay as written; unknown names show as they are."""
    return rx.cond(LangState.pname.contains(name), LangState.pname[name], name)


def T(key: str):
    """Translated text as a reactive var. Phrases without a translation show as written."""
    return LangState.tr[key] if key in TEXT else key


def language_picker(size: str = "2") -> rx.Component:
    """A compact globe button that opens a menu of languages in their own scripts."""
    return rx.menu.root(
        rx.menu.trigger(
            rx.button(
                rx.icon("globe", size=15),
                rx.text(
                    LangState.code, size="1", weight="bold", class_name="lang-code"
                ),
                rx.icon("chevron-down", size=13),
                variant="outline",
                color_scheme="gray",
                radius="medium",
                size="2" if size != "1" else "1",
                class_name="lang-btn",
                aria_label="Language",
            )
        ),
        rx.menu.content(
            *[
                rx.menu.item(
                    rx.hstack(
                        rx.text(NAMES[code], size="2"),
                        rx.spacer(),
                        rx.cond(
                            LangState.lang == code,
                            rx.icon("check", size=14),
                            rx.fragment(),
                        ),
                        width="100%",
                        align="center",
                        min_width="9rem",
                    ),
                    on_click=LangState.set_code(code),
                )
                for code in LANGS
            ],
            side="top",
            align="start",
            class_name="lang-menu",
        ),
    )


def language_select(compact: bool = False) -> rx.Component:
    """Every language in a dropdown. Full width in the phone drawer, compact in page headers."""
    return rx.select.root(
        rx.select.trigger(
            width="100%",
            aria_label="Language",
            class_name="lang-select lang-select-sm" if compact else "lang-select",
        ),
        rx.select.content(
            *[rx.select.item(NAMES[code], value=code) for code in LANGS],
            position="popper",
            class_name="lang-select-menu",
        ),
        value=LangState.lang,
        on_change=LangState.set_code,
        size="3",
        width="9.5rem" if compact else "100%",
    )


def language_control() -> rx.Component:
    """Menu on desktop, dropdown on phones and tablets."""
    return rx.fragment(
        rx.desktop_only(language_picker("1")),
        rx.mobile_and_tablet(language_select(compact=True)),
    )
