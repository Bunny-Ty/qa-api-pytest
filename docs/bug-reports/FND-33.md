# FND-33: The created message is returned instead of the documented `success` flag

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /messages |
| Test case | TC-MSG-01 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The created message is returned instead of the documented `success` flag.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /messages` with valid guest data

## Expected result

A body with the documented `success` flag.

## Actual result

The created message is returned.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_01_documented_response`

```text
AssertionError: {"subject":"Subject 6351093beee540ef92a083a2e7f9812b","message":"A question about an order.","name":"Guest Sender","email":"guest-e61f05c8b040@example.com","status":"NEW","id":"01mapst ...
assert None is True
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_01_documented_response" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
