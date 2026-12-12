"""Розрахунок вартості замовлення."""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

MEDIUM_ORDER_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000

CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}

WELCOME_DISCOUNT = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50

DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
REDUCED_INTERNATIONAL_DELIVERY = 100


def _items_total(items):
    total = 0

    for item in items:
        if not (item["quantity"] > 0 and item["price"] > 0):
            continue

        line = item["price"] * item["quantity"]

        if item["quantity"] >= BULK_QUANTITY:
            line -= line * BULK_DISCOUNT

        total += line

    return total


def _apply_customer_discount(total, customer_type):
    for name, (medium_rate, large_rate) in CUSTOMER_DISCOUNTS.items():
        if customer_type == name:
            if total > LARGE_ORDER_THRESHOLD:
                return total - total * large_rate

            if total > MEDIUM_ORDER_THRESHOLD:
                return total - total * medium_rate

            break

    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        total -= total * WELCOME_DISCOUNT

    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total -= SPRING_DISCOUNT

    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0

    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_DELIVERY

    # Невідомий регіон обробляємо за міжнародним тарифом.
    return REDUCED_INTERNATIONAL_DELIVERY if total > DELIVERY_THRESHOLD else INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_total(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total += _delivery_cost(total, region)

    if total < 0:
        total = 0

    return round(total, 2)
