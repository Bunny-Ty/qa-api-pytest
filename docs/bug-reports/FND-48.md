# FND-48: A non-numeric `years` value returns 500 with the server stack trace

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /reports/total-sales-of-years |
| Test case | TC-REP-13 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A non-numeric `years` value returns 500 with the server stack trace.

## Preconditions

Logged in as an administrator.

## Steps to reproduce

1. `GET /reports/total-sales-of-years?years=abc`

## Expected result

422, or 200 with the value ignored.

## Actual result

500 with the server stack trace.

## Evidence

Output of the automated test run (long lines are cut).

`test_invalid_years[TC-REP-13 abc]`

```text
AssertionError: {
"message": "Unsupported operand types: int - string",
"exception": "TypeError",
"file": "/var/www/app/Http/Controllers/ReportController.php",
"line": 191,
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_reports.py::test_invalid_years[TC-REP-13 abc]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
