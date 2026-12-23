"""Product test cases (docs/test-cases/product.md). Function names and ids carry the case ID."""
import uuid

import pytest

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


def create_named(api, path, prefix):
    """Create a brand or a category and return its id."""
    suffix = uuid.uuid4().hex[:12]
    response = api.post(path, json={"name": f"{prefix} {suffix}", "slug": f"{prefix.lower()}-{suffix}"})
    assert response.status_code == 201, response.text
    return response.json()["id"]


@pytest.fixture
def product_data(api):
    """A valid request body with its own brand and category."""
    return {
        "name": f"Product {uuid.uuid4().hex[:12]}",
        "description": "Created by an automated test",
        "price": 19.99,
        "brand_id": create_named(api, "/brands", "Brand"),
        "category_id": create_named(api, "/categories", "Category"),
        "product_image_id": api.get("/images").json()[0]["id"],
        "is_location_offer": False,
        "is_rental": False,
        "co2_rating": "A",
    }


@pytest.fixture
def product(api, product_data):
    """A product created for one test."""
    response = api.post("/products", json=product_data)
    assert response.status_code in (200, 201), response.text
    return {**product_data, "id": response.json()["id"]}


def read_product(api, product_id):
    return api.get(f"/products/{product_id}")


def page(api, **params):
    response = api.get("/products", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def assert_same_values(body, data):
    for field in ("name", "description", "price"):
        assert body[field] == data[field], field


def test_tc_prod_01_list(api):
    body = page(api)
    assert body["data"] and body["total"] >= len(body["data"])


def test_tc_prod_02_every_item_has_required_fields(api):
    for item in page(api)["data"]:
        for field in ("id", "name", "price", "brand", "category", "product_image"):
            assert item.get(field) not in (None, ""), f"{field} of {item.get('id')}"


def test_tc_prod_03_second_page(api):
    first, second = page(api, page=1), page(api, page=2)
    assert second["current_page"] == 2
    assert second["data"]
    assert not {item["id"] for item in first["data"]} & {item["id"] for item in second["data"]}


def test_tc_prod_04_page_beyond_the_last(api):
    assert page(api, page=9999)["data"] == []


@pytest.mark.parametrize("value", ["0", "-1", "abc"], ids=lambda value: f"TC-PROD-05 page={value}")
def test_invalid_page(api, value):
    response = api.get("/products", params={"page": value})
    assert response.status_code in (200, 422), response.text
    if response.status_code == 200:
        assert response.json()["current_page"] == 1


def test_tc_prod_06_filter_by_brand(api, product):
    items = page(api, by_brand=product["brand_id"])["data"]
    assert [item["brand"]["id"] for item in items] == [product["brand_id"]]


def test_tc_prod_07_filter_by_category(api, product):
    items = page(api, by_category=product["category_id"])["data"]
    assert [item["category"]["id"] for item in items] == [product["category_id"]]


def test_tc_prod_08_filter_by_price(api):
    items = page(api, between="price,10,30")["data"]
    assert items
    assert all(10 <= item["price"] <= 30 for item in items)


@pytest.mark.parametrize("value", ["price,30,10", "price,a,b"], ids=lambda value: f"TC-PROD-09 {value}")
def test_invalid_price_range(api, value):
    response = api.get("/products", params={"between": value})
    assert response.status_code in (200, 422), response.text
    if response.status_code == 200:
        # Zero-priced items can exist because of FND-08; no priced item may match an invalid range.
        assert all(item["price"] == 0 for item in response.json()["data"]), response.text


@pytest.mark.parametrize(
    "field, direction",
    [("price", "asc"), ("price", "desc"), ("name", "asc"), ("name", "desc")],
    ids=lambda value: value,
)
def test_tc_prod_10_sort(api, field, direction):
    values = [item[field] for item in page(api, sort=f"{field},{direction}")["data"]]
    if field == "name":
        values = [value.lower() for value in values]
    assert values == sorted(values, reverse=direction == "desc")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-06: sorting by an unknown column returns 500")
def test_tc_prod_11_sort_by_unknown_column(api):
    response = api.get("/products", params={"sort": "unknown,asc"})
    assert response.status_code in (200, 422), response.text


def test_tc_prod_12_rentals_only(api):
    items = page(api, is_rental="true")["data"]
    assert items
    assert all(item["is_rental"] for item in items)


def test_tc_prod_13_query_filter(api, product):
    words = {"by_brand": product["brand_id"]}
    response = api.query("/products", json=words)
    assert response.status_code == 200, response.text
    assert response.json()["data"] == page(api, **words)["data"]


def test_tc_prod_14_query_wrong_media_type(api):
    response = api.query("/products", data="x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-07: creation returns 201 but 200 is documented")
def test_tc_prod_15_create(api, product_data):
    response = api.post("/products", json=product_data)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["id"]
    assert_same_values(body, product_data)


@pytest.mark.parametrize(
    "field",
    ["name", "price", "category_id", "brand_id"],
    ids=lambda field: f"TC-PROD-16 no {field}",
)
def test_create_without_required_value(api, product_data, field):
    del product_data[field]
    before = page(api)["total"]
    response = api.post("/products", json=product_data)
    assert response.status_code == 422, response.text
    assert page(api)["total"] == before


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"price": -1}, id="TC-PROD-17 price=-1", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-08: a negative or zero price is accepted")),
        pytest.param({"price": 0}, id="TC-PROD-17 price=0", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-08: a negative or zero price is accepted")),
        pytest.param({"price": "abc"}, id="TC-PROD-18"),
        pytest.param(
            {"brand_id": UNKNOWN_ID, "category_id": UNKNOWN_ID, "product_image_id": UNKNOWN_ID},
            id="TC-PROD-19",
            marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-09: unknown related ids return 500"),
        ),
    ],
)
def test_create_with_invalid_value(api, product_data, changes):
    before = page(api)["total"]
    response = api.post("/products", json={**product_data, **changes})
    assert response.status_code == 422, response.text
    assert page(api)["total"] == before


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-07: creation returns 201 but 200 is documented")
def test_tc_prod_20_anonymous_create(api, product_data):
    """Observation: the document declares no authentication for this operation."""
    assert "Authorization" not in api.session.headers
    response = api.post("/products", json=product_data)
    assert response.status_code == 200, response.text


