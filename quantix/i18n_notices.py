"""Notification wording. Rows: English, Filipino, Korean, Japanese, Chinese (Simplified), Spanish.

Notices are stored in English; {0}, {1} stand for the order code, name or amount inside them.
"""

import re

NOTICES: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("Total available", "Kabuuang available", "총 사용 가능 수량", "利用可能な総数", "总可用数量", "Total disponible"),
    ("Times one customer can use it", "Ilang beses magagamit ng isang customer", "고객 1명이 사용할 수 있는 횟수", "お客様1人あたりの利用回数", "每位客户可使用的次数", "Veces que un cliente puede usarlo"),
    ("0 = unlimited", "0 = walang limitasyon", "0 = 무제한", "0 = 無制限", "0 = 不限", "0 = ilimitado"),
    ("Just now", "Ngayon lang", "방금", "たった今", "刚刚", "Ahora mismo"),
    ("{0}m ago", "{0}m ang nakalipas", "{0}분 전", "{0}分前", "{0}分钟前", "hace {0} min"),
    ("{0}h ago", "{0}h ang nakalipas", "{0}시간 전", "{0}時間前", "{0}小时前", "hace {0} h"),
    ("{0}d ago", "{0}d ang nakalipas", "{0}일 전", "{0}日前", "{0}天前", "hace {0} d"),
    ("Order {0} delivered", "Naihatid na ang order {0}", "주문 {0} 배송 완료", "注文 {0} が配達されました", "订单 {0} 已送达", "Pedido {0} entregado"),
    ("Order {0} shipped out", "Naipadala na ang order {0}", "주문 {0} 발송됨", "注文 {0} が発送されました", "订单 {0} 已发货", "Pedido {0} enviado"),
    ("Order {0} placed", "Nailagay na ang order {0}", "주문 {0} 접수됨", "注文 {0} を受け付けました", "订单 {0} 已下单", "Pedido {0} realizado"),
    ("Order {0} cancelled", "Kinansela ang order {0}", "주문 {0} 취소됨", "注文 {0} がキャンセルされました", "订单 {0} 已取消", "Pedido {0} cancelado"),
    ("Order {0} was cancelled", "Kinansela ang order {0}", "주문 {0} 취소됨", "注文 {0} がキャンセルされました", "订单 {0} 已取消", "Pedido {0} cancelado"),
    ("Order {0} is waiting for payment", "Naghihintay ng bayad ang order {0}", "주문 {0} 결제 대기 중", "注文 {0} はお支払い待ちです", "订单 {0} 等待付款", "Pedido {0} pendiente de pago"),
    ("From {0} · {1}", "Mula kay {0} · {1}", "{0} 님 · {1}", "{0} 様 · {1}", "来自 {0} · {1}", "De {0} · {1}"),
    ("New order {0}", "Bagong order {0}", "새 주문 {0}", "新規注文 {0}", "新订单 {0}", "Nuevo pedido {0}"),
    ("Payment received for {0}", "Natanggap na ang bayad para sa {0}", "{0} 결제가 완료되었습니다", "{0} のお支払いを受け取りました", "已收到 {0} 的付款", "Pago recibido por {0}"),
    ("Support replied to {0}", "Sumagot ang Support sa {0}", "{0}에 지원팀이 답변했습니다", "{0} にサポートから返信がありました", "客服已回复 {0}", "Soporte respondió a {0}"),
    ("Handed to {0}", "Ibinigay sa {0}", "{0}에 전달됨", "{0} に引き渡しました", "已交给 {0}", "Entregado a {0}"),
    ("New arrival: {0}", "Bagong dating: {0}", "신상품: {0}", "新着: {0}", "新品上架：{0}", "Novedad: {0}"),
    ("Price drop: {0}", "Bumaba ang presyo: {0}", "가격 인하: {0}", "値下げ: {0}", "降价：{0}", "Bajada de precio: {0}"),
    ("New voucher {0}", "Bagong voucher {0}", "새 바우처 {0}", "新しいバウチャー {0}", "新优惠券 {0}", "Nuevo cupón {0}"),
    ("{0}% off is live", "Live na ang {0}% off", "{0}% 할인 시작", "{0}%オフ開催中", "{0}% 折扣已开启", "{0}% de descuento activo"),
    ("Now available for {0}.", "Available na ngayon sa {0}.", "지금 {0}에 만나보세요.", "{0}で販売中です。", "现已上架，售价 {0}。", "Ya disponible por {0}."),
    ("Now {0}, down from {1}.", "Ngayon {0}, mula sa {1}.", "{1}에서 {0}(으)로 인하.", "{1}から{0}に値下げ。", "现价 {0}，原价 {1}。", "Ahora {0}, antes {1}."),
    ("{0} gave {1} of 5 stars on order {2}", "{0} ay nagbigay ng {1} sa 5 bituin sa order {2}", "{0}님이 주문 {2}에 별 5개 중 {1}개를 주었습니다", "{0}さんが注文{2}に5つ星中{1}をつけました", "{0} 给订单 {2} 打了 {1} 星（满分 5 星）", "{0} dio {1} de 5 estrellas al pedido {2}"),
    ("{0} gave {1} of 5 stars on {2}", "{0} ay nagbigay ng {1} sa 5 bituin sa {2}", "{0}님이 {2}에 별 5개 중 {1}개를 주었습니다", "{0}さんが{2}に5つ星中{1}をつけました", "{0} 给 {2} 打了 {1} 星（满分 5 星）", "{0} dio {1} de 5 estrellas a {2}"),
    ("Confirm once you have received it.", "Kumpirmahin kapag natanggap mo na.", "받으셨다면 수령 확인을 눌러 주세요.", "受け取りましたら確認してください。", "收到后请确认。", "Confirma cuando lo hayas recibido."),
    ("The seller is preparing your parcel.", "Inihahanda na ng seller ang parcel mo.", "판매자가 상품을 준비하고 있습니다.", "出品者が荷物を準備しています。", "卖家正在准备您的包裹。", "El vendedor está preparando tu paquete."),
    ("A customer just placed an order.", "May customer na nag-order.", "고객이 방금 주문했습니다.", "お客様が注文しました。", "有顾客刚刚下单。", "Un cliente acaba de hacer un pedido."),
    ("Your order is confirmed.", "Kumpirmado na ang order mo.", "주문이 확정되었습니다.", "ご注文が確定しました。", "您的订单已确认。", "Tu pedido está confirmado."),
    ("Welcome to Quantix", "Maligayang pagdating sa Quantix", "Quantix에 오신 것을 환영합니다", "Quantixへようこそ", "欢迎来到 Quantix", "Bienvenido a Quantix"),
    ("Browse the latest gear. New products and discounts will show up here.", "Tingnan ang mga bagong gamit. Dito lalabas ang mga bagong produkto at diskwento.", "최신 기기를 둘러보세요. 신제품과 할인 소식이 여기에 표시됩니다.", "最新ギアをご覧ください。新商品や割引がここに表示されます。", "浏览最新装备。新品和折扣会显示在这里。", "Explora lo último. Aquí aparecerán productos nuevos y descuentos."),
    ("Your review was removed", "Inalis ang review mo", "리뷰가 삭제되었습니다", "レビューが削除されました", "您的评价已被移除", "Tu reseña fue eliminada"),
    ("It did not follow the content policy.", "Hindi nito nasunod ang content policy.", "콘텐츠 정책을 따르지 않았습니다.", "コンテンツポリシーに違反していました。", "不符合内容政策。", "No cumplía la política de contenido."),
    ("The seller replied to your review", "Sumagot ang seller sa review mo", "판매자가 리뷰에 답변했습니다", "出品者がレビューに返信しました", "卖家回复了您的评价", "El vendedor respondió a tu reseña"),
    ("New customer review", "Bagong review ng customer", "새 고객 리뷰", "新しいお客様レビュー", "新的客户评价", "Nueva reseña de cliente"),
    ("New support request", "Bagong support request", "새 지원 요청", "新しいサポート依頼", "新的客服请求", "Nueva solicitud de soporte"),
    ("Prices are already lowered in the shop.", "Mas mababa na ang presyo sa shop.", "상점 가격이 이미 인하되었습니다.", "ショップの価格はすでに値下げされています。", "店内价格已下调。", "Los precios ya están rebajados en la tienda."),
    ("Use it at checkout.", "Gamitin ito sa checkout.", "결제 시 사용하세요.", "お会計でご利用ください。", "结算时使用。", "Úsalo al pagar."),
)


def _source(template: str) -> str:
    parts = re.split(r"\{\d\}", template)
    return "^" + "(.+?)".join(re.sub(r"([.*+?^${}()|\[\]\\])", r"\\\1", p) for p in parts) + "$"


PATTERNS: list[list[str]] = [[_source(row[0]), row[0]] for row in NOTICES if "{0}" in row[0]]


def localize(text: str, table: dict[str, dict[str, str]], lang: str) -> str:
    """Server-side twin of the page's qxNotice(), used for pop-up toasts."""
    if text in table:
        return table[text].get(lang, text)
    for source, key in PATTERNS:
        match = re.match(source, text)
        if match:
            out = table[key].get(lang, text)
            for i, value in enumerate(match.groups()):
                out = out.replace("{%d}" % i, value)
            return out
    return text
