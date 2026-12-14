"""Copy product photos from other shops' sites into your own Supabase Storage bucket.

Reads QUANTIX_DB_URL, SUPABASE_URL and SUPABASE_SERVICE_KEY from the environment or .env.
Shows what it would do unless --apply is given. Safe to run again: images already in your bucket are skipped.

    python scripts/mirror_product_images.py            # dry run
    python scripts/mirror_product_images.py --apply
"""

import argparse
import hashlib
import ipaddress
import socket
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx  # noqa: E402
from sqlmodel import select  # noqa: E402

from quantix.db import db_session  # noqa: E402
from quantix.models import Product  # noqa: E402
from quantix.services import storage  # noqa: E402

MAX_BYTES = 8 * 1024 * 1024
EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif", "image/avif": "avif"}
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; QuantixImageMirror/1.0)", "Accept": "image/*"}


def public_address(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    return bool(infos) and all(ipaddress.ip_address(info[4][0]).is_global for info in infos)


def download(url: str) -> tuple[bytes, str]:
    parts = urlparse(url)
    if parts.scheme != "https" or not parts.hostname or not public_address(parts.hostname):
        raise ValueError("only public https addresses are fetched")
    with httpx.stream("GET", url, headers=HEADERS, timeout=30.0, follow_redirects=False) as reply:
        if reply.status_code != 200:
            raise ValueError(f"HTTP {reply.status_code}")
        kind = reply.headers.get("content-type", "").split(";")[0].strip().lower()
        if kind not in EXTENSIONS:
            raise ValueError(f"not an image ({kind or 'unknown type'})")
        body = bytearray()
        for chunk in reply.iter_bytes():
            body.extend(chunk)
            if len(body) > MAX_BYTES:
                raise ValueError("larger than 8 MB")
    return bytes(body), kind


def mirror(url: str, own: str, cache: dict[str, str]) -> str:
    if url in cache:
        return cache[url]
    data, kind = download(url)
    name = f"products/{hashlib.sha256(url.encode()).hexdigest()[:24]}.{EXTENSIONS[kind]}"
    cache[url] = storage.put_bytes(name, data, kind)
    return cache[url]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="download, upload and update the database")
    args = parser.parse_args()
    if not storage.enabled():
        print("Set SUPABASE_URL and SUPABASE_SERVICE_KEY first (environment or .env).")
        return 1
    own = storage.public_url("")
    cache: dict[str, str] = {}
    copied = skipped = failed = 0
    with db_session() as session:
        for product in session.exec(select(Product)).all():
            urls = [product.image_url, *[u for u in product.gallery.splitlines() if u.strip()]]
            replaced: dict[str, str] = {}
            for url in dict.fromkeys(u.strip() for u in urls if u.strip().startswith("http")):
                if url.startswith(own):
                    skipped += 1
                    continue
                if not args.apply:
                    print(f"would copy  {product.sku}  {urlparse(url).netloc}")
                    copied += 1
                    continue
                try:
                    replaced[url] = mirror(url, own, cache)
                    copied += 1
                except (ValueError, httpx.HTTPError, storage.StorageError) as error:
                    failed += 1
                    print(f"failed      {product.sku}  {urlparse(url).netloc}: {error}")
            if replaced:
                product.image_url = replaced.get(product.image_url.strip(), product.image_url)
                product.gallery = "\n".join(replaced.get(u.strip(), u.strip()) for u in product.gallery.splitlines() if u.strip())
                session.add(product)
        if args.apply:
            session.commit()
    verb = "copied" if args.apply else "to copy"
    print(f"{verb}: {copied}   already in your storage: {skipped}   failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
