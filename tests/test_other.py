"""Payment, Postcode, Image and Stream test cases (docs/test-cases/other.md)."""
import json

import pytest

from test_invoices import PAYMENTS

ADDRESS = {"country": "US", "postcode": "90210", "house_number": "42"}


def known(reason):
    """Mark a confirmed defect: the test must keep failing until it is fixed."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


NOT_CHECKED = "FND-49: payment check reports success for an unknown method or an empty body"
BAD_COUNT = "FND-50: payment check accepts an instalment count of 0 or 5"


def check_payment(api, method, details):
    return api.post("/payment/check", json={"payment_method": method, "payment_details": details})


def assert_rejected(response):
    assert response.status_code == 422, response.text[:200]
    assert "success" not in response.text.lower(), response.text[:200]


@pytest.mark.parametrize("method", list(PAYMENTS), ids=lambda method: f"TC-PAY-01 {method}")
def test_valid_payment(api, method):
    response = check_payment(api, method, PAYMENTS[method])
    assert response.status_code == 200, response.text[:200]
    assert response.json()["message"]


@known(NOT_CHECKED)
def test_tc_pay_02_unknown_method(api):
    assert_rejected(check_payment(api, "cheque", {}))


@pytest.mark.parametrize(
    "method, field, value",
    [
        ("bank-transfer", "account_number", "abc!@#"),
        ("credit-card", "credit_card_number", "123"),
        ("credit-card", "expiration_date", "13/2020"),
        ("credit-card", "cvv", "1"),
        ("gift-card", "gift_card_number", "!!"),
    ],
    ids=[
        "TC-PAY-03 account number",
        "TC-PAY-03 card number",
        "TC-PAY-03 expiry date",
        "TC-PAY-03 cvv",
        "TC-PAY-03 gift card",
    ],
)
def test_invalid_payment_details(api, method, field, value):
    assert_rejected(check_payment(api, method, {**PAYMENTS[method], field: value}))


@known(NOT_CHECKED)
def test_tc_pay_04_empty_body(api):
    assert_rejected(api.post("/payment/check", json={}))


@pytest.mark.parametrize(
    "count",
    [
        pytest.param("0", id="TC-PAY-05 0", marks=known(BAD_COUNT)),
        pytest.param("5", id="TC-PAY-05 5", marks=known(BAD_COUNT)),
        pytest.param("abc", id="TC-PAY-05 abc"),
    ],
)
def test_invalid_installment_count(api, count):
    assert_rejected(check_payment(api, "buy-now-pay-later", {"monthly_installments": count}))


def lookup(api, **params):
    return api.get("/postcode-lookup", params=params)


def test_tc_post_01_look_up(api):
    response = lookup(api, **ADDRESS)
    assert response.status_code == 200, response.text[:200]
    for field in ["street", "city", "state", "country", "postcode"]:
        assert response.json()[field], field


def test_tc_post_02_same_input_same_result(api):
    first, second = lookup(api, **ADDRESS), lookup(api, **ADDRESS)
    assert first.status_code == 200
    assert first.json() == second.json()


@pytest.mark.parametrize("field", ["country", "postcode"], ids=lambda field: f"TC-POST-03 no {field}")
def test_missing_parameter(api, field):
    params = dict(ADDRESS)
    del params[field]
    response = lookup(api, **params)
    assert response.status_code == 422, response.text[:200]


@pytest.mark.parametrize(
    "field, limit",
    [("country", 40), ("postcode", 10), ("house_number", 10)],
    ids=["TC-POST-04 country", "TC-POST-04 postcode", "TC-POST-04 house_number"],
)
def test_length_limits(api, field, limit):
    value = "1" * limit if field != "country" else "a" * limit
    assert lookup(api, **{**ADDRESS, field: value}).status_code < 500
    response = lookup(api, **{**ADDRESS, field: value + value[0]})
    assert response.status_code == 422, response.text[:200]


def test_tc_post_05_postcode_of_another_format(api):
    response = lookup(api, country="NL", postcode="1011")
    assert response.status_code == 422, response.text[:200]


def test_tc_img_01_list(api):
    response = api.get("/images")
    assert response.status_code == 200
    assert isinstance(response.json(), list) and response.json()


def test_tc_img_02_items_match_the_contract(api):
    for item in api.get("/images").json():
        for field in ["id", "file_name", "title"]:
            assert item.get(field), f"{field} is missing: {item}"


def stream(api, headers=None, **params):
    params.setdefault("interval", 100)
    return api.get("/sales-stream", params=params, headers=headers)


def events(response):
    """Parse an event stream into a list of {event, id, data} dictionaries."""
    assert response.status_code == 200, response.text[:200]
    found = []
    for block in response.text.replace("\r\n", "\n").split("\n\n"):
        fields = dict(line.split(":", 1) for line in block.split("\n") if ":" in line and line[0] != ":")
        if "event" in fields:
            found.append({name: value.strip() for name, value in fields.items()})
    return found


def sales(response):
    return [event for event in events(response) if event["event"] == "sale"]


def payloads(response):
    return [json.loads(event["data"]) for event in sales(response)]


def product_of(sale):
    product = sale.get("product_id") or sale.get("product_name") or sale.get("product")
    if isinstance(product, dict):
        product = product.get("id") or product.get("name")
    assert product, f"No product in the sale: {sale}"
    return product


def test_tc_sse_01_default_stream(api):
    response = stream(api)
    names = [event["event"] for event in events(response)]
    assert response.headers["Content-Type"].startswith("text/event-stream")
    assert names[0] == "open" and names[-1] == "end", names


@pytest.mark.parametrize("limit", [1, 50], ids=lambda limit: f"TC-SSE-02 limit {limit}")
def test_limit(api, limit):
    assert 0 < len(sales(stream(api, limit=limit))) <= limit


@pytest.mark.parametrize("limit", ["0", "51", "abc"], ids=lambda limit: f"TC-SSE-03 limit {limit}")
def test_limit_out_of_range(api, limit):
    response = stream(api, limit=limit)
    assert response.status_code in (200, 422), response.text[:200]
    if response.status_code == 200:
        assert len(sales(response)) <= 50


@pytest.mark.parametrize("interval", [99, 3001], ids=lambda value: f"TC-SSE-04 interval {value}")
def test_interval_out_of_range(api, interval):
    response = stream(api, interval=interval, limit=1)
    assert response.status_code in (200, 422), response.text[:200]


def test_tc_sse_05_same_seed_same_sequence(api):
    first, second = [
        [(product_of(sale), sale["quantity"]) for sale in payloads(stream(api, seed=42, limit=5))]
        for _ in range(2)
    ]
    assert first and first == second


def test_tc_sse_06_ids_increase(api):
    ids = [int(event["id"]) for event in sales(stream(api, limit=5))]
    assert len(ids) > 1
    assert all(earlier < later for earlier, later in zip(ids, ids[1:])), ids


def test_tc_sse_07_resume_numbering(api):
    response = stream(api, headers={"Last-Event-ID": "100"}, limit=3)
    ids = [int(event["id"]) for event in sales(response)]
    assert ids and min(ids) > 100, ids


def test_tc_sse_08_sale_payload(api):
    items = payloads(stream(api, limit=3))
    assert items
    for sale in items:
        assert sale["remaining_stock"] >= 0, sale


def test_tc_sse_09_sold_out_product(api):
    stock = {}
    for sale in payloads(stream(api, seed=7, limit=50)):
        product = product_of(sale)
        assert stock.get(product) != 0, f"Sold again after selling out: {sale}"
        if product in stock:
            assert sale["remaining_stock"] < stock[product], sale
        stock[product] = sale["remaining_stock"]
