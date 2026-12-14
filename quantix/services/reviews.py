from reflex.config import get_config
from sqlalchemy import func
from sqlmodel import Session, col, select

from .. import content_rules
from ..db import db_session
from ..models import (
    Order,
    OrderEvent,
    OrderItem,
    Product,
    Review,
    ReviewLike,
    ReviewMedia,
    User,
)
from ..schemas import MediaView, RatingBar, ReviewSummary, ReviewView
from .common import now, stamp
from .notifications import notify, notify_admins

MAX_MEDIA = 4
MIN_BODY, MAX_BODY, MAX_REPLY = 10, 1000, 600


def media_url(source: str) -> str:
    if source.startswith("http"):
        return source
    return f"{get_config().api_url.rstrip('/')}/_upload/{source}"


def _author(full_name: str, username: str) -> str:
    parts = (full_name or username).split()
    return f"{parts[0]} {parts[-1][0]}." if len(parts) > 1 else parts[0]


def _masked(username: str) -> str:
    """Shopee-style anonymous name: first and last letter with stars between."""
    name = username.strip() or "user"
    return f"{name[0]}***{name[-1]}" if len(name) > 1 else f"{name}***"


def _has_completed_purchase(session: Session, user_id: int, product_id: int) -> bool:
    return (
        session.exec(
            select(Order.id)
            .join(OrderItem, col(OrderItem.order_id) == col(Order.id))
            .where(
                Order.user_id == user_id,
                Order.status == "completed",
                OrderItem.product_id == product_id,
            )
        ).first()
        is not None
    )


def can_review(user_id: int, product_id: int) -> bool:
    with db_session() as session:
        reviewed = session.exec(
            select(Review.id).where(
                Review.user_id == user_id, Review.product_id == product_id
            )
        ).first()
        return reviewed is None and _has_completed_purchase(
            session, user_id, product_id
        )


def _views(
    session: Session, reviews: list[Review], viewer_id: int | None
) -> list[ReviewView]:
    ids = [r.id for r in reviews]
    if not ids:
        return []
    media: dict[int, list[MediaView]] = {}
    for m in session.exec(
        select(ReviewMedia).where(col(ReviewMedia.review_id).in_(ids))
    ):
        media.setdefault(m.review_id, []).append(
            MediaView(media_url(m.source), m.kind, m.source)
        )
    likes = dict(
        session.exec(
            select(ReviewLike.review_id, func.count())
            .where(col(ReviewLike.review_id).in_(ids))
            .group_by(ReviewLike.review_id)
        ).all()
    )
    liked = (
        set(
            session.exec(
                select(ReviewLike.review_id).where(
                    col(ReviewLike.review_id).in_(ids), ReviewLike.user_id == viewer_id
                )
            )
        )
        if viewer_id
        else set()
    )
    products = {
        p.id: p
        for p in session.exec(
            select(Product).where(col(Product.id).in_({r.product_id for r in reviews}))
        )
    }
    out = []
    for r in reviews:
        product = products.get(r.product_id)
        items = media.get(r.id, [])
        out.append(
            ReviewView(
                id=r.id,
                product_id=r.product_id,
                product_name=product.name if product else "Removed product",
                product_image=product.image_url if product else "",
                author=r.author,
                initials=r.author[:1].upper(),
                rating=r.rating,
                body=r.body,
                created=stamp(r.created_at),
                verified=r.verified,
                helpful_count=likes.get(r.id, 0),
                liked=r.id in liked,
                mine=r.user_id == viewer_id,
                replied=bool(r.reply),
                reply=r.reply,
                reply_when=stamp(r.reply_at) if r.reply_at else "",
                has_media=bool(items),
                media=items,
            )
        )
    return out


def list_reviews(
    product_id: int | None = None,
    viewer_id: int | None = None,
    needs_reply: bool = False,
    limit: int = 100,
) -> list[ReviewView]:
    with db_session() as session:
        query = select(Review).order_by(col(Review.id).desc())
        if product_id is not None:
            query = query.where(Review.product_id == product_id)
        if needs_reply:
            query = query.where(Review.reply == "")
        return _views(session, list(session.exec(query.limit(limit))), viewer_id)


def review_summary(product_id: int) -> ReviewSummary:
    with db_session() as session:
        counts = dict(
            session.exec(
                select(Review.rating, func.count())
                .where(Review.product_id == product_id)
                .group_by(Review.rating)
            ).all()
        )
    total = sum(counts.values())
    avg = sum(stars * n for stars, n in counts.items()) / total if total else 0.0
    bars = [
        RatingBar(
            stars,
            counts.get(stars, 0),
            round(counts.get(stars, 0) / total * 100) if total else 0,
        )
        for stars in (5, 4, 3, 2, 1)
    ]
    return ReviewSummary(f"{avg:.1f}", total, round(avg), bars)


def unreplied_count() -> int:
    with db_session() as session:
        return session.exec(
            select(func.count()).select_from(Review).where(Review.reply == "")
        ).one()


