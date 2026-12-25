# FND-16: A date of birth of 76 years ago is accepted, although the document sets an upper limit of 75

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /users/register |
| Test case | TC-USER-07 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A date of birth of 76 years ago is accepted, although the document sets an upper limit of 75.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /users/register` with a `dob` 76 years ago

## Expected result

422, the document sets an upper limit of 75.

## Actual result

201, the account is created.

## Evidence

Output of the automated test run (long lines are cut).

`test_register_age_limit[TC-USER-07 over 76]`

```text
AssertionError: {"first_name":"Test","last_name":"Customer","email":"qa-f9880a1e1918@example.com","dob":"1950-12-23","id":"01mapt41m97qq2ns7vjyc7y6y9","created_at":"2026-12-25 14:36:46","address":{"st ...
assert 201 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_register_age_limit[TC-USER-07 over 76]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
