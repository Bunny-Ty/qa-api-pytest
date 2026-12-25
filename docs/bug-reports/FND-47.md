# FND-47: A customer can delete a product spec

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | DELETE /products/{productId}/specs/{specId} |
| Test case | TC-SPEC-18 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can delete a product spec.

## Preconditions

A registered customer, logged in; a product with a spec.

## Steps to reproduce

1. `DELETE /products/{productId}/specs/{specId}`

## Expected result

403 and the spec remains.

## Actual result

The spec is deleted.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_spec_18_delete_as_customer`

```text
AssertionError: assert 404 == 200
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_product_specs.py::test_tc_spec_18_delete_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
