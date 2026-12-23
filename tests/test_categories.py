"""Category test cases (docs/test-cases/category.md). Function names and ids carry the case ID."""
import uuid

import pytest

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


def new_category_data(**extra):
    suffix = uuid.uuid4().hex[:12]
    return {"name": f"Category {suffix}", "slug": f"category-{suffix}", **extra}


def create_category(api, **extra):
    data = new_category_data(**extra)
    response = api.post("/categories", json=data)
    assert response.status_code == 201, response.text
    return {**data, "id": response.json()["id"]}


@pytest.fixture
def category(api):
    """A root category created for one test."""
    return create_category(api)


def category_ids(api):
    return {item["id"] for item in api.get("/categories").json()}


def read_category(api, category_id):
    return api.get(f"/categories/tree/{category_id}")


def assert_unchanged(api, category):
    body = read_category(api, category["id"]).json()
    assert (body["name"], body["slug"]) == (category["name"], category["slug"])


def test_tc_cat_01_list(api):
    response = api.get("/categories")
    assert response.status_code == 200
    assert isinstance(response.json(), list) and response.json()


def test_tc_cat_02_every_item_has_id_name_slug(api):
    for item in api.get("/categories").json():
        for field in ("id", "name", "slug"):
            assert isinstance(item.get(field), str) and item[field], item


def test_tc_cat_03_create_root(api):
    data = new_category_data()
    response = api.post("/categories", json=data)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"]
    assert (body["name"], body["slug"]) == (data["name"], data["slug"])


def test_tc_cat_04_create_child(api, category):
    data = new_category_data(parent_id=category["id"])
    response = api.post("/categories", json=data)
    assert response.status_code == 201, response.text
    assert response.json()["parent_id"] == category["id"]


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"name": None}, id="TC-CAT-05"),
        pytest.param({"slug": None}, id="TC-CAT-06"),
        pytest.param(
            {"parent_id": UNKNOWN_ID},
            id="TC-CAT-08",
            marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-03: unknown parent_id returns 500"),
        ),
        pytest.param({"name": "a" * 1000}, id="TC-CAT-09"),
    ],
)
def test_create_with_invalid_data_is_rejected(api, changes):
    """A value of None means the field is left out of the request."""
    data = {**new_category_data(), **changes}
    data = {key: value for key, value in data.items() if value is not None}
    before = category_ids(api)

    response = api.post("/categories", json=data)

    assert response.status_code == 422, response.text
    assert category_ids(api) == before


def test_tc_cat_07_create_with_existing_slug(api, category):
    before = category_ids(api)
    response = api.post("/categories", json=new_category_data() | {"slug": category["slug"]})
    assert response.status_code in (409, 422), response.text
    assert category_ids(api) == before


def test_tc_cat_10_anonymous_create(api):
    """Observation: the document declares no authentication for this operation."""
    assert "Authorization" not in api.session.headers
    assert api.post("/categories", json=new_category_data()).status_code == 201


def test_tc_cat_11_tree_shows_children(api, category):
    child = create_category(api, parent_id=category["id"])
    response = api.get("/categories/tree")
    assert response.status_code == 200
    parent = next(item for item in response.json() if item["id"] == category["id"])
    assert child["id"] in [item["id"] for item in parent["sub_categories"]]


def test_tc_cat_12_tree_filtered_by_slug(api, category):
    create_category(api, parent_id=category["id"])
    response = api.get("/categories/tree", params={"by_category_slug": category["slug"]})
    assert response.status_code == 200
    assert [item["slug"] for item in response.json()] == [category["slug"]], response.text


def test_tc_cat_13_tree_filtered_by_unknown_slug(api):
    response = api.get("/categories/tree", params={"by_category_slug": uuid.uuid4().hex})
    assert response.status_code in (200, 404), response.text
    if response.status_code == 200:
        assert response.json() == []


def test_tc_cat_14_query_tree(api, category):
    words = {"by_category_slug": category["slug"]}
    response = api.query("/categories/tree", json=words)
    assert response.status_code == 200, response.text
    assert response.json() == api.get("/categories/tree", params=words).json()


