# FND-38: A reply returns 201 without the user object, but the document declares 200 with the user

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /messages/{messageId}/reply |
| Test case | TC-MSG-17 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A reply returns 201 without the user object, but the document declares 200 with the user.

## Preconditions

An existing message; logged in as an administrator.

## Steps to reproduce

1. `POST /messages/{messageId}/reply` with `subject` and `message`

## Expected result

200 with the reply and its `user` object.

## Actual result

201 without the `user` object.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_17_documented_response`

```text
AssertionError: {"message":"Thank you for your message.","id":"01mapstxr2w8rqcanqt2xyr2dr","created_at":"2026-12-25 14:31:47"}
assert 201 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_17_documented_response" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
