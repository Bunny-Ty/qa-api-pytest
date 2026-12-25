# FND-41: A customer can change the status of a message

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PUT /messages/{messageId}/status |
| Test case | TC-MSG-22 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can change the status of a message.

## Preconditions

A customer with their own message.

## Steps to reproduce

1. `PUT /messages/{messageId}/status` with the customer's token and `{"status": "RESOLVED"}`

## Expected result

403 and the status stays `NEW`.

## Actual result

The status changes to `RESOLVED`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_22_set_status_as_customer`

```text
AssertionError: assert 'RESOLVED' == 'NEW'
- NEW
+ RESOLVED
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_22_set_status_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
