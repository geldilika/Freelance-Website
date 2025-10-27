# Restaurant Ordering – Flask (Owners, Customers, Public)

Flask + SQLAlchemy app for a small restaurant:
- **Public pages** (no login): landing, menu, reviews
- **Customer pages**: browse menu, basket, place orders, chat, view order status
- **Owner pages**: manage menu, view orders, set delivery window & status, chat, print menu, mark completed

## Quick start
# 1) Create venv and install
  - python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
  - pip install flask flask_sqlalchemy flask_wtf flask_bcrypt flask_login flask_migrate googlemaps

# 2) Set env (adjust paths/keys as needed)
  - export FLASK_APP=main.py
  - export FLASK_ENV=development
  - # export DATABASE_URL="sqlite:///app.db"   # if you switch from the default in main.py
  - # export SECRET_KEY="change-me"

# 3) Init DB (uses Flask-Migrate)
  - flask db init || true
  - flask db migrate -m "init"
  - flask db upgrade

# 4) Run
  - flask run
  - Roles & pages
  - You created separate HTML pages for owners, customers, and non-logged-in users.

## Public (no login)
  - / — home/landing
  - /menu — public menu
  - /review — list/add reviews
  - /Home_Review/<id> — review detail

## Customers
  - /register (GET, POST) — create account
  - /login (GET, POST) — sign in
  - /logout — sign out
  - /customerHome — customer dashboard
  - /customerMenu — menu with add-to-basket
  - /basket — view/update basket
  - /add_basket/<item_type>/<id>
  - /delete_basket/<id>
  - /add_quantity/<id>
  - /customerOrderHere (GET, POST) — checkout / address / phone
  - /customerChat (GET, POST), /customerChat/<id> — customer chat
  - /reviews/<id> / /Reviews — review pages

## Owner
  - /ownerMenu (GET, POST) — add items to starter/main/side/dessert/drinks
  - /viewOrders and /viewOrders/<id> — active orders
  - /complete_order/<id> — mark as completed
  - /completedOrders — archive
  - /ownerDelivery (GET, POST) — open/close delivery, set prep time, status
  - /ownerChat, /ownerChat/<id> — owner chat
  - /printMenu — printable menu view

## Data Model
  - Users: username, password hash, delivery flags (prep time, status)
  - Menu: starter, main, side, dessert, drinks (item, price, description)
  - Basket: per-user selected items + qty → linked to Order
  - Order: address, postcode, phone, min/max delivery time, status; OrderItem children
  - CompletedOrder: archive of finished orders
  - Review & Like
  - Chat: simple owner ↔ customer messaging

## Notes
  - Passwords are hashed (flask_bcrypt / Werkzeug).
  - Forms: Flask-WTF with basic validation.
  - Migrations: Flask-Migrate.
  - There are pages for owners, customers, and public as requested.
  - For production, add explicit access control (e.g., owner flag/role + @login_required) around owner routes.

## Common tweaks
  - Default DB: if main.py points to SQLite, you can keep it. To change, set SQLALCHEMY_DATABASE_URI (or DATABASE_URL) and re-migrate.
  - Secrets: set SECRET_KEY in env for CSRF sessions.
  - Owner role: add a boolean column (e.g., is_owner) and gate owner routes with @login_required + role checks.

## Dev tips
  - If templates don’t load, check templates/ and static/ structure and Jinja names used by render_template.
  - If forms don’t submit, confirm CSRF token is present ({{ form.csrf_token }}) in your HTML and SECRET_KEY is set.
