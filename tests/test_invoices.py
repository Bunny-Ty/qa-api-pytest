"""Invoice test cases (docs/test-cases/invoice.md). Function names and ids carry the case ID."""
import os
import subprocess
import time
import uuid
from datetime import date

import pytest

from conftest import logged_in_client, new_customer_data

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"
STATUSES = ["AWAITING_FULFILLMENT", "ON_HOLD", "AWAITING_SHIPMENT", "SHIPPED", "COMPLETED"]
BILLING_FIELDS = [
    "billing_street",
    "billing_city",
    "billing_state",
    "billing_country",
    "billing_postal_code",
]
PAYMENTS = {
    "bank-transfer": {
        "bank_name": "Test Bank",
        "account_name": "Test Customer",
        "account_number": "123456789",
    },
    "cash-on-delivery": {},
    "credit-card": {
        "credit_card_number": "1111-2222-3333-4444",
        "expiration_date": f"12/{date.today().year + 2}",
        "cvv": "123",
        "card_holder_name": "Test Customer",
    },
    "buy-now-pay-later": {"monthly_installments": "3"},
    "gift-card": {"gift_card_number": "TESTGIFT12345678", "validation_code": "AB12"},
}


def new_customer(api):
    """Register a customer and return a logged in client with its user id."""
    data = new_customer_data()
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    client = logged_in_client(data["email"], data["password"])
    client.user_id = response.json()["id"]
    return client


def buyable(api):
    items = api.get("/products").json()["data"]
    products = [item for item in items if item["in_stock"] and not item["is_rental"]]
    assert len(products) >= 2, "Not enough products in stock"
    return products[:2]


def filled_cart(api, lines):
    """Create a cart from [(product id, quantity)] and return its id."""
    cart_id = api.post("/carts").json()["id"]
    for product_id, quantity in lines:
        response = api.post(f"/carts/{cart_id}", json={"product_id": product_id, "quantity": quantity})
        assert response.status_code == 200, response.text
    return cart_id


def billing(api):
    """An address that matches the postcode lookup."""
    lookup = {"country": "US", "postcode": "90210", "house_number": "42"}
    address = api.get("/postcode-lookup", params=lookup).json()
    return {
        "billing_street": address["street"],
        "billing_city": address["city"],
        "billing_state": address["state"],
        "billing_country": address["country"],
        "billing_postal_code": address["postcode"],
    }


def payload(api, method="bank-transfer", lines=None):
    lines = lines or [(buyable(api)[0]["id"], 1)]
    return {
        **billing(api),
        "payment_method": method,
        "payment_details": PAYMENTS.get(method, {}),
        "cart_id": filled_cart(api, lines),
    }


def place(client, **options):
    """Place an order and return (request body, created invoice)."""
    body = payload(client, **options)
    response = client.post("/invoices", json=body)
    assert response.status_code in (200, 201), response.text
    return body, response.json()


def total_invoices(client):
    return client.get("/invoices").json()["total"]


def read(client, invoice_id):
    return client.get(f"/invoices/{invoice_id}")


