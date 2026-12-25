# FND-40: The documented status `ON_HOLD` is rejected with 422

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | PUT /messages/{messageId}/status |
| Test case | TC-MSG-20 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The documented status `ON_HOLD` is rejected with 422.

## Preconditions

An existing message; logged in as an administrator.

## Steps to reproduce

1. `PUT /messages/{messageId}/status` with `{"status": "ON_HOLD"}`

## Expected result

200, `ON_HOLD` is a documented value.

## Actual result

422 `The selected status is invalid`.

## Evidence

Output of the automated test run (long lines are cut).

`test_set_status[TC-MSG-20 ON_HOLD]`

```text
AssertionError: {"message":"The selected status is invalid.","errors":{"status":["The selected status is invalid."]}}
assert 422 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_set_status[TC-MSG-20 ON_HOLD]" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
