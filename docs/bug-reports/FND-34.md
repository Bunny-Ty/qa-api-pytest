# FND-34: A guest message without an email returns 500 with the server stack trace

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /messages |
| Test case | TC-MSG-04 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A guest message without an email returns 500 with the server stack trace.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /messages` with `name`, `subject` and `message` but no `email`

## Expected result

422 with a validation message.

## Actual result

500 with the server stack trace.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_04_guest_without_email`

```text
AssertionError: {
"message": "Attempt to read property \"email\" on null",
"exception": "ErrorException",
"file": "/var/www/app/Services/ContactService.php",
"line": 31,
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_04_guest_without_email" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
