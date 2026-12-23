import pytest

from api.client import ApiClient


def test_application_is_running(api):
    assert api.get("/status").status_code == 200


def test_brands_are_listed(api):
    response = api.get("/brands")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_new_customer_can_read_own_profile(customer, customer_api):
    response = customer_api.get("/users/me")

    assert response.status_code == 200
    assert response.json()["email"] == customer["email"]


def test_public_site_is_refused():
    with pytest.raises(ValueError):
        ApiClient("https://api.practicesoftwaretesting.com")