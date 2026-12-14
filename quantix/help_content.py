"""Help Centre content. Plain data so it is easy to edit and translate later."""

TOPICS = (
    (
        "orders",
        "package",
        "Orders & delivery",
        "Track a parcel, delivery times and fees",
    ),
    (
        "payments",
        "wallet",
        "Payments",
        "GCash, Maya, cards, bank transfer and cash on delivery",
    ),
    (
        "cancel",
        "undo-2",
        "Cancellations & refunds",
        "Cancel an order and get your money back",
    ),
    (
        "vouchers",
        "ticket-percent",
        "Vouchers & promos",
        "Use vouchers, discounts and free shipping",
    ),
    (
        "account",
        "user-round",
        "Account & security",
        "Profile, password and verified email",
    ),
    ("products", "star", "Products & reviews", "Stock, ratings and writing a review"),
)

FAQS = (
    (
        "orders",
        "How do I track my order?",
        "Open My orders, then tap the order. You will see each step (placed, confirmed, shipped, received, rated) with the courier and tracking number once it ships.",
    ),
    (
        "orders",
        "How long does delivery take and how much is shipping?",
        "Standard delivery takes 1 to 3 days and starts at ₱79. A FREESHIP voucher takes up to ₱149 off the shipping fee.",
    ),
    (
        "orders",
        "How do I confirm that I received my order?",
        "When your parcel is delivered, open the order and press Order received. This completes the order and lets you rate it.",
    ),
    (
        "orders",
        "Can I change my delivery address after ordering?",
        "The address is locked once the seller confirms the order. Cancel the order while it is still pending and place it again with the right address.",
    ),
    (
        "payments",
        "Which payment methods can I use?",
        "GCash, Maya, credit or debit card, bank transfer and cash on delivery. Online payments must be completed before the pay-by time shown on the order.",
    ),
    (
        "payments",
        "My payment is waiting. What do I do?",
        "Open the order under To pay and press Pay now before the deadline. Unpaid orders are cancelled automatically and the stock is released.",
    ),
    (
        "payments",
        "Is cash on delivery available?",
        "Yes. Choose Cash on delivery at checkout and pay the courier when the parcel arrives.",
    ),
    (
        "cancel",
        "How do I cancel an order?",
        "Open the order and press Cancel order while it is still pending or waiting for payment. Pick a reason and confirm. Shipped orders cannot be cancelled.",
    ),
    (
        "cancel",
        "When do I get my refund?",
        "Paid online orders that are cancelled before shipping are refunded to the same payment method. Cash on delivery orders have nothing to refund.",
    ),
    (
        "cancel",
        "Why was my order cancelled automatically?",
        "Online orders that are not paid before the deadline are cancelled, and the items go back on sale.",
    ),
    (
        "vouchers",
        "How do I use a voucher?",
        "In your cart, tap Select voucher, pick one or type a code, then press OK. The saving shows in your order summary and again at checkout.",
    ),
    (
        "vouchers",
        "Why can't I apply a voucher?",
        "Each voucher has a minimum spend and is limited to one per order. Check the voucher card for the minimum and make sure the items you ticked reach it.",
    ),
    (
        "vouchers",
        "Do vouchers cost anything?",
        "No. Vouchers are free for every customer. You do not need to sign up for a promotion.",
    ),
    (
        "account",
        "How do I change my password?",
        "Open Profile, go to Security and set a new password. Forgot it? Use Forgot your password on the sign-in page.",
    ),
    (
        "account",
        "Do I have to verify my email?",
        "No. Verifying is optional. A green check next to your email in Profile means it is verified, which also lets you reset your password by email.",
    ),
    (
        "account",
        "Can I sign in with my email?",
        "Yes. Sign in with either your username or your email address.",
    ),
    (
        "products",
        "How do I rate or review a product?",
        "After an order is received, rate it from the order page. The stars also appear on each product's reviews. You can change them any time, and add photos and comments from the product page.",
    ),
    (
        "products",
        "Why is a product out of stock?",
        "Stock is shared live with every customer. When it reaches zero the product is marked out of stock until the seller restocks.",
    ),
)


QUICK = (
    ("Where is my order?", "Delivery problem"),
    ("I want to cancel my order", "Order issue"),
    ("My payment went through but the order is unpaid", "Payment or refund"),
    ("When will I get my refund?", "Payment or refund"),
    ("The item arrived damaged", "Order issue"),
    ("Is this item still in stock?", "Product question"),
)
CATEGORY_ICONS = {
    "Order issue": "package",
    "Payment or refund": "wallet",
    "Delivery problem": "truck",
    "Product question": "shopping-bag",
    "Report a review or user": "flag",
    "Other": "message-circle",
}
