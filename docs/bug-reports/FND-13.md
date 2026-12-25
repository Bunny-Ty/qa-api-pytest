# FND-13: Changing the email to one already in use returns 403 with the raw SQL error, including database details

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PATCH /users/{userId} |
| Test case | TC-USER-35 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Changing the email to one already in use returns 403 with the raw SQL error, including database details.

## Preconditions

Two registered customers; logged in as the first.

## Steps to reproduce

1. `PATCH /users/{userId}` on the own id with `email` set to the second customer's email

## Expected result

409 or 422 with a validation message.

## Actual result

403 with the raw SQL error, including host, port and database name.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_user_35_patch_email_of_another_account`

```text
AssertionError: {"error":"SQLSTATE[23000]: Integrity constraint violation: 1062 Duplicate entry 'qa-fa7619243804@example.com' for key 'users_email_unique' (Connection: mysql, Host: mariadb, Port: 3306 ...
assert 403 in (409, 422)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_tc_user_35_patch_email_of_another_account" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
