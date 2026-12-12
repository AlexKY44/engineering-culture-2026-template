import pytest

from legacy.pricing import calculate_order_total


def test_empty_order():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_zero_quantity():
    items = [{"price": 100, "quantity": 0}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_quantity():
    items = [{"price": 100, "quantity": -1}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_price():
    items = [{"price": -100, "quantity": 2}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_single_item():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_nine_items_no_bulk_discount():
    items = [{"price": 10, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 90.0


def test_ten_items_get_bulk_discount():
    items = [{"price": 10, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_regular_at_500():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_above_500():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_at_1000():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_above_1000():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 1080.0


def test_vip_at_500():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 500.0


def test_vip_above_500():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_vip_at_1000():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 900.0


def test_vip_above_1000():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "vip", None, "local") == 1020.0


def test_staff_at_500():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 500.0


def test_staff_above_500():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_at_1000():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 850.0


def test_staff_above_1000():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_unknown_customer():
    items = [{"price": 1200, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "local") == 1200.0


def test_welcome_promo():
    items = [{"price": 200, "quantity": 1}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


@pytest.mark.parametrize(
    ("price", "expected"),
    [(300, 300.0), (301, 251.0), (400, 350.0)],
)
def test_spring_promo_boundary(price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == expected


def test_unknown_promo():
    items = [{"price": 200, "quantity": 1}]
    assert calculate_order_total(items, "regular", "INVALID", "local") == 200.0


def test_national_delivery_at_800():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "national") == 860.0


def test_national_delivery_above_800():
    items = [{"price": 801, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "national") == 801.0


def test_international_delivery_at_800():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "international") == 950.0


def test_international_delivery_above_800():
    items = [{"price": 801, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "international") == 901.0


def test_delivery_calculated_after_promo():
    items = [{"price": 820, "quantity": 1}]
    assert calculate_order_total(items, "unknown", "WELCOME", "national") == 839.0


def test_multiple_order_lines():
    items = [
        {"price": 100, "quantity": 2},
        {"price": 50, "quantity": 3},
    ]
    assert calculate_order_total(items, "regular", None, "local") == 350.0


def test_total_is_rounded():
    items = [{"price": 10.123, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 10.12


def test_unknown_region_uses_international_delivery():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "unknown", None, "unknown") == 950.0
