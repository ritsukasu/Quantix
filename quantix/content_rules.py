"""Rules for user-written public text (reviews and seller replies). The wording matches /content-policy."""

import re

URL = re.compile(
    r"(https?://|www\.|\b[a-z0-9-]+\.(com|net|org|ph|io|me|ly|gg|xyz|shop)\b)", re.I
)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?\d[\s().-]?){9,}")
OFFENSIVE = re.compile(
    r"\b(fuck\w*|shit\w*|bitch\w*|asshole\w*|bastard\w*|cunt\w*|dickhead\w*|nigg\w+|faggot\w*|retard\w*|"
    r"putang\w*|tangina\w*|puta|gago|gaga|ulol|tarantado\w*|pakyu|punyeta\w*)\b",
    re.I,
)


def screen(text: str) -> str | None:
    """Returns a short reason when the text breaks the content policy, otherwise None."""
    if URL.search(text) or EMAIL.search(text):
        return "Links and email addresses are not allowed in reviews. See the content policy."
    if PHONE.search(text):
        return "Please remove phone numbers and other personal details. See the content policy."
    if OFFENSIVE.search(text):
        return "Please remove offensive language. See the content policy."
    return None