def known(reason):
    """Mark a confirmed defect: the test must keep failing until it is fixed."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


@pytest.fixture
def owner(api):
    return new_customer(api)


@pytest.fixture
def other(api):
    return new_customer(api)


@pytest.fixture
def order(owner):
    return place(owner)


@pytest.fixture
def invoice(order):
    return order[1]


def test_tc_inv_01_create(owner):
    response = owner.post("/invoices", json=payload(owner))
    assert response.status_code in (200, 201), response.text
    assert response.json()["id"] and response.json()["invoice_number"]


@known("FND-22: create returns 201, documented 200")
def test_tc_inv_01_documented_status(owner):
    response = owner.post("/invoices", json=payload(owner))
    assert response.status_code == 200, response.text


@pytest.mark.parametrize(
    "method",
    ["cash-on-delivery", "credit-card", "buy-now-pay-later", "gift-card"],
    ids=lambda method: f"TC-INV-02 {method}",
)
def test_create_with_each_payment_method(owner, method):
    _, created = place(owner, method=method)
    assert read(owner, created["id"]).json()["payment"]["payment_method"] == method


def test_tc_inv_03_totals_match_the_cart(owner):
    first, second = buyable(owner)
    _, created = place(owner, lines=[(first["id"], 2), (second["id"], 1)])
    body = read(owner, created["id"]).json()

    quantities = {line["product_id"]: line["quantity"] for line in body["invoicelines"]}
    assert quantities == {first["id"]: 2, second["id"]: 1}

    expected = first["price"] * 2 + second["price"]
    assert body["subtotal"] == pytest.approx(expected, abs=0.01)
    discounts = (body["additional_discount_amount"] or 0) + (body["eco_discount_amount"] or 0)
    assert body["total"] == pytest.approx(body["subtotal"] - discounts, abs=0.01)


def test_tc_inv_04_create_without_token(api):
    response = api.post("/invoices", json=payload(api))
    assert response.status_code == 401, response.text


@pytest.mark.parametrize(
    "field",
    [
        pytest.param(
            field,
            id=f"TC-INV-05 no {field}",
            marks=[known("FND-23: invoice created without a required billing field")]
            if field in ("billing_state", "billing_postal_code")
            else [],
        )
        for field in BILLING_FIELDS + ["payment_method", "payment_details", "cart_id"]
    ],
)
def test_create_without_required_field(owner, field):
    body = payload(owner)
    del body[field]
    response = owner.post("/invoices", json=body)
    assert response.status_code == 422, response.text
    assert total_invoices(owner) == 0


def test_tc_inv_06_unknown_payment_method(owner):
    response = owner.post("/invoices", json=payload(owner, method="cheque"))
    assert response.status_code == 422, response.text
    assert total_invoices(owner) == 0


ACCEPTED_BAD_PAYMENT = known("FND-24: invalid payment details accepted")


@pytest.mark.parametrize(
    "method, field, value",
    [
        pytest.param("bank-transfer", "account_number", "abc!@#", marks=ACCEPTED_BAD_PAYMENT),
        pytest.param("credit-card", "credit_card_number", "123", marks=ACCEPTED_BAD_PAYMENT),
        pytest.param("credit-card", "expiration_date", "13/2020", marks=ACCEPTED_BAD_PAYMENT),
        pytest.param("credit-card", "cvv", "1", marks=ACCEPTED_BAD_PAYMENT),
        pytest.param("gift-card", "gift_card_number", "!!"),
    ],
)
def test_tc_inv_07_invalid_payment_details(owner, method, field, value):
    body = payload(owner, method=method)
    body["payment_details"] = {**body["payment_details"], field: value}
    response = owner.post("/invoices", json=body)
    assert response.status_code == 422, response.text
    assert total_invoices(owner) == 0


@known("FND-25: invalid instalment count accepted")
@pytest.mark.parametrize("count", ["0", "5", "abc"], ids=lambda count: f"TC-INV-08 {count}")
def test_invalid_installment_count(owner, count):
    body = payload(owner, method="buy-now-pay-later")
    body["payment_details"] = {"monthly_installments": count}
    response = owner.post("/invoices", json=body)
    assert response.status_code == 422, response.text
    assert total_invoices(owner) == 0


@known("FND-26: invoice saved for an unknown or empty cart")
@pytest.mark.parametrize("cart", ["unknown", "empty"], ids=lambda cart: f"TC-INV-09 {cart} cart")
def test_create_from_unusable_cart(owner, cart):
    body = payload(owner)
    body["cart_id"] = UNKNOWN_ID if cart == "unknown" else owner.post("/carts").json()["id"]
    response = owner.post("/invoices", json=body)
    assert response.status_code in (404, 422), response.text
    assert total_invoices(owner) == 0


def guest_payload(api, **changes):
    guest = {
        "guest_email": f"guest-{uuid.uuid4().hex[:12]}@example.com",
        "guest_first_name": "Guest",
        "guest_last_name": "Buyer",
    }
    body = {**payload(api), **guest, **changes}
    return {key: value for key, value in body.items() if value is not None}


def test_tc_inv_10_guest_checkout(api):
    response = api.post("/invoices/guest", json=guest_payload(api))
    assert response.status_code in (200, 201), response.text
    assert response.json()["invoice_number"]


@known("FND-22: create returns 201, documented 200")
def test_tc_inv_10_documented_status(api):
    response = api.post("/invoices/guest", json=guest_payload(api))
    assert response.status_code == 200, response.text


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"guest_first_name": None}, id="TC-INV-11 no name"),
        pytest.param({"guest_email": "not-an-email"}, id="TC-INV-11 bad email"),
    ],
)
def test_invalid_guest_data(api, changes):
    response = api.post("/invoices/guest", json=guest_payload(api, **changes))
    assert response.status_code == 422, response.text


def test_tc_inv_12_list_own(owner, invoice, other):
    place(other)
    response = owner.get("/invoices")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["data"]] == [invoice["id"]]


def test_tc_inv_13_list_as_admin(admin_api, invoice, other):
    place(other)
    response = admin_api.get("/invoices")
    assert response.status_code == 200
    assert len({item["user_id"] for item in response.json()["data"]}) > 1


def test_tc_inv_14_list_without_token(api):
    assert api.get("/invoices").status_code == 401


def test_tc_inv_15_get_own(owner, invoice):
    response = read(owner, invoice["id"])
    assert response.status_code == 200
    for field in ["invoice_number", "total", *BILLING_FIELDS]:
        assert response.json()[field] == invoice[field], field


def test_tc_inv_16_get_another_customers(invoice, other):
    response = read(other, invoice["id"])
    assert response.status_code in (403, 404), response.text
    assert invoice["invoice_number"] not in response.text


def test_tc_inv_17_get_unknown(owner):
    response = read(owner, UNKNOWN_ID)
    assert response.status_code == 404, response.text


def test_tc_inv_18_replace_own(owner, order):
    body, created = order
    response = owner.put(f"/invoices/{created['id']}", json={**body, "billing_street": "Changed Street"})
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True
    assert read(owner, created["id"]).json()["billing_street"] == "Changed Street"


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT", id="TC-INV-19"), pytest.param("PATCH", id="TC-INV-21")],
)
def test_change_another_customers_invoice(owner, order, other, method):
    body, created = order
    changed = {**body, "billing_street": "Intruder Street"}
    response = other.request(method, f"/invoices/{created['id']}", json=changed)
    assert read(owner, created["id"]).json()["billing_street"] == created["billing_street"]
    assert response.status_code in (403, 404), response.text


def test_tc_inv_20_patch_one_field(owner, invoice):
    before = read(owner, invoice["id"]).json()
    response = owner.patch(f"/invoices/{invoice['id']}", json={"billing_city": "Patched City"})
    assert response.status_code == 200, response.text
    after = read(owner, invoice["id"]).json()
    assert after["billing_city"] == "Patched City"
    for field in ["billing_street", "billing_country", "total", "status"]:
        assert after[field] == before[field], field


def set_status(client, invoice_id, status, message=None):
    body = {"status": status}
    if message is not None:
        body["status_message"] = message
    return client.put(f"/invoices/{invoice_id}/status", json=body)


@pytest.mark.parametrize(
    "status",
    [
        pytest.param(
            status,
            id=f"TC-INV-22 {status}",
            marks=[known("FND-27: setting the current status returns 404")]
            if status == "AWAITING_FULFILLMENT"
            else [],
        )
        for status in STATUSES
    ],
)
def test_set_status(admin_api, invoice, status):
    response = set_status(admin_api, invoice["id"], status)
    assert response.status_code == 200, response.text
    assert read(admin_api, invoice["id"]).json()["status"] == status


def test_tc_inv_23_unknown_status(admin_api, invoice):
    response = set_status(admin_api, invoice["id"], "LOST")
    assert response.status_code == 422, response.text
    assert read(admin_api, invoice["id"]).json()["status"] == "AWAITING_FULFILLMENT"


@pytest.mark.parametrize(
    "length, expected",
    [(4, 422), (5, 200), (50, 200), (51, 422)],
    ids=["TC-INV-24 4", "TC-INV-24 5", "TC-INV-24 50", "TC-INV-24 51"],
)
def test_status_message_length(admin_api, invoice, length, expected):
    response = set_status(admin_api, invoice["id"], "ON_HOLD", "a" * length)
    assert response.status_code == expected, response.text


@known("FND-28: a customer can change the status of an invoice")
def test_tc_inv_25_set_status_as_customer(owner, invoice):
    response = set_status(owner, invoice["id"], "SHIPPED")
    assert read(owner, invoice["id"]).json()["status"] == "AWAITING_FULFILLMENT"
    assert response.status_code == 403, response.text


def pdf_status(client, number):
    return client.get(f"/invoices/{number}/download-pdf-status")


def pdf(client, number):
    return client.get(f"/invoices/{number}/download-pdf")


@known("FND-29: status of a new invoice is 400 NOT_INITIATED, not a documented value")
def test_tc_inv_26_pdf_status(owner, invoice):
    response = pdf_status(owner, invoice["invoice_number"])
    assert response.status_code == 200
    assert response.json()["status"] in ("INITIATED", "IN_PROGRESS", "COMPLETED"), response.text


@known("FND-30: unknown invoice number returns 400, not 404")
def test_tc_inv_27_pdf_status_unknown_number(owner):
    response = pdf_status(owner, f"INV-{uuid.uuid4().hex[:10]}")
    assert response.status_code == 404, response.text


@pytest.fixture
def generated_pdf(owner, invoice):
    """An invoice whose PDF was built by the application's own command."""
    command = os.environ.get("TOOLSHOP_PDF_COMMAND")
    if not command:
        pytest.skip("Set TOOLSHOP_PDF_COMMAND to the command that generates invoice PDFs")
    subprocess.run(command, shell=True, check=True, timeout=300)
    for _ in range(30):
        if pdf(owner, invoice["invoice_number"]).status_code == 200:
            break
        time.sleep(2)
    return invoice


