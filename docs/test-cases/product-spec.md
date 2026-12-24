# Test Cases: Product Spec

20 test cases for 6 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-SPEC-01 | GET /products/{productId}/specs | List specs of a product | Existing product id | 200, array of specs for that product only | Positive | Yes | - |
| 2 | TC-SPEC-02 | GET /products/{productId}/specs | Every item matches the strict contract | Existing product id | Each item has id, product_id, spec_name, spec_value | Schema | Yes | - |
| 3 | TC-SPEC-03 | GET /products/{productId}/specs | Unknown product | Random id | 404 or empty array, no 5xx | Negative | Yes | - |
| 4 | TC-SPEC-04 | POST /products/{productId}/specs | Add a spec | Admin token, name, value, unit | 201, body returns the sent values | Positive | Yes | - |
| 5 | TC-SPEC-05 | POST /products/{productId}/specs | Add a spec without unit | spec_unit: null | 201, unit is null | Positive | Yes | - |
| 6 | TC-SPEC-06 | POST /products/{productId}/specs | Missing required field | Without spec_name or spec_value | 422, nothing created | Negative | Yes | - |
| 7 | TC-SPEC-07 | POST /products/{productId}/specs | Without token | No token | 401, nothing created | Security | Yes | - |
| 8 | TC-SPEC-08 | POST /products/{productId}/specs | Add as customer | Customer token | 403, nothing created | Security | Yes | FND-45 |
| 9 | TC-SPEC-09 | GET /products/{productId}/specs/{specId} | Get a spec | Id of a created spec | 200, same values as created | Positive | Yes | - |
| 10 | TC-SPEC-10 | GET /products/{productId}/specs/{specId} | Unknown spec | Random id | 404 | Negative | Yes | - |
| 11 | TC-SPEC-11 | GET /products/{productId}/specs/{specId} | Spec of another product | Spec id with a different product id | 404 | Negative | Yes | - |
| 12 | TC-SPEC-12 | PUT /products/{productId}/specs/{specId} | Update a spec | Admin token, new value | 200, success true, new value returned by GET | Positive | Yes | - |
| 13 | TC-SPEC-13 | PUT /products/{productId}/specs/{specId} | Without token | No token | 401, spec unchanged | Security | Yes | - |
| 14 | TC-SPEC-14 | PUT /products/{productId}/specs/{specId} | Update as customer | Customer token | 403, spec unchanged | Security | Yes | FND-46 |
| 15 | TC-SPEC-15 | PUT /products/{productId}/specs/{specId} | Empty value | spec_value: "" | 422, spec unchanged | Boundary | Yes | - |
| 16 | TC-SPEC-16 | DELETE /products/{productId}/specs/{specId} | Delete a spec | Admin token | 204, GET returns 404 | Positive | Yes | - |
| 17 | TC-SPEC-17 | DELETE /products/{productId}/specs/{specId} | Without token | No token | 401, spec still exists | Security | Yes | - |
| 18 | TC-SPEC-18 | DELETE /products/{productId}/specs/{specId} | Delete as customer | Customer token | 403, spec still exists | Security | Yes | FND-47 |
| 19 | TC-SPEC-19 | GET /product-specs/names | List spec names | None | 200, each name appears once with its values | Positive | Yes | - |
| 20 | TC-SPEC-20 | GET /product-specs/names | New spec name is listed | Spec with a unique name | 200, list contains the new name | Positive | Yes | - |
 