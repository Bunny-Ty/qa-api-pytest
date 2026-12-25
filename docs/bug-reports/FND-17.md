# FND-17: An unknown email returns 422 and a known one returns 200, so registered emails can be discovered

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /users/forgot-password |
| Test case | TC-USER-24 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown email returns 422 and a known one returns 200, so registered emails can be discovered.

## Preconditions

One registered email.

## Steps to reproduce

1. `POST /users/forgot-password` with the registered email
2. The same request with an email that was never registered

## Expected result

The same status and body for both.

## Actual result

200 for the registered email and 422 for the unknown one.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_user_24_forgot_password_unknown_email`

```text
AssertionError: assert (422, {'messa... invalid.']}}) == (200, {'success': True})
At index 0 diff: 422 != 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_tc_user_24_forgot_password_unknown_email" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
