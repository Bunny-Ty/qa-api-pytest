# FND-03: An unknown `parent_id` returns 500 instead of a validation error

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /categories |
| Test case | TC-CAT-08 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown `parent_id` returns 500 instead of a validation error.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /categories` with a unique `name` and `slug` and `"parent_id": "01UNKNOWNUNKNOWNUNKNOWN000"`

## Expected result

422 with a validation message, nothing saved.

## Actual result

500 `Something went wrong`.

## Evidence

Output of the automated test run (long lines are cut).

`test_create_with_invalid_data_is_rejected[TC-CAT-08]`

```text
AssertionError: {"message":"Something went wrong"}
assert 500 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_categories.py::test_create_with_invalid_data_is_rejected[TC-CAT-08]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
