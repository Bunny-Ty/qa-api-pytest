# FND-43: A customer can read another customer's favorite

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | GET /favorites/{favoriteId} |
| Test case | TC-FAV-08 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can read another customer's favorite.

## Preconditions

Two customers; the first has a favorite.

## Steps to reproduce

1. `GET /favorites/{favoriteId}` with the second customer's token

## Expected result

403 or 404.

## Actual result

200 with the favorite, including the owner's `user_id`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_fav_08_get_another_customers`

```text
AssertionError: {"id":"01mapsv6y3a4v63v27ass3dxdt","user_id":"01mapsv6rhg0m902s31347v055","product_id":"01MAPST31C3MXTQWRZMER9S2Y4"}
assert 200 in (403, 404)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_favorites.py::test_tc_fav_08_get_another_customers" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
