# FND-45: A customer can add a spec to a product

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /products/{productId}/specs |
| Test case | TC-SPEC-08 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can add a spec to a product.

## Preconditions

A registered customer, logged in; an existing product.

## Steps to reproduce

1. `POST /products/{productId}/specs` with `spec_name` and `spec_value`

## Expected result

403.

## Actual result

The spec is added to the product.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_spec_08_add_as_customer`

```text
AssertionError: assert 'Spec 66c39b46dce7' not in ['Handle Material', 'Length', 'Material', 'Spec 38a98ebf1cf6', 'Spec 66c39b46dce7', 'Spec 68e46131871d', ...]
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_product_specs.py::test_tc_spec_08_add_as_customer" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
