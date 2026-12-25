# FND-07: A created product returns status 201, but the document declares 200

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /products |
| Test case | TC-PROD-15, TC-PROD-20 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A created product returns status 201, but the document declares 200.

## Preconditions

Existing brand, category and product image.

## Steps to reproduce

1. `POST /products` with valid data

## Expected result

Status 200, as documented.

## Actual result

Status 201.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_prod_15_create`

```text
AssertionError: {"name":"Product b5159aa9f35b","description":"Created by an automated test","price":19.99,"is_location_offer":false,"is_rental":false,"co2_rating":"A","id":"01mapt3hjj54ahhs8qyz3egkv9" ...
assert 201 == 200
```

`test_tc_prod_20_anonymous_create`

```text
AssertionError: {"name":"Product d0483d824510","description":"Created by an automated test","price":19.99,"is_location_offer":false,"is_rental":false,"co2_rating":"A","id":"01mapt3kcynr75zsm9ak5h8mz6" ...
assert 201 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_tc_prod_15_create" --runxfail
pytest "tests/test_products.py::test_tc_prod_20_anonymous_create" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
