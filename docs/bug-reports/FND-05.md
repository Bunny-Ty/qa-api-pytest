# FND-05: The body field `q` is documented as required, but a request with `{}` returns 200 with every category

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | QUERY /categories/search |
| Test case | TC-CAT-33 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The body field `q` is documented as required, but a request with `{}` returns 200 with every category.

## Preconditions

None (no token).

## Steps to reproduce

1. `QUERY /categories/search` with body `{}`

## Expected result

422, because `q` is documented as required.

## Actual result

200 with every category.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_cat_33_query_search_without_q`

```text
AssertionError: [{"id":"01MAPST30GHZQPYAEDX5Y2J4Q8","name":"Hand Tools","slug":"hand-tools","parent_id":null,"sub_categories":[{"id":"01MAPST30QXEA4CPTHQ0QA89E8","name":"Hammer","slug":"hammer","paren ...
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_categories.py::test_tc_cat_33_query_search_without_q" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
