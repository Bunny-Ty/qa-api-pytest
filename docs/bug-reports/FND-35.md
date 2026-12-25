# FND-35: A name of 120 characters, which is the documented limit, returns 500

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /messages |
| Test case | TC-MSG-06 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A name of 120 characters, which is the documented limit, returns 500.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /messages` with a `name` of exactly 120 characters

## Expected result

200 or 201, 120 is the documented limit.

## Actual result

500 `Something went wrong`.

## Evidence

Output of the automated test run (long lines are cut).

`test_length_limits[TC-MSG-06 name 120]`

```text
AssertionError: {"message":"Something went wrong"}
assert 500 in (200, 201)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_length_limits[TC-MSG-06 name 120]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
