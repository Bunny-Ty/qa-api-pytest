# FND-53: Text sent as `payment_details` returns 500 with the server stack trace

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /invoices |
| Test case | TC-VAL-23 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Text sent as `payment_details` returns 500 with the server stack trace.

## Preconditions

A logged in customer with a cart that holds one product in stock.

## Steps to reproduce

1. `POST /invoices` with valid data but `"payment_details": "text"`

## Expected result

422.

## Actual result

500 with a `TypeError`.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_invoice[TC-VAL-23]`

```text
AssertionError: 500: {
"message": "array_key_exists(): Argument #2 ($array) must be of type array, string given",
"exception": "TypeError",
"file": "/var/www/vendor/laravel/framework/src/Illuminate/Collections
assert 500 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_validation.py::test_create_invoice[TC-VAL-23]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
