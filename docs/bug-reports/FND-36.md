# FND-36: An unknown message, or another customer's message, returns 200 with an empty list instead of 404

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | GET /messages/{messageId} |
| Test case | TC-MSG-11, TC-MSG-12 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown message, or another customer's message, returns 200 with an empty list instead of 404.

## Preconditions

A message sent by one customer; a second customer and an administrator.

## Steps to reproduce

1. `GET /messages/{messageId}` with the second customer's token
2. `GET /messages/01UNKNOWNUNKNOWNUNKNOWN000` as administrator

## Expected result

403 or 404.

## Actual result

200 with an empty list.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_11_get_another_customers`

```text
AssertionError: []
assert 200 in (403, 404)
```

`test_tc_msg_12_get_unknown`

```text
AssertionError: []
assert 200 == 404
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_11_get_another_customers" --runxfail
pytest "tests/test_contacts.py::test_tc_msg_12_get_unknown" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
