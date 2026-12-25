# FND-26: An unknown cart id returns 404 but an invoice is still saved

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /invoices |
| Test case | TC-INV-09 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown cart id returns 404 but an invoice is still saved. An empty cart creates an invoice with a total of 0.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `POST /invoices` with `cart_id` `01UNKNOWNUNKNOWNUNKNOWN000`, then `GET /invoices`
2. `POST /carts` to create an empty cart, then `POST /invoices` with it

## Expected result

404 or 422 and no invoice.

## Actual result

The unknown cart returns an error but an invoice is saved. The empty cart returns 201 with a total of 0.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_from_unusable_cart[TC-INV-09 unknown cart]`

```text
assert 1 == 0
```

`test_create_from_unusable_cart[TC-INV-09 empty cart]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvrcw2rpbp5r52bmvqpbx","in ...
assert 201 in (404, 422)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_create_from_unusable_cart[TC-INV-09 unknown cart]" --runxfail
pytest "tests/test_invoices.py::test_create_from_unusable_cart[TC-INV-09 empty cart]" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
