# FND-24: Invalid payment details are accepted: bank account number `abc!@#`, card number `123`, expiry date `13/2020` and CVV `1`

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /invoices |
| Test case | TC-INV-07 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Invalid payment details are accepted: bank account number `abc!@#`, card number `123`, expiry date `13/2020` and CVV `1`.

## Preconditions

A logged in customer with a cart that holds one product in stock.

## Steps to reproduce

1. `POST /invoices` with one invalid value: `account_number` `abc!@#`, `credit_card_number` `123`, `expiration_date` `13/2020` or `cvv` `1`, using the matching payment method

## Expected result

422 and no invoice.

## Actual result

201 for each value, the invoice is created.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_07_invalid_payment_details[bank-transfer-account_number-abc!@#]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvkccyytrs28bx5129c20","in ...
assert 201 == 422
```

`test_tc_inv_07_invalid_payment_details[credit-card-credit_card_number-123]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvkyy6asxg71bbykzgj4p","in ...
assert 201 == 422
```

`test_tc_inv_07_invalid_payment_details[credit-card-expiration_date-13/2020]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvmhbxr6nzm1e7k8cvvfe","in ...
assert 201 == 422
```

`test_tc_inv_07_invalid_payment_details[credit-card-cvv-1]`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvn2x3wcsk3g3avnmv2kb","in ...
assert 201 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_07_invalid_payment_details[bank-transfer-account_number-abc!@#]" --runxfail
pytest "tests/test_invoices.py::test_tc_inv_07_invalid_payment_details[credit-card-credit_card_number-123]" --runxfail
pytest "tests/test_invoices.py::test_tc_inv_07_invalid_payment_details[credit-card-expiration_date-13/2020]" --runxfail
pytest "tests/test_invoices.py::test_tc_inv_07_invalid_payment_details[credit-card-cvv-1]" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
