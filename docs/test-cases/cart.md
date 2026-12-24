# Test Cases: Cart

24 test cases for 6 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-CART-01 | POST /carts | Create a cart | None | 201, non-empty string id | Positive | Yes | - |
| 2 | TC-CART-02 | POST /carts | Two carts get different ids | Two requests | Two different ids | Positive | Yes | - |
| 3 | TC-CART-03 | POST /carts/{id} | Add a product | In-stock product, quantity 1 | 200, result message, item appears in the cart | Positive | Yes | - |
| 4 | TC-CART-04 | POST /carts/{id} | Add the same product twice | Quantity 1, then 2 | 200, one line with quantity 3 | Positive | Yes | - |
| 5 | TC-CART-05 | POST /carts/{id} | Zero or negative quantity | quantity: 0, -1 | 422, cart unchanged | Boundary | Yes | - |
| 6 | TC-CART-06 | POST /carts/{id} | Very large quantity | quantity: 1000000 | 422, cart unchanged, no 5xx | Boundary | Yes | - |
| 7 | TC-CART-07 | POST /carts/{id} | Quantity with wrong type | quantity: "abc", 1.5 | 422, cart unchanged | Negative | Yes | - |
| 8 | TC-CART-08 | POST /carts/{id} | Missing required fields | Without product_id or quantity | 422, cart unchanged | Negative | Yes | - |
| 9 | TC-CART-09 | POST /carts/{id} | Unknown product | product_id: random id | 404 or 422, cart unchanged | Negative | Yes | - |
| 10 | TC-CART-10 | POST /carts/{id} | Unknown cart | Random cart id | 404 | Negative | Yes | - |
| 11 | TC-CART-11 | GET /carts/{cartId} | Get a cart with items | Cart with two products | 200, both products with correct quantities | Positive | Yes | - |
| 12 | TC-CART-12 | GET /carts/{cartId} | Cart matches the strict contract | Cart with one product | Id, product ids and quantities present with correct types | Schema | Yes | - |
| 13 | TC-CART-13 | GET /carts/{cartId} | Get an unknown cart | Random id | 404 with message | Negative | Yes | - |
| 14 | TC-CART-14 | PUT /carts/{cartId}/product/quantity | Change a quantity | quantity: 5 | 200, success true, quantity is 5 | Positive | Yes | FND-19 |
| 15 | TC-CART-15 | PUT /carts/{cartId}/product/quantity | Zero or negative quantity | quantity: 0, -1 | 422, quantity unchanged | Boundary | Yes | - |
| 16 | TC-CART-16 | PUT /carts/{cartId}/product/quantity | Product not in the cart | Id of another product | 404 or 422, cart unchanged | Negative | Yes | FND-20 |
| 17 | TC-CART-17 | PUT /carts/{cartId}/product/quantity | Unknown cart | Random cart id | 404 | Negative | Yes | - |
| 18 | TC-CART-18 | DELETE /carts/{cartId}/product/{productId} | Remove a product | Product in the cart | 204, product no longer listed, others kept | Positive | Yes | - |
| 19 | TC-CART-19 | DELETE /carts/{cartId}/product/{productId} | Remove a product not in the cart | Id of another product | 404, cart unchanged | Negative | Yes | FND-21 |
| 20 | TC-CART-20 | DELETE /carts/{cartId}/product/{productId} | Unknown cart | Random cart id | 404 | Negative | Yes | - |
| 21 | TC-CART-21 | DELETE /carts/{cartId} | Delete a cart | Existing cart | 204, GET returns 404 | Positive | Yes | - |
| 22 | TC-CART-22 | DELETE /carts/{cartId} | Delete the same cart twice | Deleted cart id | 404, no 5xx | Negative | Yes | - |
| 23 | TC-CART-23 | DELETE /carts/{cartId} | Delete an unknown cart | Random id | 404 | Negative | Yes | - |
| 24 | TC-CART-24 | GET /carts/{cartId} | Anonymous access with a known id | Cart created by another client | 200 as no authentication is declared, recorded as an observation | Security | Yes | - |