def test_tc_inv_28_download_pdf(owner, generated_pdf):
    response = pdf(owner, generated_pdf["invoice_number"])
    assert response.status_code == 200, response.text
    assert response.content.startswith(b"%PDF")


@known("FND-31: a customer can download another customer's PDF")
def test_tc_inv_29_download_another_customers_pdf(owner, generated_pdf, other):
    number = generated_pdf["invoice_number"]
    assert pdf(owner, number).status_code == 200
    response = pdf(other, number)
    assert response.status_code in (403, 404), f"another customer got {response.status_code}"


def test_tc_inv_30_download_without_token(api, invoice):
    assert pdf(api, invoice["invoice_number"]).status_code == 401


def search(client, text):
    return client.get("/invoices/search", params={"q": text})


def numbers(response):
    assert response.status_code == 200, response.text
    return [item["invoice_number"] for item in response.json()["data"]]


def test_tc_inv_31_search_own(owner, invoice):
    assert invoice["invoice_number"] in numbers(search(owner, invoice["invoice_number"]))


def test_tc_inv_32_search_another_customers(invoice, other):
    assert invoice["invoice_number"] not in numbers(search(other, invoice["invoice_number"]))


def test_tc_inv_33_search_without_match(owner):
    assert numbers(search(owner, uuid.uuid4().hex)) == []


def test_tc_inv_34_search_without_token(api):
    assert search(api, "INV").status_code == 401


def test_tc_inv_35_query_search(owner, invoice):
    words = {"q": invoice["invoice_number"]}
    response = owner.query("/invoices/search", json=words)
    assert numbers(response) == numbers(search(owner, words["q"]))


def test_tc_inv_36_query_search_wrong_media_type(owner):
    response = owner.query("/invoices/search", data="q=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


@known("FND-32: search without q returns 200, not 422")
def test_tc_inv_37_query_search_without_q(owner):
    response = owner.query("/invoices/search", json={})
    assert response.status_code == 422, response.text


def test_tc_inv_38_query_search_without_token(api):
    assert api.query("/invoices/search", json={"q": "INV"}).status_code == 401