def test_tc_cat_15_query_tree_wrong_media_type(api):
    response = api.query("/categories/tree", data="x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


def test_tc_cat_16_get_existing(api, category):
    child = create_category(api, parent_id=category["id"])
    response = read_category(api, category["id"])
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == category["id"]
    assert child["id"] in [item["id"] for item in body["sub_categories"]]


@pytest.mark.parametrize(
    "method, path",
    [
        pytest.param("GET", "/categories/tree/", id="TC-CAT-17"),
        pytest.param("PUT", "/categories/", id="TC-CAT-19"),
        pytest.param("PATCH", "/categories/", id="TC-CAT-22"),
    ],
)
def test_unknown_category_returns_404(api, method, path):
    body = None if method == "GET" else new_category_data()
    response = api.request(method, path + UNKNOWN_ID, json=body)
    assert response.status_code == 404, response.text
    if method == "GET":
        assert response.json().get("message")


def test_tc_cat_18_replace(api, category):
    data = new_category_data()
    response = api.put(f"/categories/{category['id']}", json=data)
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True
    body = read_category(api, category["id"]).json()
    assert (body["name"], body["slug"]) == (data["name"], data["slug"])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-04: a category can be saved as its own parent")
def test_tc_cat_20_set_itself_as_parent(api, category):
    url = f"/categories/{category['id']}"
    data = {"name": category["name"], "slug": category["slug"]}
    try:
        response = api.put(url, json={**data, "parent_id": category["id"]})
        assert response.status_code == 422, response.text
        assert read_category(api, category["id"]).json()["parent_id"] is None
    finally:
        # A category that is its own parent would break the tree for later tests.
        api.put(url, json={**data, "parent_id": None})


def test_tc_cat_21_patch_name_only(api, category):
    name = new_category_data()["name"]
    response = api.patch(f"/categories/{category['id']}", json={"name": name})
    assert response.status_code == 200, response.text
    body = read_category(api, category["id"]).json()
    assert (body["name"], body["slug"]) == (name, category["slug"])


def test_tc_cat_23_patch_empty_name(api, category):
    response = api.patch(f"/categories/{category['id']}", json={"name": ""})
    assert response.status_code == 422, response.text
    assert_unchanged(api, category)


def test_tc_cat_24_delete_as_admin(admin_api, category):
    assert admin_api.delete(f"/categories/{category['id']}").status_code == 204
    assert read_category(admin_api, category["id"]).status_code == 404


def test_tc_cat_25_delete_without_token(api, category):
    assert api.delete(f"/categories/{category['id']}").status_code == 401
    assert read_category(api, category["id"]).status_code == 200


def test_tc_cat_26_delete_as_customer(customer_api, category):
    response = customer_api.delete(f"/categories/{category['id']}")
    assert response.status_code == 403, response.text
    assert read_category(customer_api, category["id"]).status_code == 200


def test_tc_cat_27_delete_used_category(admin_api):
    category_id = admin_api.get("/products").json()["data"][0]["category"]["id"]
    response = admin_api.delete(f"/categories/{category_id}")
    assert response.status_code == 409, response.text
    assert read_category(admin_api, category_id).status_code == 200


def test_tc_cat_28_delete_unknown(admin_api):
    response = admin_api.delete(f"/categories/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_cat_29_search_by_part_of_name(api, category):
    response = api.get("/categories/search", params={"q": category["name"].split()[-1]})
    assert response.status_code == 200
    assert category["id"] in [item["id"] for item in response.json()]


def test_tc_cat_30_search_without_match(api):
    response = api.get("/categories/search", params={"q": uuid.uuid4().hex})
    assert response.status_code == 200
    assert response.json() == []


def test_tc_cat_31_query_search(api, category):
    words = {"q": category["name"].split()[-1]}
    response = api.query("/categories/search", json=words)
    assert response.status_code == 200, response.text
    assert response.json() == api.get("/categories/search", params=words).json()


def test_tc_cat_32_query_search_wrong_media_type(api):
    response = api.query("/categories/search", data="q=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-05: request without q returns every category")
def test_tc_cat_33_query_search_without_q(api):
    response = api.query("/categories/search", json={})
    assert response.status_code == 422, response.text