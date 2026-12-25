# FND-12: A customer can search all users and receives their personal data (email, phone, date of birth, address)

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /users/search |
| Test case | TC-USER-41 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can search all users and receives their personal data (email, phone, date of birth, address).

## Preconditions

A registered customer, logged in; a second customer exists.

## Steps to reproduce

1. `GET /users/search?q={first name of the second customer}` with the first customer's token

## Expected result

403, the search is not available to customers.

## Actual result

200 with other users' email, phone, date of birth and address.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_user_41_search_as_customer`

```text
AssertionError: {"current_page":1,"data":[{"id":"01mapt3vcz87g87kf2x4tbp0nc","provider":null,"first_name":"Test","last_name":"Customer","phone":null,"dob":null,"email":"qa-2953095c4036@example.com","t ...
assert 200 == 403
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_users.py::test_tc_user_41_search_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
