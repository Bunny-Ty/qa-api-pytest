# FND-04: A category can be saved as its own parent

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PUT /categories/{categoryId} |
| Test case | TC-CAT-20 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A category can be saved as its own parent. After that, GET /categories/tree/{categoryId} returns 500.

## Preconditions

An existing category.

## Steps to reproduce

1. `PUT /categories/{categoryId}` with its own `name` and `slug` and `parent_id` set to its own id
2. `GET /categories/tree/{categoryId}`

## Expected result

422, a category cannot be its own parent.

## Actual result

200 `{"success":true}`. The category is saved as its own parent and the tree request then returns 500.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_cat_20_set_itself_as_parent`

```text
AssertionError: {"success":true}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_categories.py::test_tc_cat_20_set_itself_as_parent" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