def test_tc_prod_21_get_existing(api, product):
    response = read_product(api, product["id"])
    assert response.status_code == 200
    body = response.json()
    assert_same_values(body, product)
    assert body["brand"]["id"] == product["brand_id"]


def test_tc_prod_22_get_unknown(api):
    response = read_product(api, UNKNOWN_ID)
    assert response.status_code == 404, response.text
    assert response.json().get("message")


def test_tc_prod_23_replace(api, product, product_data):
    data = {**product_data, "name": f"Product {uuid.uuid4().hex[:12]}", "price": 25.5}
    response = api.put(f"/products/{product['id']}", json=data)
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True
    assert_same_values(read_product(api, product["id"]).json(), data)


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT", id="TC-PROD-24"), pytest.param("PATCH", id="TC-PROD-27")],
)
def test_update_unknown_product(api, product_data, method):
    response = api.request(method, f"/products/{UNKNOWN_ID}", json=product_data)
    assert response.status_code == 404, response.text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-08: a negative or zero price is accepted")
def test_tc_prod_25_replace_with_negative_price(api, product, product_data):
    response = api.put(f"/products/{product['id']}", json={**product_data, "price": -1})
    assert response.status_code == 422, response.text
    assert read_product(api, product["id"]).json()["price"] == product["price"]


