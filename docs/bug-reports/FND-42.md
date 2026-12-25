# FND-42: Adding a favorite returns status 201, but the document declares 200

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /favorites |
| Test case | TC-FAV-01 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Adding a favorite returns status 201, but the document declares 200.

## Preconditions

A registered customer, logged in.

## Steps to reproduce

1. `POST /favorites` with an existing `product_id`

## Expected result

Status 200, as documented.

## Actual result

Status 201.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_fav_01_documented_status`

```text
AssertionError: {"product_id":"01MAPST31C3MXTQWRZMER9S2Y4","user_id":"01mapsv38a4ggrm7e4bm3yz6mx","id":"01mapsv3e5099an8w1hv9vr93k"}
assert 201 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_favorites.py::test_tc_fav_01_documented_status" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
