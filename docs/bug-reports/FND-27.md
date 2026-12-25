# FND-27: Setting the status an invoice already has returns 404 "Invoice not found"

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | PUT /invoices/{invoiceId}/status |
| Test case | TC-INV-22 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Setting the status an invoice already has returns 404 "Invoice not found".

## Preconditions

An invoice in status `AWAITING_FULFILLMENT`; logged in as an administrator.

## Steps to reproduce

1. `PUT /invoices/{invoiceId}/status` with `{"status": "AWAITING_FULFILLMENT"}`

## Expected result

200.

## Actual result

404 `Invoice not found`.

## Evidence

Output of the automated test run (long lines are cut).

`test_set_status[TC-INV-22 AWAITING_FULFILLMENT]`

```text
AssertionError: {"message":"Invoice not found"}
assert 404 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_set_status[TC-INV-22 AWAITING_FULFILLMENT]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
