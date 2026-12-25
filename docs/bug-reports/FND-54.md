# FND-54: An email without `@` is saved

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PATCH /users/{userId} |
| Test case | TC-VAL-33 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An email without `@` is saved.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `PATCH /users/{userId}` on the own id with `{"email": "not-an-email"}`
2. `GET /users/me`

## Expected result

422 and the email does not change.

## Actual result

The email is saved as `not-an-email`.

## Evidence

Output of the automated test run (long lines are cut).

`test_update_profile[TC-VAL-33]`

```text
AssertionError: email was changed
assert 'not-an-email' == 'qa-43052c354040@example.com'
- qa-43052c354040@example.com
+ not-an-email
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_validation.py::test_update_profile[TC-VAL-33]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
