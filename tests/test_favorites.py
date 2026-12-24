"""Favorite test cases (docs/test-cases/favorite.md). Function names and ids carry the case ID."""
import pytest

from conftest import logged_in_client, new_customer_data

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


def known(reason):
    """Mark a confirmed defect: the test must keep failing until it is fixed."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


def new_customer(api):
    """Register a customer and return a logged in client with its user id."""
    data = new_customer_data()
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    client = logged_in_client(data["email"], data["password"])
    client.user_id = response.json()["id"]
    return client


def product_id(api):
    return api.get("/products").json()["data"][0]["id"]


def add(client, product):
    return client.post("/favorites", json={"product_id": product})


def listed(client):
    response = client.get("/favorites")
    assert response.status_code == 200, response.text
    return response.json()


def ids(client):
    return [item["id"] for item in listed(client)]


@pytest.fixture
def owner(api):
    return new_customer(api)


@pytest.fixture
def other(api):
    return new_customer(api)


@pytest.fixture
def favorite(owner):
    response = add(owner, product_id(owner))
    assert response.status_code in (200, 201), response.text
    return response.json()


def test_tc_fav_01_add(owner):
    product = product_id(owner)
    response = add(owner, product)
    assert response.status_code in (200, 201), response.text
    body = response.json()
    assert body["id"]
    assert body["product_id"] == product
    assert body["user_id"] == owner.user_id


@known("FND-42: adding a favorite returns 201, documented 200")
def test_tc_fav_01_documented_status(owner):
    response = add(owner, product_id(owner))
    assert response.status_code == 200, response.text


def test_tc_fav_02_add_same_product_twice(owner, favorite):
    response = add(owner, favorite["product_id"])
    assert len(ids(owner)) == 1
    assert response.status_code == 409, response.text


@pytest.mark.parametrize(
    "body",
    [{"product_id": UNKNOWN_ID}, {}],
    ids=["TC-FAV-03 unknown product", "TC-FAV-03 empty body"],
)
def test_add_unusable_product(owner, body):
    response = owner.post("/favorites", json=body)
    assert response.status_code in (404, 422), response.text
    assert ids(owner) == []


def test_tc_fav_04_add_without_token(api):
    assert add(api, product_id(api)).status_code == 401


def test_tc_fav_05_list_own(owner, favorite, other):
    add(other, favorite["product_id"])
    items = listed(owner)
    assert [item["id"] for item in items] == [favorite["id"]]
    assert items[0]["product"]["id"] == favorite["product_id"]


def test_tc_fav_06_list_without_token(api):
    assert api.get("/favorites").status_code == 401


def test_tc_fav_07_get_own(owner, favorite):
    response = owner.get(f"/favorites/{favorite['id']}")
    assert response.status_code == 200, response.text
    for field in ["id", "product_id", "user_id"]:
        assert response.json()[field] == favorite[field], field


@known("FND-43: a customer can read another customer's favorite")
def test_tc_fav_08_get_another_customers(favorite, other):
    response = other.get(f"/favorites/{favorite['id']}")
    assert response.status_code in (403, 404), response.text
    assert favorite["product_id"] not in response.text


def test_tc_fav_09_get_unknown(owner):
    response = owner.get(f"/favorites/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_fav_10_delete_own(owner, favorite):
    response = owner.delete(f"/favorites/{favorite['id']}")
    assert response.status_code == 204, response.text
    assert ids(owner) == []


@known("FND-44: delete reports success although nothing is removed")
def test_tc_fav_11_delete_another_customers(owner, favorite, other):
    response = other.delete(f"/favorites/{favorite['id']}")
    assert ids(owner) == [favorite["id"]]
    assert response.status_code in (403, 404), response.text


def test_tc_fav_12_delete_without_token(api, owner, favorite):
    response = api.delete(f"/favorites/{favorite['id']}")
    assert ids(owner) == [favorite["id"]]
    assert response.status_code == 401, response.text


@known("FND-44: delete reports success although nothing is removed")
def test_tc_fav_13_delete_unknown(owner):
    response = owner.delete(f"/favorites/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text
