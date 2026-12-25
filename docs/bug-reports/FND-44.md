# FND-44: Deleting an unknown favorite, or another customer's favorite, returns 204 although nothing is removed

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | DELETE /favorites/{favoriteId} |
| Test case | TC-FAV-11, TC-FAV-13 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Deleting an unknown favorite, or another customer's favorite, returns 204 although nothing is removed.

## Preconditions

Two customers; the first has a favorite.

## Steps to reproduce

1. `DELETE /favorites/{favoriteId}` with the second customer's token
2. `DELETE /favorites/01UNKNOWNUNKNOWNUNKNOWN000`

## Expected result

403 or 404.

## Actual result

204 in both cases, although nothing is removed.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_fav_11_delete_another_customers`

```text
AssertionError:
assert 204 in (403, 404)
```

`test_tc_fav_13_delete_unknown`

```text
AssertionError:
assert 204 == 404
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_favorites.py::test_tc_fav_11_delete_another_customers" --runxfail
pytest "tests/test_favorites.py::test_tc_fav_13_delete_unknown" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
