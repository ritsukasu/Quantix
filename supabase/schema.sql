-- Quantix schema for Supabase. Safe to run more than once.

CREATE TABLE IF NOT EXISTS app_meta (
	key VARCHAR NOT NULL, 
	value VARCHAR NOT NULL, 
	PRIMARY KEY (key)
);

CREATE TABLE IF NOT EXISTS order_events (
	id SERIAL NOT NULL, 
	order_id INTEGER NOT NULL, 
	key VARCHAR NOT NULL, 
	title VARCHAR NOT NULL, 
	detail VARCHAR NOT NULL, 
	occurs_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS order_items (
	id SERIAL NOT NULL, 
	order_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	sku VARCHAR NOT NULL, 
	name VARCHAR NOT NULL, 
	image_url VARCHAR NOT NULL, 
	qty INTEGER NOT NULL, 
	unit_price FLOAT NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS orders (
	id SERIAL NOT NULL, 
	code VARCHAR NOT NULL, 
	user_id INTEGER NOT NULL, 
	customer VARCHAR NOT NULL, 
	ship_email VARCHAR NOT NULL, 
	ship_phone VARCHAR NOT NULL, 
	ship_address VARCHAR NOT NULL, 
	subtotal FLOAT NOT NULL, 
	shipping_fee FLOAT NOT NULL, 
	total FLOAT NOT NULL, 
	note VARCHAR NOT NULL, 
	payment_method VARCHAR NOT NULL, 
	payment_ref VARCHAR NOT NULL, 
	pay_by TIMESTAMP WITHOUT TIME ZONE, 
	paid_at TIMESTAMP WITHOUT TIME ZONE, 
	status VARCHAR NOT NULL, 
	courier VARCHAR NOT NULL, 
	tracking_no VARCHAR NOT NULL, 
	cancel_reason VARCHAR NOT NULL, 
	rating INTEGER NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS products (
	id SERIAL NOT NULL, 
	sku VARCHAR NOT NULL, 
	name VARCHAR NOT NULL, 
	brand VARCHAR NOT NULL, 
	category VARCHAR NOT NULL, 
	description TEXT DEFAULT '' NOT NULL, 
	image_url VARCHAR NOT NULL, 
	price FLOAT NOT NULL, 
	compare_at FLOAT NOT NULL, 
	stock INTEGER NOT NULL, 
	min_stock INTEGER NOT NULL, 
	max_stock INTEGER NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	gallery TEXT DEFAULT '' NOT NULL, 
	archived INTEGER DEFAULT 0 NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS purchase_orders (
	id SERIAL NOT NULL, 
	supplier_id INTEGER NOT NULL, 
	supplier VARCHAR NOT NULL, 
	product_id INTEGER NOT NULL, 
	product VARCHAR NOT NULL, 
	qty INTEGER NOT NULL, 
	unit_cost FLOAT NOT NULL, 
	status VARCHAR NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	expected_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS review_likes (
	id SERIAL NOT NULL, 
	review_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS review_media (
	id SERIAL NOT NULL, 
	review_id INTEGER NOT NULL, 
	kind VARCHAR NOT NULL, 
	source VARCHAR NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS reviews (
	id SERIAL NOT NULL, 
	product_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	author VARCHAR NOT NULL, 
	rating INTEGER NOT NULL, 
	body VARCHAR NOT NULL, 
	verified BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	reply VARCHAR NOT NULL, 
	reply_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS suppliers (
	id SERIAL NOT NULL, 
	name VARCHAR NOT NULL, 
	email VARCHAR NOT NULL, 
	lead_days INTEGER NOT NULL, 
	categories VARCHAR DEFAULT '' NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
);

CREATE TABLE IF NOT EXISTS users (
	id SERIAL NOT NULL, 
	username VARCHAR NOT NULL, 
	password_hash VARCHAR NOT NULL, 
	role VARCHAR NOT NULL, 
	full_name VARCHAR NOT NULL, 
	email VARCHAR NOT NULL, 
	phone VARCHAR NOT NULL, 
	gender VARCHAR NOT NULL, 
	birthdate DATE, 
	avatar_url VARCHAR NOT NULL, 
	address VARCHAR NOT NULL, 
	city VARCHAR NOT NULL, 
	province VARCHAR NOT NULL, 
	postal_code VARCHAR NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS notifications (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	kind VARCHAR NOT NULL, 
	title VARCHAR NOT NULL, 
	body VARCHAR NOT NULL, 
	link VARCHAR NOT NULL, 
	is_read BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_sessions (
	id SERIAL NOT NULL, 
	token_hash VARCHAR NOT NULL, 
	user_id INTEGER NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	last_seen TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

ALTER TABLE "app_meta" ADD COLUMN IF NOT EXISTS "value" VARCHAR;
ALTER TABLE "order_events" ADD COLUMN IF NOT EXISTS "order_id" INTEGER;
ALTER TABLE "order_events" ADD COLUMN IF NOT EXISTS "key" VARCHAR;
ALTER TABLE "order_events" ADD COLUMN IF NOT EXISTS "title" VARCHAR;
ALTER TABLE "order_events" ADD COLUMN IF NOT EXISTS "detail" VARCHAR;
ALTER TABLE "order_events" ADD COLUMN IF NOT EXISTS "occurs_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "order_id" INTEGER;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "product_id" INTEGER;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "sku" VARCHAR;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "name" VARCHAR;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "image_url" VARCHAR;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "qty" INTEGER;
ALTER TABLE "order_items" ADD COLUMN IF NOT EXISTS "unit_price" FLOAT;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "code" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "user_id" INTEGER;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "customer" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "ship_email" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "ship_phone" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "ship_address" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "subtotal" FLOAT;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "shipping_fee" FLOAT;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "total" FLOAT;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "note" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "payment_method" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "payment_ref" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "pay_by" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "paid_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "status" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "courier" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "tracking_no" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "cancel_reason" VARCHAR;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "rating" INTEGER;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "sku" VARCHAR;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "name" VARCHAR;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "brand" VARCHAR;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "category" VARCHAR;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "description" TEXT DEFAULT '';
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "image_url" VARCHAR;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "price" FLOAT;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "compare_at" FLOAT;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "stock" INTEGER;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "min_stock" INTEGER;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "max_stock" INTEGER;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "gallery" TEXT DEFAULT '' NOT NULL;
ALTER TABLE "products" ADD COLUMN IF NOT EXISTS "archived" INTEGER DEFAULT 0 NOT NULL;
ALTER TABLE "suppliers" ADD COLUMN IF NOT EXISTS "categories" VARCHAR DEFAULT '' NOT NULL;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "supplier_id" INTEGER;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "supplier" VARCHAR;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "product_id" INTEGER;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "product" VARCHAR;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "qty" INTEGER;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "unit_cost" FLOAT;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "status" VARCHAR;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "purchase_orders" ADD COLUMN IF NOT EXISTS "expected_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "review_likes" ADD COLUMN IF NOT EXISTS "review_id" INTEGER;
ALTER TABLE "review_likes" ADD COLUMN IF NOT EXISTS "user_id" INTEGER;
ALTER TABLE "review_media" ADD COLUMN IF NOT EXISTS "review_id" INTEGER;
ALTER TABLE "review_media" ADD COLUMN IF NOT EXISTS "kind" VARCHAR;
ALTER TABLE "review_media" ADD COLUMN IF NOT EXISTS "source" VARCHAR;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "product_id" INTEGER;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "user_id" INTEGER;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "author" VARCHAR;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "rating" INTEGER;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "body" VARCHAR;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "verified" BOOLEAN;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "reply" VARCHAR;
ALTER TABLE "reviews" ADD COLUMN IF NOT EXISTS "reply_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "suppliers" ADD COLUMN IF NOT EXISTS "name" VARCHAR;
ALTER TABLE "suppliers" ADD COLUMN IF NOT EXISTS "email" VARCHAR;
ALTER TABLE "suppliers" ADD COLUMN IF NOT EXISTS "lead_days" INTEGER;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "username" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "password_hash" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "role" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "full_name" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "email" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "phone" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "gender" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "birthdate" DATE;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "avatar_url" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "address" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "city" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "province" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "postal_code" VARCHAR;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "users" ADD COLUMN IF NOT EXISTS "suspended" BOOLEAN NOT NULL DEFAULT false;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "user_id" INTEGER;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "kind" VARCHAR;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "title" VARCHAR;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "body" VARCHAR;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "link" VARCHAR;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "is_read" BOOLEAN;
ALTER TABLE "notifications" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "user_sessions" ADD COLUMN IF NOT EXISTS "token_hash" VARCHAR;
ALTER TABLE "user_sessions" ADD COLUMN IF NOT EXISTS "user_id" INTEGER;
ALTER TABLE "user_sessions" ADD COLUMN IF NOT EXISTS "created_at" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "user_sessions" ADD COLUMN IF NOT EXISTS "last_seen" TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE "user_sessions" ADD COLUMN IF NOT EXISTS "expires_at" TIMESTAMP WITHOUT TIME ZONE;

CREATE INDEX IF NOT EXISTS ix_order_events_order_id ON order_events (order_id);
CREATE INDEX IF NOT EXISTS ix_order_items_order_id ON order_items (order_id);
CREATE INDEX IF NOT EXISTS ix_orders_user_id ON orders (user_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_orders_code ON orders (code);
CREATE UNIQUE INDEX IF NOT EXISTS ix_products_sku ON products (sku);
CREATE INDEX IF NOT EXISTS ix_review_likes_review_id ON review_likes (review_id);
CREATE INDEX IF NOT EXISTS ix_review_likes_user_id ON review_likes (user_id);
CREATE INDEX IF NOT EXISTS ix_review_media_review_id ON review_media (review_id);
CREATE INDEX IF NOT EXISTS ix_reviews_user_id ON reviews (user_id);
CREATE INDEX IF NOT EXISTS ix_reviews_product_id ON reviews (product_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_users_username ON users (username);
CREATE INDEX IF NOT EXISTS ix_notifications_created_at ON notifications (created_at);
CREATE INDEX IF NOT EXISTS ix_notifications_user_id ON notifications (user_id);
CREATE INDEX IF NOT EXISTS ix_user_sessions_user_id ON user_sessions (user_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_user_sessions_token_hash ON user_sessions (token_hash);

ALTER TABLE "app_meta" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "order_events" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "order_items" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "orders" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "products" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "purchase_orders" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "review_likes" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "review_media" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "reviews" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "suppliers" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "users" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "notifications" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "user_sessions" ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;

-- vouchers (added later; the app also creates this table and seeds the codes on start)
CREATE TABLE IF NOT EXISTS vouchers (
	id SERIAL PRIMARY KEY,
	code VARCHAR NOT NULL UNIQUE,
	title VARCHAR NOT NULL DEFAULT '',
	kind VARCHAR NOT NULL DEFAULT 'fixed',
	value DOUBLE PRECISION NOT NULL DEFAULT 0,
	min_spend DOUBLE PRECISION NOT NULL DEFAULT 0,
	max_discount DOUBLE PRECISION NOT NULL DEFAULT 0,
	active INTEGER NOT NULL DEFAULT 1
);
ALTER TABLE "vouchers" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "voucher_code" VARCHAR DEFAULT '' NOT NULL;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "discount" DOUBLE PRECISION DEFAULT 0 NOT NULL;
ALTER TABLE "orders" ADD COLUMN IF NOT EXISTS "gateway_id" VARCHAR DEFAULT '' NOT NULL;

-- Customer service: tickets and their message threads
create table if not exists public.support_tickets (
  id serial primary key,
  user_id integer not null,
  customer text not null default '',
  category text not null default 'Other',
  order_code text not null default '',
  subject text not null default '',
  status text not null default 'open',
  created_at timestamp not null default now(),
  updated_at timestamp not null default now()
);
create index if not exists ix_support_tickets_user_id on public.support_tickets (user_id);
create index if not exists ix_support_tickets_updated_at on public.support_tickets (updated_at);
create table if not exists public.support_messages (
  id serial primary key,
  ticket_id integer not null,
  from_admin boolean not null default false,
  body text not null default '',
  created_at timestamp not null default now()
);
create index if not exists ix_support_messages_ticket_id on public.support_messages (ticket_id);
alter table public.support_tickets enable row level security;
alter table public.support_messages enable row level security;

-- Email verification, password reset and live admin tabs
ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified BOOLEAN DEFAULT FALSE;
CREATE TABLE IF NOT EXISTS auth_codes (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  purpose VARCHAR NOT NULL DEFAULT 'verify',
  code_hash VARCHAR NOT NULL DEFAULT '',
  attempts INTEGER NOT NULL DEFAULT 0,
  used BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  expires_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_auth_codes_user_id ON auth_codes(user_id);
CREATE TABLE IF NOT EXISTS live_tabs (token VARCHAR PRIMARY KEY, seen_at TIMESTAMP NOT NULL DEFAULT now());
ALTER TABLE auth_codes ENABLE ROW LEVEL SECURITY;
ALTER TABLE live_tabs ENABLE ROW LEVEL SECURITY;
CREATE TABLE IF NOT EXISTS login_attempts (
  key VARCHAR PRIMARY KEY,
  failures INTEGER NOT NULL DEFAULT 0,
  window_start TIMESTAMP NOT NULL DEFAULT now(),
  locked_until TIMESTAMP
);
ALTER TABLE login_attempts ENABLE ROW LEVEL SECURITY;

CREATE TABLE IF NOT EXISTS stock_movements (
  id SERIAL PRIMARY KEY,
  product_id INTEGER NOT NULL,
  sku VARCHAR NOT NULL DEFAULT '',
  product_name VARCHAR NOT NULL DEFAULT '',
  change INTEGER NOT NULL DEFAULT 0,
  stock_after INTEGER NOT NULL DEFAULT 0,
  reason VARCHAR NOT NULL DEFAULT '',
  ref VARCHAR NOT NULL DEFAULT '',
  actor VARCHAR NOT NULL DEFAULT '',
  created_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_stock_movements_product_id ON stock_movements(product_id);
CREATE INDEX IF NOT EXISTS ix_stock_movements_created_at ON stock_movements(created_at);
ALTER TABLE stock_movements ENABLE ROW LEVEL SECURITY;
