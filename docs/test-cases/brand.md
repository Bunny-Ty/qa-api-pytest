# Test Cases: Brand

28 test cases for 8 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-BRAND-01 | GET /brands | List all brands | None | 200, array of brands | Positive | Yes | - |
| 2 | TC-BRAND-02 | GET /brands | Every item matches the strict contract | None | Each item has non-empty string id, name, slug | Schema | Yes | - |
| 3 | TC-BRAND-03 | POST /brands | Create a brand | Unique name and slug | 201, body returns id and the sent values | Positive | Yes | - |
| 4 | TC-BRAND-04 | POST /brands | Create without name | Slug only | 422, nothing created | Negative | Yes | - |
| 5 | TC-BRAND-05 | POST /brands | Create without slug | Name only | 422, nothing created | Negative | Yes | - |
| 6 | TC-BRAND-06 | POST /brands | Create with an existing slug | Slug of an existing brand | 409 or 422, nothing created | Negative | Yes | - |
| 7 | TC-BRAND-07 | POST /brands | Name with wrong type | name: 12345 | 422, nothing created | Negative | Yes | - |
| 8 | TC-BRAND-08 | POST /brands | Slug with spaces and symbols | slug: "a b!@#" | 422, nothing created | Negative | Yes | - |
| 9 | TC-BRAND-09 | POST /brands | Very long name | 1000 characters | 422, no 5xx | Boundary | Yes | - |
| 10 | TC-BRAND-10 | POST /brands | Anonymous create | No token | 201 as no authentication is declared, recorded as an observation | Security | Yes | - |
| 11 | TC-BRAND-11 | GET /brands/{brandId} | Get an existing brand | Id of a created brand | 200, same values as created | Positive | Yes | - |
| 12 | TC-BRAND-12 | GET /brands/{brandId} | Get an unknown brand | Random id | 404 with message | Negative | Yes | - |
| 13 | TC-BRAND-13 | PUT /brands/{brandId} | Replace a brand | New name and slug | 200, success true, GET shows new values | Positive | Yes | - |
| 14 | TC-BRAND-14 | PUT /brands/{brandId} | Update an unknown brand | Random id | 404 | Negative | Yes | - |
| 15 | TC-BRAND-15 | PUT /brands/{brandId} | Use the slug of another brand | Existing slug | 409 or 422, brand unchanged | Negative | Yes | - |
| 16 | TC-BRAND-16 | PATCH /brands/{brandId} | Change the name only | name | 200, name changed, slug unchanged | Positive | Yes | - |
| 17 | TC-BRAND-17 | PATCH /brands/{brandId} | Patch an unknown brand | Random id | 404 | Negative | Yes | - |
| 18 | TC-BRAND-18 | PATCH /brands/{brandId} | Empty name | name: "" | 422, brand unchanged | Boundary | Yes | - |
| 19 | TC-BRAND-19 | DELETE /brands/{brandId} | Delete as admin | Admin token, unused brand | 204, GET returns 404 | Positive | Yes | - |
| 20 | TC-BRAND-20 | DELETE /brands/{brandId} | Delete without token | No token | 401, brand still exists | Security | Yes | - |
| 21 | TC-BRAND-21 | DELETE /brands/{brandId} | Delete as customer | Customer token | 403, brand still exists | Security | Yes | - |
| 22 | TC-BRAND-22 | DELETE /brands/{brandId} | Delete a brand used by a product | Admin token | 409, brand still exists | Negative | Yes | - |
| 23 | TC-BRAND-23 | DELETE /brands/{brandId} | Delete an unknown brand | Admin token, random id | 404 | Negative | Yes | - |
| 24 | TC-BRAND-24 | GET /brands/search | Search by part of a name | q: part of a created name | 200, result contains that brand | Positive | Yes | - |
| 25 | TC-BRAND-25 | GET /brands/search | Search with no match | q: random text | 200, empty array | Negative | Yes | - |
| 26 | TC-BRAND-26 | QUERY /brands/search | Search with a JSON body | {"q": "..."} | 200, same result as GET | Positive | Yes | - |
| 27 | TC-BRAND-27 | QUERY /brands/search | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 28 | TC-BRAND-28 | QUERY /brands/search | Body without q | {} | 422, no 5xx | Negative | Yes | FND-02 |