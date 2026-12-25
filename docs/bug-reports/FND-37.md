# FND-37: Attaching a file to an unknown message reports success

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /messages/{messageId}/attach-file |
| Test case | TC-MSG-15 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Attaching a file to an unknown message reports success.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `POST /messages/01UNKNOWNUNKNOWNUNKNOWN000/attach-file` with an empty text file

## Expected result

404.

## Actual result

200 `{"success":true}`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_15_attach_to_unknown_message`

```text
AssertionError: {"success":true}
assert 200 == 404
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_15_attach_to_unknown_message" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
