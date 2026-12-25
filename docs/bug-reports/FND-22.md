# FND-22: A created invoice returns status 201, but the document declares 200

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /invoices, POST /invoices/guest |
| Test case | TC-INV-01, TC-INV-10 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A created invoice returns status 201, but the document declares 200.

## Preconditions

A logged in customer with a cart that holds one product in stock.

## Steps to reproduce

1. `POST /invoices` with a complete billing address, `payment_method` `bank-transfer`, valid `payment_details` and the `cart_id`
2. `POST /invoices/guest` with the same data and the guest name and email

## Expected result

Status 200, as documented.

## Actual result

Status 201.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_01_documented_status`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":"01mapsvajnn75gahq9ms3yszqb","in ...
assert 201 == 200
```

`test_tc_inv_10_documented_status`

```text
AssertionError: {"billing_street":"Pietro Falls","billing_city":"Elenormouth","billing_state":"Nebraska","billing_country":"US","billing_postal_code":"90210","user_id":null,"invoice_date":"2026-12-25T ...
assert 201 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_01_documented_status" --runxfail
pytest "tests/test_invoices.py::test_tc_inv_10_documented_status" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
