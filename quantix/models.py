from datetime import date, datetime

from pydantic import NaiveDatetime
from sqlalchemy import Column, ForeignKey, Integer, Text
from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    password_hash: str
    role: str = "user"
    full_name: str = ""
    email: str = ""
    email_verified: bool = False
    phone: str = ""
    gender: str = ""
    birthdate: date | None = None
    avatar_url: str = ""
    language: str = ""
    suspended: bool = False
    address: str = ""
    city: str = ""
    province: str = ""
    postal_code: str = ""
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class AuthCode(SQLModel, table=True):
    """One-time six-digit codes for email verification and password reset (only a hash is stored)."""

    __tablename__ = "auth_codes"
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        )
    )
    purpose: str = "verify"
    code_hash: str = ""
    attempts: int = 0
    used: bool = False
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    expires_at: NaiveDatetime = Field(default_factory=datetime.now)


class LoginAttempt(SQLModel, table=True):
    """Failed sign-in counters, shared by every worker so a restart or a second process cannot reset them."""

    __tablename__ = "login_attempts"
    key: str = Field(primary_key=True)
    failures: int = 0
    window_start: NaiveDatetime = Field(default_factory=datetime.now)
    locked_until: NaiveDatetime | None = None


class LiveTab(SQLModel, table=True):
    """Open admin browser tabs that should receive pushed updates (shared by every worker)."""

    __tablename__ = "live_tabs"
    token: str = Field(primary_key=True)
    seen_at: NaiveDatetime = Field(default_factory=datetime.now)


class UserSession(SQLModel, table=True):
    __tablename__ = "user_sessions"
    id: int | None = Field(default=None, primary_key=True)
    token_hash: str = Field(unique=True, index=True)
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        )
    )
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    last_seen: NaiveDatetime = Field(default_factory=datetime.now)
    expires_at: NaiveDatetime = Field(default_factory=datetime.now)


class Notification(SQLModel, table=True):
    __tablename__ = "notifications"
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("users.id", ondelete="CASCADE"),
            index=True,
            nullable=False,
        )
    )
    kind: str = "info"
    title: str
    body: str = ""
    link: str = ""
    is_read: bool = False
    created_at: NaiveDatetime = Field(default_factory=datetime.now, index=True)


class Product(SQLModel, table=True):
    __tablename__ = "products"
    id: int | None = Field(default=None, primary_key=True)
    sku: str = Field(unique=True, index=True)
    name: str
    brand: str = ""
    category: str = "General"
    description: str = Field(
        default="", sa_column=Column(Text, nullable=False, server_default="")
    )
    image_url: str = ""
    gallery: str = Field(
        default="", sa_column=Column(Text, nullable=False, server_default="")
    )
    archived: int = 0
    price: float = 0.0
    compare_at: float = 0.0
    stock: int = 0
    min_stock: int = 10
    max_stock: int = 100
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class Order(SQLModel, table=True):
    __tablename__ = "orders"
    id: int | None = Field(default=None, primary_key=True)
    code: str = Field(default="", index=True)
    user_id: int = Field(index=True)
    customer: str
    ship_email: str = ""
    ship_phone: str = ""
    ship_address: str = ""
    subtotal: float = 0.0
    shipping_fee: float = 0.0
    voucher_code: str = ""
    discount: float = 0.0
    total: float = 0.0
    note: str = ""
    payment_method: str = "cod"
    payment_ref: str = ""
    gateway_id: str = ""
    pay_by: NaiveDatetime | None = None
    paid_at: NaiveDatetime | None = None
    status: str = "pending"
    courier: str = ""
    tracking_no: str = ""
    cancel_reason: str = ""
    rating: int = 0
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class Voucher(SQLModel, table=True):
    __tablename__ = "vouchers"
    id: int | None = Field(default=None, primary_key=True)
    code: str = Field(unique=True, index=True)
    title: str = ""
    kind: str = "fixed"
    value: float = 0.0
    min_spend: float = 0.0
    max_discount: float = 0.0
    active: int = 1
    per_user_limit: int = 1
    quota: int = 0


class VoucherGrant(SQLModel, table=True):
    """Extra uses an admin gives one customer on top of the voucher's per-customer limit."""

    __tablename__ = "voucher_grants"
    id: int | None = Field(default=None, primary_key=True)
    voucher_id: int = Field(index=True)
    user_id: int = Field(index=True)
    extra: int = 0


class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(index=True)
    product_id: int
    sku: str = ""
    name: str
    image_url: str = ""
    qty: int
    unit_price: float


class OrderEvent(SQLModel, table=True):
    __tablename__ = "order_events"
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(index=True)
    key: str
    title: str
    detail: str = ""
    occurs_at: NaiveDatetime = Field(default_factory=datetime.now)


class Supplier(SQLModel, table=True):
    __tablename__ = "suppliers"
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    email: str = ""
    lead_days: int = 7
    categories: str = ""


class PurchaseOrder(SQLModel, table=True):
    __tablename__ = "purchase_orders"
    id: int | None = Field(default=None, primary_key=True)
    supplier_id: int
    supplier: str
    product_id: int
    product: str
    qty: int
    unit_cost: float
    status: str = "open"
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    expected_at: NaiveDatetime = Field(default_factory=datetime.now)


class Review(SQLModel, table=True):
    __tablename__ = "reviews"
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(index=True)
    user_id: int = Field(index=True)
    author: str = ""
    rating: int = 5
    body: str = ""
    verified: bool = True
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    reply: str = ""
    reply_at: NaiveDatetime | None = None


class ReviewMedia(SQLModel, table=True):
    __tablename__ = "review_media"
    id: int | None = Field(default=None, primary_key=True)
    review_id: int = Field(index=True)
    kind: str = "image"
    source: str = ""


class ReviewLike(SQLModel, table=True):
    __tablename__ = "review_likes"
    id: int | None = Field(default=None, primary_key=True)
    review_id: int = Field(index=True)
    user_id: int = Field(index=True)


class AppMeta(SQLModel, table=True):
    __tablename__ = "app_meta"
    key: str = Field(primary_key=True)
    value: str = ""


class SupportTicket(SQLModel, table=True):
    __tablename__ = "support_tickets"
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    customer: str = ""
    category: str = "Other"
    order_code: str = ""
    subject: str = ""
    status: str = "open"
    created_at: NaiveDatetime = Field(default_factory=datetime.now)
    updated_at: NaiveDatetime = Field(default_factory=datetime.now, index=True)


class SupportMessage(SQLModel, table=True):
    __tablename__ = "support_messages"
    id: int | None = Field(default=None, primary_key=True)
    ticket_id: int = Field(index=True)
    from_admin: bool = False
    body: str = Field(
        default="", sa_column=Column(Text, nullable=False, server_default="")
    )
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class StockMovement(SQLModel, table=True):
    """Every change to a product's stock: who, why, how many and what was left. No foreign key, so history survives deleting a product."""

    __tablename__ = "stock_movements"
    id: int | None = Field(default=None, primary_key=True)
    product_id: int = Field(index=True)
    sku: str = ""
    product_name: str = ""
    change: int = 0
    stock_after: int = 0
    reason: str = ""
    ref: str = ""
    actor: str = ""
    created_at: NaiveDatetime = Field(default_factory=datetime.now, index=True)
