# FND-51: A list sent as `name` returns 500 with the server stack trace

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /brands |
| Test case | TC-VAL-02 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A list sent as `name` returns 500 with the server stack trace.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /brands` with `"name": ["a", "b"]` and a unique `slug`

## Expected result

422.

## Actual result

500 with a `TypeError`.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_brand_or_category[TC-VAL-02]`

```text
AssertionError: 500: {
"message": "preg_match(): Argument #2 ($subject) must be of type string, array given",
"exception": "TypeError",
"file": "/var/www/app/Rules/SubscriptSuperscriptRule.php",
"line": 24
assert 500 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_validation.py::test_create_brand_or_category[TC-VAL-02]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
