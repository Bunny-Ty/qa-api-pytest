# FND-29: A new invoice returns 400 with status `NOT_INITIATED`, which is not a documented value

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | GET /invoices/{invoice_number}/download-pdf-status |
| Test case | TC-INV-26 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A new invoice returns 400 with status `NOT_INITIATED`, which is not a documented value.

## Preconditions

A customer with a new invoice.

## Steps to reproduce

1. `GET /invoices/{invoice_number}/download-pdf-status`

## Expected result

200 with a documented status.

## Actual result

400 with status `NOT_INITIATED`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_26_pdf_status`

```text
assert 400 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_26_pdf_status" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
