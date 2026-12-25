# FND-30: An unknown invoice number returns 400 instead of 404

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | GET /invoices/{invoice_number}/download-pdf-status |
| Test case | TC-INV-27 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown invoice number returns 400 instead of 404.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `GET /invoices/{an invoice number that does not exist}/download-pdf-status`

## Expected result

404.

## Actual result

400 `{"status":"NOT_INITIATED"}`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_27_pdf_status_unknown_number`

```text
AssertionError: {"status":"NOT_INITIATED"}
assert 400 == 404
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_27_pdf_status_unknown_number" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
