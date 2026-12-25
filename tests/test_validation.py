"""Invalid input on operations that write data (docs/test-cases/validation.md)."""
import uuid

import pytest

from conftest import logged_in_client, new_customer_data
from test_invoices import new_customer, payload, place
from test_products import create_named, product, product_data  # noqa: F401 (fixtures)

LONG = "a" * 1000


def case(number, *values, defect=None):
    marks = [pytest.mark.xfail(strict=True, raises=AssertionError, reason=defect)] if defect else []
    return pytest.param(*values, id=f"TC-VAL-{number:02d}", marks=marks)


def unique(prefix):
    suffix = uuid.uuid4().hex[:12]
    return {"name": f"{prefix} {suffix}", "slug": f"{prefix.lower()}-{suffix}"}


def assert_rejected(response):
    assert response.status_code == 422, f"{response.status_code}: {response.text[:200]}"


# Create operations


@pytest.mark.parametrize(
    "path, prefix, changes",
    [
        case(1, "/brands", "Brand", {"name": ""}),
        case(2, "/brands", "Brand", {"name": ["a", "b"]},
             defect="FND-51: a list as brand name returns 500 with a stack trace"),
        case(3, "/categories", "Category", {"name": 12345}),
        case(4, "/categories", "Category", {"name": ""}),
    ],
)
def test_create_brand_or_category(api, path, prefix, changes):
    assert_rejected(api.post(path, json={**unique(prefix), **changes}))


@pytest.mark.parametrize(
    "changes",
    [
        case(5, {"name": ""}),
        case(6, {"name": 12345}),
        case(7, {"name": LONG}),
        case(8, {"is_rental": "yes"}),
    ],
)
def test_create_product(api, product_data, changes):
    assert_rejected(api.post("/products", json={**product_data, **changes}))


@pytest.mark.parametrize(
    "changes",
    [
        case(9, {"phone": "1" * 25}),
        case(10, {"email": "a" * 245 + "@example.com"}),
        case(11, {"first_name": 12345}),
    ],
)
def test_register(api, changes):
    assert_rejected(api.post("/users/register", json={**new_customer_data(), **changes}))


@pytest.mark.parametrize(
    "changes",
    [
        case(12, {"subject": ""}),
        case(13, {"message": 12345}),
        case(14, {"message": ["a", "b"]}, defect="FND-52: a list as message returns 500 with a stack trace"),
    ],
)
def test_send_message(api, changes):
    body = {
        "name": "Guest Sender",
        "email": f"guest-{uuid.uuid4().hex[:12]}@example.com",
        "subject": "Validation",
        "message": "A question about an order.",
    }
    assert_rejected(api.post("/messages", json={**body, **changes}))


@pytest.mark.parametrize("value", [case(15, 12345)])
def test_add_favorite(api, value):
    assert_rejected(new_customer(api).post("/favorites", json={"product_id": value}))


@pytest.mark.parametrize("value", [case(16, 12345)])
def test_add_to_cart(api, value):
    cart_id = api.post("/carts").json()["id"]
    assert_rejected(api.post(f"/carts/{cart_id}", json={"product_id": value, "quantity": 1}))


@pytest.mark.parametrize(
    "changes",
    [
        case(17, {"spec_name": ""}),
        case(18, {"spec_value": ["a", "b"]}),
        case(19, {"spec_value": LONG}),
    ],
)
def test_add_product_spec(api, admin_api, changes):
    product_id = api.get("/products").json()["data"][0]["id"]
    body = {"spec_name": f"Spec {uuid.uuid4().hex[:12]}", "spec_value": "10", **changes}
    assert_rejected(admin_api.post(f"/products/{product_id}/specs", json=body))


@pytest.mark.parametrize(
    "changes",
    [
        case(20, {"billing_street": ""}),
        case(21, {"billing_city": 12345}),
        case(22, {"billing_street": LONG}),
        case(23, {"payment_details": "text"}, defect="FND-53: text as payment_details returns 500 with a stack trace"),
    ],
)
def test_create_invoice(api, changes):
    owner = new_customer(api)
    assert_rejected(owner.post("/invoices", json={**payload(owner), **changes}))


# Update operations: the request is rejected and the stored value stays the same


def assert_update_rejected(client, send, read_path, field):
    before = client.get(read_path).json()[field]
    response = send()
    assert client.get(read_path).json()[field] == before, f"{field} was changed"
    assert_rejected(response)


@pytest.mark.parametrize(
    "method, value",
    [case(24, "PUT", 12345), case(25, "PUT", LONG), case(26, "PATCH", 12345)],
)
def test_update_brand(api, method, value):
    brand_id = create_named(api, "/brands", "Brand")
    path = f"/brands/{brand_id}"
    body = {**unique("Brand"), "name": value} if method == "PUT" else {"name": value}
    assert_update_rejected(api, lambda: api.request(method, path, json=body), path, "name")


@pytest.mark.parametrize("method, value", [case(27, "PUT", ""), case(28, "PATCH", LONG)])
def test_update_category(api, method, value):
    category_id = create_named(api, "/categories", "Category")
    path = f"/categories/{category_id}"
    body = {**unique("Category"), "name": value} if method == "PUT" else {"name": value}
    read_path = f"/categories/tree/{category_id}"
    assert_update_rejected(api, lambda: api.request(method, path, json=body), read_path, "name")


@pytest.mark.parametrize(
    "method, value",
    [case(29, "PATCH", ""), case(30, "PATCH", LONG), case(31, "PUT", 12345)],
)
def test_update_product(api, product, method, value):
    path = f"/products/{product['id']}"
    data = {key: item for key, item in product.items() if key != "id"}
    body = {**data, "name": value} if method == "PUT" else {"name": value}
    assert_update_rejected(api, lambda: api.request(method, path, json=body), path, "name")


@pytest.mark.parametrize(
    "field, value",
    [
        case(32, "first_name", "a" * 41),
        case(33, "email", "not-an-email", defect="FND-54: a profile email without @ is saved"),
        case(34, "phone", "1" * 25),
    ],
)
def test_update_profile(api, field, value):
    data = new_customer_data()
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    client = logged_in_client(data["email"], data["password"])
    path = f"/users/{response.json()['id']}"
    assert_update_rejected(client, lambda: client.patch(path, json={field: value}), "/users/me", field)


@pytest.mark.parametrize(
    "field, value",
    [case(35, "billing_city", ""), case(36, "billing_street", LONG)],
)
def test_update_invoice(api, field, value):
    owner = new_customer(api)
    _, created = place(owner)
    path = f"/invoices/{created['id']}"
    assert_update_rejected(owner, lambda: owner.patch(path, json={field: value}), path, field)