"""Brand test cases (docs/test-cases/brand.md). Function names and ids carry the case ID."""
import uuid

import pytest

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


def new_brand_data():
    suffix = uuid.uuid4().hex[:12]
    return {"name": f"Brand {suffix}", "slug": f"brand-{suffix}"}


def brand_ids(api):
    return {item["id"] for item in api.get("/brands").json()}


@pytest.fixture
def brand(api):
    """A brand created for one test."""
    data = new_brand_data()
    response = api.post("/brands", json=data)
    assert response.status_code == 201, response.text
    return {**data, "id": response.json()["id"]}


def read_brand(api, brand_id):
    return api.get(f"/brands/{brand_id}")


def assert_unchanged(api, brand):
    body = read_brand(api, brand["id"]).json()
    assert (body["name"], body["slug"]) == (brand["name"], brand["slug"])


def test_tc_brand_01_list(api):
    response = api.get("/brands")
    assert response.status_code == 200
    assert isinstance(response.json(), list) and response.json()


def test_tc_brand_02_every_item_has_id_name_slug(api):
    for item in api.get("/brands").json():
        for field in ("id", "name", "slug"):
            assert isinstance(item.get(field), str) and item[field], item


def test_tc_brand_03_create(api):
    data = new_brand_data()
    response = api.post("/brands", json=data)
    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert (body["name"], body["slug"]) == (data["name"], data["slug"])


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"name": None}, id="TC-BRAND-04"),
        pytest.param({"slug": None}, id="TC-BRAND-05"),
        pytest.param({"name": 12345}, id="TC-BRAND-07"),
        pytest.param({"slug": "a b!@#"}, id="TC-BRAND-08"),
        pytest.param({"name": "a" * 1000}, id="TC-BRAND-09"),
    ],
)
def test_create_with_invalid_data_is_rejected(api, changes):
    """A value of None means the field is left out of the request."""
    data = {**new_brand_data(), **changes}
    data = {key: value for key, value in data.items() if value is not None}
    before = brand_ids(api)

    response = api.post("/brands", json=data)

    assert response.status_code == 422, response.text
    assert brand_ids(api) == before


def test_tc_brand_06_create_with_existing_slug(api, brand):
    before = brand_ids(api)
    response = api.post("/brands", json={**new_brand_data(), "slug": brand["slug"]})
    assert response.status_code in (409, 422), response.text
    assert brand_ids(api) == before


def test_tc_brand_10_anonymous_create(api):
    """Observation: the document declares no authentication for this operation."""
    assert "Authorization" not in api.session.headers
    assert api.post("/brands", json=new_brand_data()).status_code == 201


def test_tc_brand_11_get_existing(api, brand):
    response = read_brand(api, brand["id"])
    assert response.status_code == 200
    assert response.json() == brand


@pytest.mark.parametrize(
    "method",
    [
        pytest.param("GET", id="TC-BRAND-12"),
        pytest.param("PUT", id="TC-BRAND-14"),
        pytest.param("PATCH", id="TC-BRAND-17"),
    ],
)
def test_unknown_brand_returns_404(api, method):
    body = None if method == "GET" else new_brand_data()
    response = api.request(method, f"/brands/{UNKNOWN_ID}", json=body)
    assert response.status_code == 404, response.text
    if method == "GET":
        assert response.json().get("message")


def test_tc_brand_13_replace(api, brand):
    data = new_brand_data()
    response = api.put(f"/brands/{brand['id']}", json=data)
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert read_brand(api, brand["id"]).json() == {**data, "id": brand["id"]}


def test_tc_brand_15_replace_with_another_slug(api, brand):
    other = new_brand_data()
    assert api.post("/brands", json=other).status_code == 201
    data = {"name": brand["name"], "slug": other["slug"]}
    response = api.put(f"/brands/{brand['id']}", json=data)
    assert response.status_code in (409, 422), response.text
    assert_unchanged(api, brand)


def test_tc_brand_16_patch_name_only(api, brand):
    name = new_brand_data()["name"]
    response = api.patch(f"/brands/{brand['id']}", json={"name": name})
    assert response.status_code == 200, response.text
    assert read_brand(api, brand["id"]).json() == {**brand, "name": name}


def test_tc_brand_18_patch_empty_name(api, brand):
    response = api.patch(f"/brands/{brand['id']}", json={"name": ""})
    assert response.status_code == 422, response.text
    assert_unchanged(api, brand)


def test_tc_brand_19_delete_as_admin(admin_api, brand):
    assert admin_api.delete(f"/brands/{brand['id']}").status_code == 204
    assert read_brand(admin_api, brand["id"]).status_code == 404


def test_tc_brand_20_delete_without_token(api, brand):
    assert api.delete(f"/brands/{brand['id']}").status_code == 401
    assert read_brand(api, brand["id"]).status_code == 200


def test_tc_brand_21_delete_as_customer(customer_api, brand):
    response = customer_api.delete(f"/brands/{brand['id']}")
    assert response.status_code == 403, response.text
    assert read_brand(customer_api, brand["id"]).status_code == 200


def test_tc_brand_22_delete_used_brand(admin_api):
    brand_id = admin_api.get("/products").json()["data"][0]["brand"]["id"]
    response = admin_api.delete(f"/brands/{brand_id}")
    assert response.status_code == 409, response.text
    assert read_brand(admin_api, brand_id).status_code == 200


def test_tc_brand_23_delete_unknown(admin_api):
    response = admin_api.delete(f"/brands/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_brand_24_search_by_part_of_name(api, brand):
    response = api.get("/brands/search", params={"q": brand["name"].split()[-1]})
    assert response.status_code == 200
    assert brand["id"] in [item["id"] for item in response.json()]


def test_tc_brand_25_search_without_match(api):
    response = api.get("/brands/search", params={"q": uuid.uuid4().hex})
    assert response.status_code == 200
    assert response.json() == []


def test_tc_brand_26_query_search(api, brand):
    words = {"q": brand["name"].split()[-1]}
    response = api.query("/brands/search", json=words)
    assert response.status_code == 200, response.text
    assert response.json() == api.get("/brands/search", params=words).json()


def test_tc_brand_27_query_wrong_media_type(api):
    response = api.query("/brands/search", data="q=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text

@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="FND-02: q is documented as required, but the request without it returns every brand",
)    

def test_tc_brand_28_query_without_q(api):
    response = api.query("/brands/search", json={})
    assert response.status_code == 422, response.text