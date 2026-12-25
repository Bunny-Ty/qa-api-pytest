# FND-08: A price of -1 is accepted and saved

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /products, PUT /products/{productId} |
| Test case | TC-PROD-17, TC-PROD-25 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A price of -1 is accepted and saved. POST also accepts a price of 0 (the document declares no minimum).

## Preconditions

Existing brand, category and product image.

## Steps to reproduce

1. `POST /products` with `"price": -1`, then with `"price": 0`
2. `PUT /products/{productId}` with `"price": -1`

## Expected result

422 and the stored price does not change. A price of 0 is not forbidden by the document; rejecting it is the tester's expectation.

## Actual result

The product is created with price -1 or 0, and the update to -1 is accepted.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_with_invalid_value[TC-PROD-17 price=-1]`

```text
AssertionError: {"name":"Product 06f015940759","description":"Created by an automated test","price":-1,"is_location_offer":false,"is_rental":false,"co2_rating":"A","id":"01mapt3jjhhjyn9gy76jewstq5","i ...
assert 201 == 422
```

`test_create_with_invalid_value[TC-PROD-17 price=0]`

```text
AssertionError: {"name":"Product f63b4ffa0fdb","description":"Created by an automated test","price":0,"is_location_offer":false,"is_rental":false,"co2_rating":"A","id":"01mapt3js6zf1hh104pw41qb0f","in ...
assert 201 == 422
```

`test_tc_prod_25_replace_with_negative_price`

```text
AssertionError: {"success":true}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_create_with_invalid_value[TC-PROD-17 price=-1]" --runxfail
pytest "tests/test_products.py::test_create_with_invalid_value[TC-PROD-17 price=0]" --runxfail
pytest "tests/test_products.py::test_tc_prod_25_replace_with_negative_price" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
