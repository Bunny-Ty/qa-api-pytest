# Test Cases: Product

40 test cases for 10 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.
| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-PROD-01 | GET /products | List products | None | 200, paginated list with data and total | Positive | Yes | - |
| 2 | TC-PROD-02 | GET /products | Every item matches the strict contract | None | Each item has id, name, price, brand, category, product_image | Schema | Yes | - |
| 3 | TC-PROD-03 | GET /products | Second page | page: 2 | 200, current_page 2, no item repeated from page 1 | Positive | Yes | - |
| 4 | TC-PROD-04 | GET /products | Page beyond the last | page: 9999 | 200, empty data | Boundary | Yes | - |
| 5 | TC-PROD-05 | GET /products | Invalid page value | page: 0, -1, abc | 200 with first page or 422, no 5xx | Boundary | Yes | - |
| 6 | TC-PROD-06 | GET /products | Filter by brand | by_brand: created brand id | 200, all items have that brand | Positive | Yes | - |
| 7 | TC-PROD-07 | GET /products | Filter by category | by_category: created category id | 200, all items have that category | Positive | Yes | - |
| 8 | TC-PROD-08 | GET /products | Filter by price range | between: price,10,30 | 200, all prices from 10 to 30 | Positive | Yes | - |
| 9 | TC-PROD-09 | GET /products | Invalid price range | between: price,30,10 and price,a,b | 200 with no priced product, or 422, no 5xx | Negative | Yes | - |
| 10 | TC-PROD-10 | GET /products | Sort by price and name | sort: price,asc / price,desc / name,asc / name,desc | 200, items in the requested order | Positive | Yes | - |
| 11 | TC-PROD-11 | GET /products | Sort by an unknown column | sort: unknown,asc | 200 or 422, no 5xx | Negative | Yes | FND-06 |
| 12 | TC-PROD-12 | GET /products | Rental products only | is_rental: true | 200, all items have is_rental true | Positive | Yes | - |
| 13 | TC-PROD-13 | QUERY /products | Filter with a JSON body | Same filters as GET | 200, same result as GET | Positive | Yes | - |
| 14 | TC-PROD-14 | QUERY /products | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 15 | TC-PROD-15 | POST /products | Create a product | All fields with valid values | 200, body returns id and the sent values | Positive | Yes | FND-07 |
| 16 | TC-PROD-16 | POST /products | Missing required values | Without name, price, category_id or brand_id | 422, nothing created | Negative | Yes | - |
| 17 | TC-PROD-17 | POST /products | Negative or zero price | price: -1, 0 | 422, nothing created | Boundary | Yes | FND-08 |
| 18 | TC-PROD-18 | POST /products | Price with wrong type | price: "abc" | 422, nothing created | Negative | Yes | - |
| 19 | TC-PROD-19 | POST /products | Unknown related ids | Random brand_id, category_id, product_image_id | 422, nothing created | Negative | Yes | FND-09 |
| 20 | TC-PROD-20 | POST /products | Anonymous create | No token | 200 as no authentication is declared, recorded as an observation | Security | Yes | FND-07 |
| 21 | TC-PROD-21 | GET /products/{productId} | Get an existing product | Id of a created product | 200, same values as created | Positive | Yes | - |
| 22 | TC-PROD-22 | GET /products/{productId} | Get an unknown product | Random id | 404 with message | Negative | Yes | - |
| 23 | TC-PROD-23 | PUT /products/{productId} | Replace a product | New valid values | 200, success true, new values returned by GET | Positive | Yes | - |
| 24 | TC-PROD-24 | PUT /products/{productId} | Update an unknown product | Random id | 404 | Negative | Yes | - |
| 25 | TC-PROD-25 | PUT /products/{productId} | Negative price on update | price: -1 | 422, product unchanged | Boundary | Yes | FND-08 |
| 26 | TC-PROD-26 | PATCH /products/{productId} | Change the price only | price | 200, price changed, other values unchanged | Positive | Yes | - |
| 27 | TC-PROD-27 | PATCH /products/{productId} | Patch an unknown product | Random id | 404 | Negative | Yes | - |
| 28 | TC-PROD-28 | PATCH /products/{productId} | Wrong type on patch | price: "abc" | 422, product unchanged | Negative | Yes | - |
| 29 | TC-PROD-29 | DELETE /products/{productId} | Delete as admin | Admin token, unused product | 204, GET returns 404 | Positive | Yes | - |
| 30 | TC-PROD-30 | DELETE /products/{productId} | Delete without token | No token | 401, product still exists | Security | Yes | - |
| 31 | TC-PROD-31 | DELETE /products/{productId} | Delete as customer | Customer token | 403, product still exists | Security | Yes | - |
| 32 | TC-PROD-32 | DELETE /products/{productId} | Delete an ordered product | Admin token | 409, product still exists | Negative | Yes | - |
| 33 | TC-PROD-33 | DELETE /products/{productId} | Delete an unknown product | Admin token, random id | 404 | Negative | Yes | - |
| 34 | TC-PROD-34 | GET /products/{productId}/related | Related products | Id of an existing product | 200, list without the product itself | Positive | Yes | - |
| 35 | TC-PROD-35 | GET /products/{productId}/related | Related of an unknown product | Random id | 404, no 5xx | Negative | Yes | FND-10 |
| 36 | TC-PROD-36 | GET /products/search | Search by part of a name | q: part of a created name | 200, result contains that product | Positive | Yes | - |
| 37 | TC-PROD-37 | GET /products/search | Special characters | q: quotes, percent, underscore | 200, only literal matches, no 5xx | Negative | Yes | - |
| 38 | TC-PROD-38 | QUERY /products/search | Search with a JSON body | {"q": "..."} | 200, same result as GET | Positive | Yes | - |
| 39 | TC-PROD-39 | QUERY /products/search | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 40 | TC-PROD-40 | QUERY /products/search | Body without q | {} | 422, no 5xx | Negative | Yes | FND-11 |
 