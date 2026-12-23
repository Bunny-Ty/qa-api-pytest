"""Contract tests: live responses must match the OpenAPI document."""
import pytest
from api.schema import assert_matches_schema

BRAND_FIELDS = ["id", "name", "slug"]
CATEGORY_FIELDS = ["id", "name", "slug"]
PRODUCT_FIELDS = ["id", "name", "price", "brand", "category"]
USER_FIELDS = ["id", "first_name", "last_name", "email"]


def first_id(api, path):
    """Return the id of the first item of a list or paginated response."""
    body = api.get(path).json()
    items = body if isinstance(body, list) else body["data"]
    assert items, f"GET {path} returned no items"
    return items[0]["id"]


def test_brand_list_matches_schema(api):
    response = api.get("/brands")
    assert response.status_code == 200
    assert response.json(), "Brand list is empty"
    assert_matches_schema(api, response, "/brands", BRAND_FIELDS)


def test_brand_detail_matches_schema(api):
    response = api.get(f"/brands/{first_id(api, '/brands')}")
    assert response.status_code == 200
    assert_matches_schema(api, response, "/brands/{brandId}", BRAND_FIELDS)


def test_category_list_matches_schema(api):
    response = api.get("/categories")
    assert response.status_code == 200
    assert response.json(), "Category list is empty"
    assert_matches_schema(api, response, "/categories", CATEGORY_FIELDS)


def test_category_tree_matches_schema(api):
    response = api.get("/categories/tree")
    assert response.status_code == 200
    assert response.json(), "Category tree is empty"
    assert_matches_schema(api, response, "/categories/tree", CATEGORY_FIELDS)


def test_product_page_matches_schema(api):
    response = api.get("/products")
    assert response.status_code == 200
    assert_matches_schema(api, response, "/products", ["current_page", "data", "total"])

    products = response.json()["data"]
    assert products, "Product page is empty"
    for product in products:
        assert set(PRODUCT_FIELDS) <= product.keys()


def test_product_detail_matches_schema(api):
    response = api.get(f"/products/{first_id(api, '/products')}")
    assert response.status_code == 200
    assert_matches_schema(api, response, "/products/{productId}", PRODUCT_FIELDS)


def test_login_response_matches_schema(api, customer):
    credentials = {"email": customer["email"], "password": customer["password"]}
    response = api.post("/users/login", json=credentials)
    assert response.status_code == 200
    assert_matches_schema(api, response, "/users/login", ["access_token", "token_type", "expires_in"])


def test_own_profile_has_expected_fields(customer_api):
    response = customer_api.get("/users/me")
    assert response.status_code == 200
    assert set(USER_FIELDS) <= response.json().keys()


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="FND-01: optional address fields and dob are null but documented as string",
)
def test_own_profile_matches_schema(customer_api):
    response = customer_api.get("/users/me")
    assert_matches_schema(customer_api, response, "/users/me", USER_FIELDS)