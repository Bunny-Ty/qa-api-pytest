# FND-21: Removing a product that is not in the cart returns 204 instead of 404

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | DELETE /carts/{cartId}/product/{productId} |
| Test case | TC-CART-19 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Removing a product that is not in the cart returns 204 instead of 404.

## Preconditions

A cart that holds product A only.

## Steps to reproduce

1. `DELETE /carts/{cartId}/product/{id of product B}`

## Expected result

404.

## Actual result

204.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_cart_19_remove_product_not_in_cart`

```text
AssertionError:
assert 204 == 404
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_carts.py::test_tc_cart_19_remove_product_not_in_cart" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
