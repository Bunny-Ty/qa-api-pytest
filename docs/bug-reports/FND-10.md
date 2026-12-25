# FND-10: An unknown product id returns 500 instead of 404

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /products/{productId}/related |
| Test case | TC-PROD-35 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown product id returns 500 instead of 404.

## Preconditions

None (no token).

## Steps to reproduce

1. `GET /products/01UNKNOWNUNKNOWNUNKNOWN000/related`

## Expected result

404.

## Actual result

500 with the server stack trace.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_prod_35_related_of_unknown`

```text
AssertionError: {
"message": "Product with ID 01UNKNOWNUNKNOWNUNKNOWN000 not found",
"exception": "Exception",
"file": "/var/www/app/Services/ProductService.php",
"line": 124,
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_tc_prod_35_related_of_unknown" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
