# FND-02: The body field `q` is documented as required, but a request with `{}` returns 200 with every brand instead of being rejected

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | QUERY /brands/search |
| Test case | TC-BRAND-28 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The body field `q` is documented as required, but a request with `{}` returns 200 with every brand instead of being rejected.

## Preconditions

None (no token).

## Steps to reproduce

1. `QUERY /brands/search` with body `{}`

## Expected result

422, because `q` is documented as required.

## Actual result

200 with every brand.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_brand_28_query_without_q`

```text
AssertionError: [{"id":"01MAPST2TDZEZBAJNDTSK0H9MY","name":"ForgeFlex Tools","slug":"forgeflex-tools"},{"id":"01MAPST2TDZEZBAJNDTSK0H9MZ","name":"MightyCraft Hardware","slug":"mightycraft-hardware"},{ ...
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_brands.py::test_tc_brand_28_query_without_q" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
