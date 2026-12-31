# BiteRush - Online Food Delivery

BiteRush is a full-stack Flask and SQLite food ordering application. Customers can browse restaurants and menus, search by cuisine, manage a cart, place orders, and track delivery status. Restaurant staff and administrators have role-based dashboards.

## Features

- Customer registration and login
- Restaurant and cuisine search
- Detailed menus and cart management
- Checkout with card or cash payment
- Order history and delivery tracking
- Restaurant order management
- Admin analytics and account overview

## Run locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

The SQLite database is created and seeded automatically on first request.

## Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Customer | alex@example.com | password |
| Restaurant | manager@bites.com | password |
| Admin | admin@bites.com | password |

## Project structure

```text
app.py
requirements.txt
static/css/style.css
templates/
database/food_delivery.db
```
