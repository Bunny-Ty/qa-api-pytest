# FND-14: A request without a token returns 500 instead of 401

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /users/refresh |
| Test case | TC-USER-17 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A request without a token returns 500 instead of 401.

## Preconditions

None (no token).

## Steps to reproduce

1. `GET /users/refresh`

## Expected result

401.

## Actual result

500.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_user_17_refresh_without_token`

```text
AssertionError: assert 500 == 401
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_tc_user_17_refresh_without_token" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
