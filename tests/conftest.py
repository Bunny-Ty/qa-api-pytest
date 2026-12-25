import os
import secrets
import uuid

import allure
import pytest

from api.client import ApiClient


@pytest.fixture(autouse=True)
def report_area(request):
    """Group the Allure report by API area instead of one "tests" folder."""
    area = request.module.__name__.rsplit(".", 1)[-1].removeprefix("test_")
    allure.dynamic.parent_suite(area.replace("_", " ").capitalize())
    allure.dynamic.suite("Tests")


def new_customer_data():
    """Fake customer with a unique email and a random password."""
    return {
        "first_name": "Test",
        "last_name": "Customer",
        "email": f"qa-{uuid.uuid4().hex[:12]}@example.com",
        "password": f"Aa1!{secrets.token_urlsafe(12)}",
    }


def logged_in_client(email, password):
    response = ApiClient().post("/users/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return ApiClient(token=response.json()["access_token"])


@pytest.fixture(scope="session")
def api():
    """Anonymous client."""
    return ApiClient()


@pytest.fixture(scope="session")
def customer(api):
    data = new_customer_data()
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    return {**data, "id": response.json()["id"]}


@pytest.fixture
def customer_api(customer):
    return logged_in_client(customer["email"], customer["password"])


@pytest.fixture
def admin_api():
    email = os.getenv("TOOLSHOP_ADMIN_EMAIL")
    password = os.getenv("TOOLSHOP_ADMIN_PASSWORD")
    if not email or not password:
        pytest.skip("Admin credentials are not set in the environment")
    return logged_in_client(email, password)