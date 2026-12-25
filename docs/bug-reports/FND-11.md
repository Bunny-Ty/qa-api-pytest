# FND-11: The body field `q` is documented as required, but a request with `{}` returns 200 with an empty list

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | QUERY /products/search |
| Test case | TC-PROD-40 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The body field `q` is documented as required, but a request with `{}` returns 200 with an empty list.

## Preconditions

None (no token).

## Steps to reproduce

1. `QUERY /products/search` with body `{}`

## Expected result

422, because `q` is documented as required.

## Actual result

200 with an empty list.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_prod_40_query_search_without_q`

```text
AssertionError: {"current_page":1,"data":[],"from":null,"last_page":1,"per_page":9,"to":null,"total":0}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_tc_prod_40_query_search_without_q" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
