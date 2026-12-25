# FND-25: Instalment counts of `0`, `5` and `abc` are accepted

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /invoices |
| Test case | TC-INV-08 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Instalment counts of `0`, `5` and `abc` are accepted.

## Preconditions

A logged in customer with a cart that holds one product in stock.

## Steps to reproduce

1. `POST /invoices` with `payment_method` `buy-now-pay-later` and `monthly_installments` set to `0`, `5` or `abc`

## Expected result

422 and no invoice.

## Actual result

201, the invoice is created.

## Evidence

Output of the automated test run (long lines are cut).

`test_invalid_installment_count[TC-INV-08 0]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvp6t6xy5xjhbfcz3svx4","in ...
assert 201 == 422
```

`test_invalid_installment_count[TC-INV-08 5]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvps2k3h0xb6hkw29ffaq","in ...
assert 201 == 422
```

`test_invalid_installment_count[TC-INV-08 abc]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvqa07wnne8nvha3qa6f1","in ...
assert 201 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_invalid_installment_count[TC-INV-08 0]" --runxfail
pytest "tests/test_invoices.py::test_invalid_installment_count[TC-INV-08 5]" --runxfail
pytest "tests/test_invoices.py::test_invalid_installment_count[TC-INV-08 abc]" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
