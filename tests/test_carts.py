"""Cart test cases (docs/test-cases/cart.md). Function names and ids carry the case ID."""
import pytest

from api.client import ApiClient

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


@pytest.fixture
def products(api):
    """Ids of two products that can be bought."""
    items = api.get("/products").json()["data"]
    ids = [item["id"] for item in items if item["in_stock"] and not item["is_rental"]]
    assert len(ids) >= 2, "Not enough products in stock"
    return ids[:2]


def create_cart(api):
    response = api.post("/carts")
    assert response.status_code == 201, response.text
    return response.json()["id"]


def add(api, cart_id, product_id, quantity):
    return api.post(f"/carts/{cart_id}", json={"product_id": product_id, "quantity": quantity})


def set_quantity(api, cart_id, product_id, quantity):
    body = {"product_id": product_id, "quantity": quantity}
    return api.put(f"/carts/{cart_id}/product/quantity", json=body)


def remove(api, cart_id, product_id):
    return api.delete(f"/carts/{cart_id}/product/{product_id}")


def lines(api, cart_id):
    """Cart content as {product id: quantity}."""
    response = api.get(f"/carts/{cart_id}")
    assert response.status_code == 200, response.text
    return {item["product_id"]: item["quantity"] for item in response.json()["cart_items"]}


@pytest.fixture
def cart(api, products):
    """A cart holding one unit of the first product."""
    cart_id = create_cart(api)
    assert add(api, cart_id, products[0], 1).status_code == 200
    return cart_id


def test_tc_cart_01_create(api):
    cart_id = create_cart(api)
    assert isinstance(cart_id, str) and cart_id


def test_tc_cart_02_ids_are_different(api):
    assert create_cart(api) != create_cart(api)


def test_tc_cart_03_add_product(api, products):
    cart_id = create_cart(api)
    response = add(api, cart_id, products[0], 1)
    assert response.status_code == 200, response.text
    assert response.json()["result"]
    assert lines(api, cart_id) == {products[0]: 1}


def test_tc_cart_04_add_same_product_twice(api, products, cart):
    assert add(api, cart, products[0], 2).status_code == 200
    assert len(api.get(f"/carts/{cart}").json()["cart_items"]) == 1
    assert lines(api, cart) == {products[0]: 3}


@pytest.mark.parametrize(
    "quantity",
    [
        pytest.param(0, id="TC-CART-05 zero"),
        pytest.param(-1, id="TC-CART-05 negative"),
        pytest.param(1_000_000, id="TC-CART-06"),
        pytest.param("abc", id="TC-CART-07 text"),
        pytest.param(1.5, id="TC-CART-07 decimal"),
    ],
)
def test_add_invalid_quantity(api, products, cart, quantity):
    response = add(api, cart, products[0], quantity)
    assert response.status_code == 422, response.text
    assert lines(api, cart) == {products[0]: 1}


@pytest.mark.parametrize(
    "field", ["product_id", "quantity"], ids=lambda field: f"TC-CART-08 no {field}"
)
def test_add_without_required_field(api, products, cart, field):
    body = {"product_id": products[1], "quantity": 1}
    del body[field]
    response = api.post(f"/carts/{cart}", json=body)
    assert response.status_code == 422, response.text
    assert lines(api, cart) == {products[0]: 1}


def test_tc_cart_09_add_unknown_product(api, products, cart):
    response = add(api, cart, UNKNOWN_ID, 1)
    assert response.status_code in (404, 422), response.text
    assert lines(api, cart) == {products[0]: 1}


def test_tc_cart_10_add_to_unknown_cart(api, products):
    response = add(api, UNKNOWN_ID, products[0], 1)
    assert response.status_code == 404, response.text


def test_tc_cart_11_get_cart_with_two_products(api, products, cart):
    assert add(api, cart, products[1], 3).status_code == 200
    assert lines(api, cart) == {products[0]: 1, products[1]: 3}


def test_tc_cart_12_strict_contract(api, cart):
    body = api.get(f"/carts/{cart}").json()
    assert body["id"] == cart
    assert body["cart_items"]
    for item in body["cart_items"]:
        assert isinstance(item["product_id"], str) and item["product_id"]
        assert type(item["quantity"]) is int


def test_tc_cart_13_get_unknown_cart(api):
    response = api.get(f"/carts/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text
    assert response.json().get("message")


def test_tc_cart_14_change_quantity(api, products, cart):
    response = set_quantity(api, cart, products[0], 5)
    assert response.status_code == 200, response.text
    assert lines(api, cart) == {products[0]: 5}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-19: the response body differs from the documented success flag")
def test_tc_cart_14_documented_response(api, products, cart):
    response = set_quantity(api, cart, products[0], 5)
    assert response.json().get("success") is True, response.text


@pytest.mark.parametrize("quantity", [0, -1], ids=["TC-CART-15 zero", "TC-CART-15 negative"])
def test_change_to_invalid_quantity(api, products, cart, quantity):
    response = set_quantity(api, cart, products[0], quantity)
    assert response.status_code == 422, response.text
    assert lines(api, cart) == {products[0]: 1}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-20: success is reported for a product that is not in the cart")
def test_tc_cart_16_change_product_not_in_cart(api, products, cart):
    response = set_quantity(api, cart, products[1], 2)
    assert response.status_code in (404, 422), response.text
    assert lines(api, cart) == {products[0]: 1}


def test_tc_cart_17_change_in_unknown_cart(api, products):
    response = set_quantity(api, UNKNOWN_ID, products[0], 2)
    assert response.status_code == 404, response.text


def test_tc_cart_18_remove_product(api, products, cart):
    assert add(api, cart, products[1], 1).status_code == 200
    assert remove(api, cart, products[0]).status_code == 204
    assert lines(api, cart) == {products[1]: 1}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-21: removing a product that is not in the cart returns 204")
def test_tc_cart_19_remove_product_not_in_cart(api, products, cart):
    response = remove(api, cart, products[1])
    assert response.status_code == 404, response.text
    assert lines(api, cart) == {products[0]: 1}


def test_tc_cart_20_remove_from_unknown_cart(api, products):
    response = remove(api, UNKNOWN_ID, products[0])
    assert response.status_code == 404, response.text


def test_tc_cart_21_delete_cart(api, cart):
    response = api.delete(f"/carts/{cart}")
    assert response.status_code == 204, response.text
    assert api.get(f"/carts/{cart}").status_code == 404


def test_tc_cart_22_delete_cart_twice(api, cart):
    assert api.delete(f"/carts/{cart}").status_code == 204
    response = api.delete(f"/carts/{cart}")
    assert response.status_code == 404, response.text


def test_tc_cart_23_delete_unknown_cart(api):
    response = api.delete(f"/carts/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_cart_24_another_client_can_read_the_cart(products, cart):
    """Observation: the document declares no authentication for this operation."""
    response = ApiClient().get(f"/carts/{cart}")
    assert response.status_code == 200, response.text