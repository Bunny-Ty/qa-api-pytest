# FND-46: A customer can change a product spec

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | PUT /products/{productId}/specs/{specId} |
| Test case | TC-SPEC-14 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can change a product spec.

## Preconditions

A registered customer, logged in; a product with a spec.

## Steps to reproduce

1. `PUT /products/{productId}/specs/{specId}` with a new `spec_value`

## Expected result

403 and the value does not change.

## Actual result

The value is changed.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_spec_14_update_as_customer`

```text
AssertionError: assert '99' == '10'
- 10
+ 99
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_product_specs.py::test_tc_spec_14_update_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
