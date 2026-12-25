# FND-32: A request with `{}` returns 200 with an empty list instead of being rejected

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | QUERY /invoices/search |
| Test case | TC-INV-37 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A request with `{}` returns 200 with an empty list instead of being rejected.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `QUERY /invoices/search` with body `{}`

## Expected result

422.

## Actual result

200 with an empty list.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_inv_37_query_search_without_q`

```text
AssertionError: {"current_page":1,"data":[],"from":null,"last_page":1,"per_page":15,"to":null,"total":0}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_invoices.py::test_tc_inv_37_query_search_without_q" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