def add_review(
    user_id: int,
    product_id: int,
    rating: int,
    body: str,
    media: list[MediaView],
    anonymous: bool = False,
) -> str | None:
    body = body.strip()
    if not 1 <= rating <= 5:
        return "Choose a star rating."
    if len(body) < MIN_BODY:
        return f"Write at least {MIN_BODY} characters about the product."
    if len(body) > MAX_BODY:
        return f"Reviews are limited to {MAX_BODY} characters."
    if problem := content_rules.screen(body):
        return problem
    with db_session() as session:
        user = session.get(User, user_id)
        if user is None or not _has_completed_purchase(session, user_id, product_id):
            return "Only customers who received this product can review it."
        if session.exec(
            select(Review.id).where(
                Review.user_id == user_id, Review.product_id == product_id
            )
        ).first():
            return "You already reviewed this product."
        review = Review(
            product_id=product_id,
            user_id=user_id,
            author=_masked(user.username)
            if anonymous
            else _author(user.full_name, user.username),
            rating=rating,
            body=body,
        )
        session.add(review)
        session.flush()
        for item in media[:MAX_MEDIA]:
            session.add(
                ReviewMedia(review_id=review.id, kind=item.kind, source=item.source)
            )
        session.commit()
        product = session.get(Product, product_id)
        summary = f"{review.author} gave {rating} of 5 stars on {product.name if product else 'a product'}"
    notify_admins("new_review", "New customer review", summary, "/reviews")
    return None


def update_review(review_id: int, user_id: int, rating: int, body: str) -> str | None:
    body = body.strip()
    if not 1 <= rating <= 5:
        return "Choose a star rating."
    if body and len(body) < MIN_BODY:
        return f"Write at least {MIN_BODY} characters about the product."
    if len(body) > MAX_BODY:
        return f"Reviews are limited to {MAX_BODY} characters."
    if body and (problem := content_rules.screen(body)):
        return problem
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None or review.user_id != user_id:
            return "That review no longer exists."
        review.rating, review.body = rating, body
        session.add(review)
        session.commit()
    return None


def set_review_rating(review_id: int, user_id: int, stars: int) -> bool:
    if not 1 <= stars <= 5:
        return False
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None or review.user_id != user_id:
            return False
        review.rating = stars
        session.add(review)
        session.commit()
    return True


def _reopen_rating(session: Session, user_id: int, product_id: int) -> None:
    """A removed review leaves its order unrated, so the customer can rate it again."""
    orders = session.exec(
        select(Order)
        .join(OrderItem, col(OrderItem.order_id) == col(Order.id))
        .where(
            Order.user_id == user_id,
            OrderItem.product_id == product_id,
            Order.rating > 0,
        )
    ).all()
    for order in orders:
        bought = [
            i.product_id
            for i in session.exec(
                select(OrderItem).where(OrderItem.order_id == order.id)
            )
            if i.product_id
        ]
        left = session.exec(
            select(Review.id).where(
                Review.user_id == user_id, col(Review.product_id).in_(bought)
            )
        ).first()
        if left is not None:
            continue
        order.rating = 0
        session.add(order)
        for event in session.exec(
            select(OrderEvent).where(
                OrderEvent.order_id == order.id, OrderEvent.key == "rated"
            )
        ):
            session.delete(event)


def delete_review(review_id: int, user_id: int) -> bool:
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None or review.user_id != user_id:
            return False
        for table, column in (
            (ReviewMedia, ReviewMedia.review_id),
            (ReviewLike, ReviewLike.review_id),
        ):
            for row in session.exec(select(table).where(column == review_id)):
                session.delete(row)
        session.delete(review)
        session.flush()
        _reopen_rating(session, user_id, review.product_id)
        session.commit()
    return True


def remove_review(review_id: int, reason: str = "") -> bool:
    """Moderation: an admin takes a review down. The author is told why."""
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None:
            return False
        author = review.user_id
        for table, column in (
            (ReviewMedia, ReviewMedia.review_id),
            (ReviewLike, ReviewLike.review_id),
        ):
            for row in session.exec(select(table).where(column == review_id)):
                session.delete(row)
        session.delete(review)
        session.flush()
        _reopen_rating(session, author, review.product_id)
        session.commit()
    notify(
        author,
        "review",
        "Your review was removed",
        (reason or "It did not follow the content policy.")[:120],
        "/content-policy",
    )
    return True


def toggle_like(review_id: int, user_id: int) -> bool | None:
    """Returns the new liked state, or None when the review can't be liked."""
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None or review.user_id == user_id:
            return None
        existing = session.exec(
            select(ReviewLike).where(
                ReviewLike.review_id == review_id, ReviewLike.user_id == user_id
            )
        ).first()
        if existing:
            session.delete(existing)
        else:
            session.add(ReviewLike(review_id=review_id, user_id=user_id))
        session.commit()
        return existing is None


def reply_to_review(review_id: int, text: str) -> str | None:
    text = text.strip()
    if len(text) < 2:
        return "Write a reply first."
    if len(text) > MAX_REPLY:
        return f"Replies are limited to {MAX_REPLY} characters."
    if problem := content_rules.screen(text):
        return problem
    with db_session() as session:
        review = session.get(Review, review_id)
        if review is None:
            return "That review no longer exists."
        review.reply, review.reply_at = text, now()
        session.add(review)
        session.commit()
        author, product_id = review.user_id, review.product_id
    notify(
        author,
        "reply",
        "The seller replied to your review",
        text[:120],
        f"/product/{product_id}",
    )
    return None


def delete_reply(review_id: int) -> None:
    with db_session() as session:
        if review := session.get(Review, review_id):
            review.reply, review.reply_at = "", None
            session.add(review)
            session.commit()
