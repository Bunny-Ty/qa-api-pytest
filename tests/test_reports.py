"""Report test cases (docs/test-cases/report.md). Function names and ids carry the case ID."""
import os
import subprocess
import uuid
from datetime import date

import pytest

from conftest import new_customer_data
from test_invoices import new_customer, place, read, set_status

YEAR = date.today().year
REPORTS = [
    "total-sales-per-country",
    "top10-purchased-products",
    "top10-best-selling-categories",
    "total-sales-of-years",
    "average-sales-per-month",
    "average-sales-per-week",
    "customers-by-country",
]


def report(client, name, **params):
    return client.get(f"/reports/{name}", params=params)


def rows(client, name, **params):
    response = report(client, name, **params)
    assert response.status_code == 200, response.text
    return response.json()


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@pytest.fixture
def clear_cache():
    """Return a function that drops the report cache (reports are cached for 5 minutes)."""
    command = os.environ.get("TOOLSHOP_CACHE_COMMAND")
    if not command:
        pytest.skip("Set TOOLSHOP_CACHE_COMMAND to the command that clears the application cache")
    return lambda: subprocess.run(command, shell=True, check=True, timeout=120)


def cases(*numbers):
    return [f"TC-REP-{number:02d} {name}" for number, name in zip(numbers, REPORTS)]


@pytest.mark.parametrize("name", REPORTS, ids=cases(2, 5, 8, 11, 15, 19, 23))
def test_report_without_token(api, name):
    assert report(api, name).status_code == 401


@pytest.mark.parametrize("name", REPORTS, ids=cases(3, 6, 9, 12, 16, 20, 24))
def test_report_as_customer(customer_api, name):
    response = report(customer_api, name)
    assert response.status_code == 403, response.text[:200]


def test_tc_rep_01_total_sales_per_country(admin_api):
    items = rows(admin_api, "total-sales-per-country")
    assert items
    for item in items:
        assert "billing_country" in item and "total_sales" in item, item


def test_tc_rep_04_top_products(admin_api):
    items = rows(admin_api, "top10-purchased-products")
    assert 0 < len(items) <= 10
    for item in items:
        assert item["name"] and is_number(item["count"]), item


def test_tc_rep_07_top_categories(admin_api):
    items = rows(admin_api, "top10-best-selling-categories")
    assert 0 < len(items) <= 10
    for item in items:
        assert item["category_name"] and "total_earned" in item, item


def test_tc_rep_10_total_sales_of_years(admin_api):
    items = rows(admin_api, "total-sales-of-years", years=2)
    assert items
    for item in items:
        assert "year" in item and "total" in item, item


@pytest.mark.parametrize(
    "years",
    [
        pytest.param("0", id="TC-REP-13 0"),
        pytest.param("-1", id="TC-REP-13 -1"),
        pytest.param(
            "abc",
            id="TC-REP-13 abc",
            marks=pytest.mark.xfail(
                strict=True, raises=AssertionError, reason="FND-48: years=abc returns 500 with a stack trace"
            ),
        ),
    ],
)
def test_invalid_years(admin_api, years):
    response = report(admin_api, "total-sales-of-years", years=years)
    assert response.status_code in (200, 422), response.text[:200]


@pytest.mark.parametrize(
    "name, period, last",
    [("average-sales-per-month", "month", 12), ("average-sales-per-week", "week", 53)],
    ids=["TC-REP-14", "TC-REP-18"],
)
def test_average_sales(admin_api, name, period, last):
    items = rows(admin_api, name, year=YEAR)
    assert items
    for item in items:
        assert 1 <= item[period] <= last, item
        assert is_number(item["average"]) and is_number(item["amount"]), item


@pytest.mark.parametrize("year", ["1900", "abc"])
@pytest.mark.parametrize(
    "name",
    ["average-sales-per-month", "average-sales-per-week"],
    ids=["TC-REP-17", "TC-REP-21"],
)
def test_year_without_data(admin_api, name, year):
    response = report(admin_api, name, year=year)
    assert response.status_code in (200, 422), response.text[:200]
    if response.status_code == 200:
        assert not any(item["amount"] for item in response.json()), response.text[:200]


def test_tc_rep_22_customers_by_country(admin_api):
    items = rows(admin_api, "customers-by-country")
    assert items
    for item in items:
        assert "country" in item and is_number(item["amount"]), item


def country_total(client, country):
    items = rows(client, "total-sales-per-country")
    return sum(float(item["total_sales"]) for item in items if item["billing_country"] == country)


def test_tc_rep_25_completed_order_is_counted(api, admin_api, clear_cache):
    owner = new_customer(api)
    country = api.get(
        "/postcode-lookup", params={"country": "US", "postcode": "90210", "house_number": "42"}
    ).json()["country"]
    clear_cache()
    before = country_total(admin_api, country)
    _, created = place(owner)
    total = read(owner, created["id"]).json()["total"]
    response = set_status(admin_api, created["id"], "COMPLETED")
    assert response.status_code == 200, response.text
    clear_cache()
    assert country_total(admin_api, country) == pytest.approx(before + total, abs=0.01)


def test_tc_rep_26_top_products_are_sorted(admin_api):
    counts = [item["count"] for item in rows(admin_api, "top10-purchased-products")]
    assert counts == sorted(counts, reverse=True)


def test_tc_rep_27_new_customer_is_counted(api, admin_api, clear_cache):
    country = f"Testland{uuid.uuid4().hex[:6]}"
    data = new_customer_data()
    data["address"] = {
        "street": "Test Street 1",
        "city": "Test City",
        "state": "Test State",
        "country": country,
        "postal_code": "12345",
    }
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    clear_cache()
    items = rows(admin_api, "customers-by-country")
    assert [item["amount"] for item in items if item["country"] == country] == [1]
