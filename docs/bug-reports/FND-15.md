# FND-15: An email without `@` is accepted

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /users/register |
| Test case | TC-USER-08 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An email without `@` is accepted.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /users/register` with valid data but an `email` without `@`

## Expected result

422.

## Actual result

201, the account is created.

## Evidence

Output of the automated test run (long lines are cut).

`test_register_invalid_format[TC-USER-08 email]`

```text
AssertionError: {"first_name":"Test","last_name":"Customer","email":"no-at-sign-2702cbb91b8549b8b55154635ae390d1","id":"01mapt41wgw77qj65mm5rgdwkp","created_at":"2026-12-25 14:36:46","address":{"stree ...
assert 201 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_register_invalid_format[TC-USER-08 email]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
