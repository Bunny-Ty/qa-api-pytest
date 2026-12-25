# FND-09: Unknown `brand_id`, `category_id` and `product_image_id` return 500 instead of a validation error

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /products |
| Test case | TC-PROD-19 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Unknown `brand_id`, `category_id` and `product_image_id` return 500 instead of a validation error.

## Preconditions

None.

## Steps to reproduce

1. `POST /products` with valid data but `brand_id`, `category_id` and `product_image_id` set to `01UNKNOWNUNKNOWNUNKNOWN000`

## Expected result

422 with a validation message.

## Actual result

500 `Something went wrong`.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_with_invalid_value[TC-PROD-19]`

```text
AssertionError: {"message":"Something went wrong"}
assert 500 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_create_with_invalid_value[TC-PROD-19]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
