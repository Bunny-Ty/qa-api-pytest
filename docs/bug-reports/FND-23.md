# FND-23: An invoice is created when `billing_state` or `billing_postal_code` is left out

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /invoices |
| Test case | TC-INV-05 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An invoice is created when `billing_state` or `billing_postal_code` is left out.

## Preconditions

A logged in customer with a cart that holds one product in stock.

## Steps to reproduce

1. `POST /invoices` with a complete billing address, `payment_method` `bank-transfer`, valid `payment_details` and the `cart_id`, but leave out `billing_state`
2. Repeat, leaving out `billing_postal_code` instead

## Expected result

422 and no invoice.

## Actual result

201, the invoice is created.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_without_required_field[TC-INV-05 no billing_state]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvfs4zwq8hc88s36g4qfd","invoice_date":"2026-12-25T14: ...
assert 201 == 422
```

`test_create_without_required_field[TC-INV-05 no billing_postal_code]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","user_id":"01mapsvgvqf55s57h493e2wtgr","invoice_date":"2026-12-25T14:32: ...
assert 201 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_create_without_required_field[TC-INV-05 no billing_state]" --runxfail
pytest "tests/test_invoices.py::test_create_without_required_field[TC-INV-05 no billing_postal_code]" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
