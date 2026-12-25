# FND-06: Sorting by an unknown column (`sort=unknown,asc`) returns 500

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /products |
| Test case | TC-PROD-11 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Sorting by an unknown column (`sort=unknown,asc`) returns 500.

## Preconditions

None (no token).

## Steps to reproduce

1. `GET /products?sort=unknown,asc`

## Expected result

422, or 200 with the sort ignored.

## Actual result

500 `Something went wrong`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_prod_11_sort_by_unknown_column`

```text
AssertionError: {"message":"Something went wrong"}
assert 500 in (200, 422)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_products.py::test_tc_prod_11_sort_by_unknown_column" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
