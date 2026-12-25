# FND-31: A customer can download the PDF of another customer's invoice

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /invoices/{invoice_number}/download-pdf |
| Test case | TC-INV-29 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can download the PDF of another customer's invoice.

## Preconditions

Two customers; the first has an invoice whose PDF was generated.

## Steps to reproduce

1. `GET /invoices/{invoice_number}/download-pdf` with the second customer's token

## Expected result

403 or 404.

## Actual result

200, the other customer downloads the PDF.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_29_download_another_customers_pdf`

```text
AssertionError: another customer got 200
assert 200 in (403, 404)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_29_download_another_customers_pdf" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
