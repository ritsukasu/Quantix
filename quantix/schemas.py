from dataclasses import dataclass, field


@dataclass
class ProductView:
    id: int = 0
    sku: str = ""
    name: str = ""
    category: str = ""
    image_url: str = ""
    images: list[str] = field(default_factory=list)
    gallery_text: str = ""
    archived: bool = False
    price: float = 0.0
    price_label: str = ""
    color: str = ""
    stock: int = 0
    min_stock: int = 0
    max_stock: int = 0
    status: str = "ok"
    fill: int = 0
    reorder_qty: int = 0
    rating_label: str = ""
    review_count: int = 0
    brand: str = ""
    description: str = ""
    short_description: str = ""
    compare_value: float = 0.0
    compare_label: str = ""
    discount_label: str = ""
    points: int = 0


@dataclass
class VoucherView:
    code: str = ""
    title: str = ""
    detail: str = ""
    saving_label: str = ""
    eligible: bool = False
    reason: str = ""
    left: int = 0
    left_label: str = ""


@dataclass
class OrderLine:
    name: str = ""
    sku: str = ""
    image_url: str = ""
    qty: int = 0
    unit_label: str = ""
    total_label: str = ""
    product_id: int = 0


@dataclass
class TimelineStep:
    label: str = ""
    icon: str = ""
    when: str = ""
    done: bool = False
    current: bool = False


@dataclass
class TrackingEvent:
    title: str = ""
    detail: str = ""
    when: str = ""
    latest: bool = False


@dataclass
class OrderView:
    id: int = 0
    code: str = ""
    customer: str = ""
    phone: str = ""
    email: str = ""
    address: str = ""
    status: str = "pending"
    created: str = ""
    total: float = 0.0
    total_label: str = ""
    subtotal_label: str = ""
    shipping_label: str = ""
    voucher_code: str = ""
    discount_label: str = ""
    eta: str = ""
    payment_method: str = ""
    courier: str = ""
    tracking_no: str = ""
    cancel_reason: str = ""
    rating: int = 0
    summary: str = ""
    units: int = 0
    note: str = ""
    payment_code: str = ""
    payment_ref: str = ""
    pay_by: str = ""
    can_pay: bool = False
    can_cancel: bool = False
    can_ship: bool = False
    can_receive: bool = False
    can_rate: bool = False
    lines: list[OrderLine] = field(default_factory=list)
    steps: list[TimelineStep] = field(default_factory=list)
    tracking: list[TrackingEvent] = field(default_factory=list)


@dataclass
class CartLine:
    id: int = 0
    name: str = ""
    image_url: str = ""
    price_label: str = ""
    subtotal_label: str = ""
    qty: int = 0
    selected: bool = True


@dataclass
class ProfileView:
    full_name: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    city: str = ""
    province: str = ""
    postal_code: str = ""
    gender: str = ""
    birthdate: str = ""
    avatar_url: str = ""
    language: str = ""
    username: str = ""
    complete: bool = False
    summary: str = ""


@dataclass
class Stats:
    revenue: str = "₱0.00"
    open_orders: int = 0
    attention: int = 0
    inventory_value: str = "₱0.00"


@dataclass
class SupplierView:
    id: int = 0
    name: str = ""
    email: str = ""
    lead_days: int = 0
    categories: list[str] = field(default_factory=list)


@dataclass
class PurchaseView:
    id: int = 0
    supplier: str = ""
    product: str = ""
    qty: int = 0
    total_label: str = ""
    status: str = "open"
    created: str = ""
    expected: str = ""
    product_id: int = 0
    image_url: str = ""
    unit_label: str = ""
    sku: str = ""


@dataclass
class RateItem:
    product_id: int = 0
    name: str = ""
    image_url: str = ""
    rating: int = 0
    body: str = ""
    media: list["MediaView"] = field(default_factory=list)


@dataclass
class MediaView:
    url: str = ""
    kind: str = "image"
    source: str = ""


@dataclass
class ReviewView:
    id: int = 0
    product_id: int = 0
    product_name: str = ""
    product_image: str = ""
    author: str = ""
    initials: str = ""
    rating: int = 5
    body: str = ""
    created: str = ""
    verified: bool = True
    helpful_count: int = 0
    liked: bool = False
    mine: bool = False
    replied: bool = False
    reply: str = ""
    reply_when: str = ""
    has_media: bool = False
    media: list[MediaView] = field(default_factory=list)


@dataclass
class RatingBar:
    stars: int = 5
    count: int = 0
    pct: int = 0


@dataclass
class ReviewSummary:
    avg_label: str = "0.0"
    count: int = 0
    rounded: int = 0
    bars: list[RatingBar] = field(default_factory=list)


@dataclass
class NotificationView:
    id: int = 0
    kind: str = "info"
    title: str = ""
    body: str = ""
    link: str = ""
    is_read: bool = False
    when: str = ""


@dataclass
class PaymentOption:
    code: str = ""
    label: str = ""
    hint: str = ""
    icon: str = ""
    logo: str = ""


@dataclass
class TicketMessage:
    from_admin: bool = False
    body: str = ""
    when: str = ""
    who: str = ""


@dataclass
class TicketView:
    id: int = 0
    code: str = ""
    customer: str = ""
    category: str = ""
    order_code: str = ""
    subject: str = ""
    status: str = "open"
    updated: str = ""
    preview: str = ""
    messages: list[TicketMessage] = field(default_factory=list)


@dataclass
class SaleView:
    id: int = 0
    name: str = ""
    image_url: str = ""
    category: str = ""
    was_label: str = ""
    now_label: str = ""
    percent_label: str = ""


@dataclass
class VoucherAdminView:
    id: int = 0
    code: str = ""
    title: str = ""
    detail: str = ""
    active: bool = True
    per_user: int = 1
    quota: int = 0
    claimed: int = 0
    limits_label: str = ""


@dataclass
class MovementView:
    id: int = 0
    product_id: int = 0
    sku: str = ""
    product_name: str = ""
    change: int = 0
    change_label: str = ""
    stock_after: int = 0
    reason: str = ""
    ref: str = ""
    actor: str = ""
    when: str = ""


@dataclass
class AnalyticsView:
    revenue: float = 0.0
    orders: int = 0
    units: int = 0
    trend: list[dict] = field(default_factory=list)
    statuses: list[dict] = field(default_factory=list)
    top: list[dict] = field(default_factory=list)
    categories: list[dict] = field(default_factory=list)


@dataclass
class UserAdminView:
    id: int = 0
    username: str = ""
    name: str = ""
    initial: str = ""
    avatar_url: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    role: str = "user"
    suspended: bool = False
    verified: bool = False
    orders: int = 0
    spent: str = ""
    joined: str = ""
    last_active: str = ""


@dataclass
class UserStats:
    total: int = 0
    customers: int = 0
    admins: int = 0
    suspended: int = 0
    new_week: int = 0
