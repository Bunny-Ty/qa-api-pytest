# FND-28: A customer can change the status of an invoice

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PUT /invoices/{invoiceId}/status |
| Test case | TC-INV-25 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can change the status of an invoice.

## Preconditions

A customer with their own invoice.

## Steps to reproduce

1. `PUT /invoices/{invoiceId}/status` with the customer's token and `{"status": "SHIPPED"}`

## Expected result

403 and the status does not change.

## Actual result

The status changes to `SHIPPED`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_25_set_status_as_customer`

```text
AssertionError: assert 'SHIPPED' == 'AWAITING_FULFILLMENT'
- AWAITING_FULFILLMENT
+ SHIPPED
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_25_set_status_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
