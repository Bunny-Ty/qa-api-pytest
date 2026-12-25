# FND-19: The response is `{"result": "item added or updated"}`, but the document describes a `success` flag

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | PUT /carts/{cartId}/product/quantity |
| Test case | TC-CART-14 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

The response is `{"result": "item added or updated"}`, but the document describes a `success` flag.

## Preconditions

A cart that holds a product.

## Steps to reproduce

1. `PUT /carts/{cartId}/product/quantity` with that `product_id` and `"quantity": 5`

## Expected result

A body with the documented `success` flag.

## Actual result

`{"result":"item added or updated"}`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_cart_14_documented_response`

```text
AssertionError: {"result":"item added or updated"}
assert None is True
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_carts.py::test_tc_cart_14_documented_response" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
