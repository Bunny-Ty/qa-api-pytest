# FND-20: For a product that is not in the cart, the response reports success although nothing changes

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | PUT /carts/{cartId}/product/quantity |
| Test case | TC-CART-16 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

For a product that is not in the cart, the response reports success although nothing changes.

## Preconditions

A cart that holds product A only.

## Steps to reproduce

1. `PUT /carts/{cartId}/product/quantity` with the id of product B and `"quantity": 2`

## Expected result

404 or 422.

## Actual result

200 `item added or updated`, although the cart does not change.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_cart_16_change_product_not_in_cart`

```text
AssertionError: {"result":"item added or updated"}
assert 200 in (404, 422)
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_carts.py::test_tc_cart_16_change_product_not_in_cart" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
