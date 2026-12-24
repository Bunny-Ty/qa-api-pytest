"""Product Spec test cases (docs/test-cases/product-spec.md). Function names and ids carry the case ID."""
import uuid

import pytest

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"


def known(reason):
    """Mark a confirmed defect: the test must keep failing until it is fixed."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


def product_ids(api):
    return [item["id"] for item in api.get("/products").json()["data"]]


def new_spec(**changes):
    body = {"spec_name": f"Spec {uuid.uuid4().hex[:12]}", "spec_value": "10", "spec_unit": "mm"}
    body.update(changes)
    return body


def specs(api, product):
    response = api.get(f"/products/{product}/specs")
    assert response.status_code == 200, response.text
    return response.json()


def spec_names(api, product):
    return [item["spec_name"] for item in specs(api, product)]


def read(api, product, spec_id):
    return api.get(f"/products/{product}/specs/{spec_id}")


@pytest.fixture
def product(api):
    return product_ids(api)[0]


@pytest.fixture
def spec(admin_api, product):
    response = admin_api.post(f"/products/{product}/specs", json=new_spec())
    assert response.status_code == 201, response.text
    return response.json()


def path(spec):
    return f"/products/{spec['product_id']}/specs/{spec['id']}"


def test_tc_spec_01_list(api, product, spec):
    items = specs(api, product)
    assert spec["id"] in [item["id"] for item in items]
    assert {item["product_id"] for item in items} == {product}


def test_tc_spec_02_items_match_the_contract(api, product, spec):
    for item in specs(api, product):
        for field in ["id", "product_id", "spec_name", "spec_value"]:
            assert isinstance(item.get(field), str) and item[field], f"{field}: {item}"


def test_tc_spec_03_list_unknown_product(api):
    response = api.get(f"/products/{UNKNOWN_ID}/specs")
    assert response.status_code in (200, 404), response.text
    if response.status_code == 200:
        assert response.json() == []


@pytest.mark.parametrize("unit", ["mm", None], ids=["TC-SPEC-04 with unit", "TC-SPEC-05 without unit"])
def test_add(admin_api, product, unit):
    body = new_spec(spec_unit=unit)
    response = admin_api.post(f"/products/{product}/specs", json=body)
    assert response.status_code == 201, response.text
    created = response.json()
    assert created["id"]
    assert created["product_id"] == product
    for field in ["spec_name", "spec_value", "spec_unit"]:
        assert created.get(field) == body[field], field


@pytest.mark.parametrize("field", ["spec_name", "spec_value"], ids=lambda field: f"TC-SPEC-06 no {field}")
def test_add_without_required_field(api, admin_api, product, field):
    body = new_spec()
    del body[field]
    before = len(specs(api, product))
    response = admin_api.post(f"/products/{product}/specs", json=body)
    assert response.status_code == 422, response.text
    assert len(specs(api, product)) == before


def test_tc_spec_07_add_without_token(api, product):
    body = new_spec()
    response = api.post(f"/products/{product}/specs", json=body)
    assert body["spec_name"] not in spec_names(api, product)
    assert response.status_code == 401, response.text


@known("FND-45: a customer can add a product spec")
def test_tc_spec_08_add_as_customer(api, customer_api, product):
    body = new_spec()
    response = customer_api.post(f"/products/{product}/specs", json=body)
    assert body["spec_name"] not in spec_names(api, product)
    assert response.status_code == 403, response.text


def test_tc_spec_09_get(api, spec):
    response = read(api, spec["product_id"], spec["id"])
    assert response.status_code == 200, response.text
    for field in ["id", "product_id", "spec_name", "spec_value", "spec_unit"]:
        assert response.json()[field] == spec[field], field


def test_tc_spec_10_get_unknown(api, product):
    response = read(api, product, UNKNOWN_ID)
    assert response.status_code == 404, response.text


def test_tc_spec_11_get_through_another_product(api, spec):
    another = product_ids(api)[1]
    response = read(api, another, spec["id"])
    assert response.status_code == 404, response.text


def test_tc_spec_12_update(api, admin_api, spec):
    response = admin_api.put(path(spec), json={**spec, "spec_value": "20"})
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True
    assert read(api, spec["product_id"], spec["id"]).json()["spec_value"] == "20"


def test_tc_spec_13_update_without_token(api, spec):
    response = api.put(path(spec), json={**spec, "spec_value": "99"})
    assert read(api, spec["product_id"], spec["id"]).json()["spec_value"] == spec["spec_value"]
    assert response.status_code == 401, response.text


@known("FND-46: a customer can change a product spec")
def test_tc_spec_14_update_as_customer(api, customer_api, spec):
    response = customer_api.put(path(spec), json={**spec, "spec_value": "99"})
    assert read(api, spec["product_id"], spec["id"]).json()["spec_value"] == spec["spec_value"]
    assert response.status_code == 403, response.text


def test_tc_spec_15_update_with_empty_value(api, admin_api, spec):
    response = admin_api.put(path(spec), json={**spec, "spec_value": ""})
    assert read(api, spec["product_id"], spec["id"]).json()["spec_value"] == spec["spec_value"]
    assert response.status_code == 422, response.text


def test_tc_spec_16_delete(api, admin_api, spec):
    response = admin_api.delete(path(spec))
    assert response.status_code == 204, response.text
    assert read(api, spec["product_id"], spec["id"]).status_code == 404


def test_tc_spec_17_delete_without_token(api, spec):
    response = api.delete(path(spec))
    assert read(api, spec["product_id"], spec["id"]).status_code == 200
    assert response.status_code == 401, response.text


@known("FND-47: a customer can delete a product spec")
def test_tc_spec_18_delete_as_customer(api, customer_api, spec):
    response = customer_api.delete(path(spec))
    assert read(api, spec["product_id"], spec["id"]).status_code == 200
    assert response.status_code == 403, response.text


def listed_names(api):
    response = api.get("/product-specs/names")
    assert response.status_code == 200, response.text
    items = response.json()
    return [item if isinstance(item, str) else item.get("spec_name", item.get("name")) for item in items]


def test_tc_spec_19_names(api, spec):
    response = api.get("/product-specs/names")
    names = listed_names(api)
    assert len(names) == len(set(names)), "A name appears more than once"
    for item in response.json():
        assert item.get("values", item.get("spec_values")), item


def test_tc_spec_20_new_name_is_listed(api, spec):
    assert spec["spec_name"] in listed_names(api)
