# FND-18: Address street, city and country are required, although the document marks none of them as required

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | PUT /users/{userId} |
| Test case | TC-USER-31 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Address street, city and country are required, although the document marks none of them as required.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `PUT /users/{userId}` with only `first_name`, `last_name`, `email` and `password`

## Expected result

200, the document marks no address field as required.

## Actual result

422, `address.street`, `address.city` and `address.country` are required.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_user_31_replace_with_required_fields_only`

```text
AssertionError: {"address.street":["The address.street field is required."],"address.city":["The address.city field is required."],"address.country":["The address.country field is required."]}
assert 422 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_tc_user_31_replace_with_required_fields_only" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
