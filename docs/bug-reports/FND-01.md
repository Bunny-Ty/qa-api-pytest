# FND-01: A customer registered with only the required fields gets `null` for `address.street`, `address.city`, `address.country` and `dob`, but the response schema declares them as `string`

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | GET /users/me, GET /users/{userId} |
| Test case | TC-USER-28 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer registered with only the required fields gets `null` for `address.street`, `address.city`, `address.country` and `dob`, but the response schema declares them as `string`.

## Preconditions

A registered customer, logged in, registered with only the required fields.

## Steps to reproduce

1. `GET /users/me`
2. Compare the body with the response schema. `GET /users/{userId}` with the own id behaves the same

## Expected result

Every field declared as `string` holds a string, or the schema allows `null`.

## Actual result

`address.street`, `address.city`, `address.country` and `dob` are `null`.

## Evidence

Output of the automated test run (long lines are cut).

`test_own_profile_matches_schema`

```text
AssertionError: GET /users/me:
$.address.street: None is not of type 'string'
$.address.city: None is not of type 'string'
$.address.country: None is not of type 'string'
$.dob: None is not of type 'string'
```

`test_tc_user_28_own_profile_by_id`

```text
AssertionError: GET /users/{userId}:
$.address.street: None is not of type 'string'
$.address.city: None is not of type 'string'
$.address.country: None is not of type 'string'
$.dob: None is not of type 'string'
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_schema.py::test_own_profile_matches_schema" --runxfail
pytest "tests/test_users.py::test_tc_user_28_own_profile_by_id" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