def test_tc_prod_26_patch_price_only(api, product):
    before = read_product(api, product["id"]).json()
    response = api.patch(f"/products/{product['id']}", json={"price": 29.5})
    assert response.status_code == 200, response.text
    assert read_product(api, product["id"]).json() == {**before, "price": 29.5}


def test_tc_prod_28_patch_wrong_type(api, product):
    response = api.patch(f"/products/{product['id']}", json={"price": "abc"})
    assert response.status_code == 422, response.text
    assert read_product(api, product["id"]).json()["price"] == product["price"]


def test_tc_prod_29_delete_as_admin(admin_api, product):
    assert admin_api.delete(f"/products/{product['id']}").status_code == 204
    assert read_product(admin_api, product["id"]).status_code == 404


def test_tc_prod_30_delete_without_token(api, product):
    assert api.delete(f"/products/{product['id']}").status_code == 401
    assert read_product(api, product["id"]).status_code == 200


def test_tc_prod_31_delete_as_customer(customer_api, product):
    response = customer_api.delete(f"/products/{product['id']}")
    assert response.status_code == 403, response.text
    assert read_product(customer_api, product["id"]).status_code == 200


def order_product(client, product_id):
    """Place a cash on delivery order for one item."""
    cart_id = client.post("/carts").json()["id"]
    added = client.post(f"/carts/{cart_id}", json={"product_id": product_id, "quantity": 1})
    assert added.status_code == 200, added.text

    lookup = {"country": "US", "postcode": "90210", "house_number": "42"}
    address = client.get("/postcode-lookup", params=lookup).json()
    invoice = client.post(
        "/invoices",
        json={
            "billing_street": address["street"],
            "billing_city": address["city"],
            "billing_state": address["state"],
            "billing_country": address["country"],
            "billing_postal_code": address["postcode"],
            "payment_method": "cash-on-delivery",
            "payment_details": {},
            "cart_id": cart_id,
        },
    )
    assert invoice.status_code in (200, 201), invoice.text


def test_tc_prod_32_delete_ordered_product(admin_api, customer_api):
    items = page(admin_api)["data"]
    product_id = next(item["id"] for item in items if item["in_stock"] and not item["is_rental"])
    order_product(customer_api, product_id)

    response = admin_api.delete(f"/products/{product_id}")

    assert response.status_code == 409, response.text
    assert read_product(admin_api, product_id).status_code == 200


def test_tc_prod_33_delete_unknown(admin_api):
    response = admin_api.delete(f"/products/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_prod_34_related(api):
    product_id = page(api)["data"][0]["id"]
    response = api.get(f"/products/{product_id}/related")
    assert response.status_code == 200
    assert product_id not in [item["id"] for item in response.json()]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-10: related products of an unknown id return 500")
def test_tc_prod_35_related_of_unknown(api):
    response = api.get(f"/products/{UNKNOWN_ID}/related")
    assert response.status_code == 404, response.text


def test_tc_prod_36_search_by_part_of_name(api, product):
    response = api.get("/products/search", params={"q": product["name"].split()[-1]})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["data"]] == [product["id"]]


@pytest.mark.parametrize("text", ['"', "'", "%", "_"], ids=["quote", "apostrophe", "percent", "underscore"])
def test_tc_prod_37_search_special_characters(api, text):
    response = api.get("/products/search", params={"q": text})
    assert response.status_code == 200, response.text
    names = [item["name"] for item in response.json()["data"]]
    assert all(text in name for name in names), names


def test_tc_prod_38_query_search(api, product):
    words = {"q": product["name"].split()[-1]}
    response = api.query("/products/search", json=words)
    assert response.status_code == 200, response.text
    assert response.json()["data"] == api.get("/products/search", params=words).json()["data"]


def test_tc_prod_39_query_search_wrong_media_type(api):
    response = api.query("/products/search", data="q=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-11: search without q returns 200")
def test_tc_prod_40_query_search_without_q(api):
    response = api.query("/products/search", json={})
    assert response.status_code == 422, response.text
