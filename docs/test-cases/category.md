# Test Cases: Category

33 test cases for 10 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-CAT-01 | GET /categories | List all categories | None | 200, array of categories | Positive | Yes | - |
| 2 | TC-CAT-02 | GET /categories | Every item matches the strict contract | None | Each item has non-empty string id, name, slug | Schema | Yes | - |
| 3 | TC-CAT-03 | POST /categories | Create a root category | Unique name and slug | 201, body returns id and the sent values | Positive | Yes | - |
| 4 | TC-CAT-04 | POST /categories | Create a child category | parent_id of a created category | 201, parent_id matches | Positive | Yes | - |
| 5 | TC-CAT-05 | POST /categories | Create without name | Slug only | 422, nothing created | Negative | Yes | - |
| 6 | TC-CAT-06 | POST /categories | Create without slug | Name only | 422, nothing created | Negative | Yes | - |
| 7 | TC-CAT-07 | POST /categories | Create with an existing slug | Slug of an existing category | 409 or 422, nothing created | Negative | Yes | - |
| 8 | TC-CAT-08 | POST /categories | Unknown parent | parent_id: random id | 422, nothing created | Negative | Yes | FND-03 |
| 9 | TC-CAT-09 | POST /categories | Very long name | 1000 characters | 422, no 5xx | Boundary | Yes | - |
| 10 | TC-CAT-10 | POST /categories | Anonymous create | No token | 201 as no authentication is declared, recorded as an observation | Security | Yes | - |
| 11 | TC-CAT-11 | GET /categories/tree | Get the category tree | None | 200, child categories appear under their parent | Positive | Yes | - |
| 12 | TC-CAT-12 | GET /categories/tree | Filter by parent slug | by_category_slug of a created parent | 200, only that branch | Positive | Yes | - |
| 13 | TC-CAT-13 | GET /categories/tree | Filter by unknown slug | by_category_slug: random text | 200 empty array or 404, no 5xx | Negative | Yes | - |
| 14 | TC-CAT-14 | QUERY /categories/tree | Filter with a JSON body | {"by_category_slug": "..."} | 200, same result as GET | Positive | Yes | - |
| 15 | TC-CAT-15 | QUERY /categories/tree | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 16 | TC-CAT-16 | GET /categories/tree/{categoryId} | Get an existing category | Id of a created parent | 200, includes sub_categories | Positive | Yes | - |
| 17 | TC-CAT-17 | GET /categories/tree/{categoryId} | Get an unknown category | Random id | 404 with message | Negative | Yes | - |
| 18 | TC-CAT-18 | PUT /categories/{categoryId} | Replace a category | New name and slug | 200, success true, new values returned by GET | Positive | Yes | - |
| 19 | TC-CAT-19 | PUT /categories/{categoryId} | Update an unknown category | Random id | 404 | Negative | Yes | - |
| 20 | TC-CAT-20 | PUT /categories/{categoryId} | Set itself as parent | parent_id: own id | 422, category unchanged | Negative | Yes | FND-04 |
| 21 | TC-CAT-21 | PATCH /categories/{categoryId} | Change the name only | name | 200, name changed, slug unchanged | Positive | Yes | - |
| 22 | TC-CAT-22 | PATCH /categories/{categoryId} | Patch an unknown category | Random id | 404 | Negative | Yes | - |
| 23 | TC-CAT-23 | PATCH /categories/{categoryId} | Empty name | name: "" | 422, category unchanged | Boundary | Yes | - |
| 24 | TC-CAT-24 | DELETE /categories/{categoryId} | Delete as admin | Admin token, unused category | 204, GET returns 404 | Positive | Yes | - |
| 25 | TC-CAT-25 | DELETE /categories/{categoryId} | Delete without token | No token | 401, category still exists | Security | Yes | - |
| 26 | TC-CAT-26 | DELETE /categories/{categoryId} | Delete as customer | Customer token | 403, category still exists | Security | Yes | - |
| 27 | TC-CAT-27 | DELETE /categories/{categoryId} | Delete a category used by a product | Admin token | 409, category still exists | Negative | Yes | - |
| 28 | TC-CAT-28 | DELETE /categories/{categoryId} | Delete an unknown category | Admin token, random id | 404 | Negative | Yes | - |
| 29 | TC-CAT-29 | GET /categories/search | Search by part of a name | q: part of a created name | 200, result contains that category | Positive | Yes | - |
| 30 | TC-CAT-30 | GET /categories/search | Search with no match | q: random text | 200, empty array | Negative | Yes | - |
| 31 | TC-CAT-31 | QUERY /categories/search | Search with a JSON body | {"q": "..."} | 200, same result as GET | Positive | Yes | - |
| 32 | TC-CAT-32 | QUERY /categories/search | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 33 | TC-CAT-33 | QUERY /categories/search | Body without q | {} | 422, no 5xx | Negative | Yes | FND-05 |