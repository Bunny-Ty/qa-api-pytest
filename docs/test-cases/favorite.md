# Test Cases: Favorite

13 test cases for 4 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-FAV-01 | POST /favorites | Add a favorite | Customer token, existing product_id | 200 as specified, body has id, product_id, user_id | Positive | Yes | FND-42 |
| 2 | TC-FAV-02 | POST /favorites | Add the same product twice | Same product_id | 409, one favorite only | Negative | Yes | - |
| 3 | TC-FAV-03 | POST /favorites | Unknown or missing product | Random id, empty body | 404 or 422, nothing created | Negative | Yes | - |
| 4 | TC-FAV-04 | POST /favorites | Without token | No token | 401 | Security | Yes | - |
| 5 | TC-FAV-05 | GET /favorites | List own favorites | Customer token | 200, only own favorites, each with its product | Positive | Yes | - |
| 6 | TC-FAV-06 | GET /favorites | Without token | No token | 401 | Security | Yes | - |
| 7 | TC-FAV-07 | GET /favorites/{favoriteId} | Get own favorite | Customer token | 200, matches the created favorite | Positive | Yes | - |
| 8 | TC-FAV-08 | GET /favorites/{favoriteId} | Get another customer's favorite | Second customer token | 403 or 404, no data | Security | Yes | FND-43 |
| 9 | TC-FAV-09 | GET /favorites/{favoriteId} | Get an unknown favorite | Random id | 404 | Negative | Yes | - |
| 10 | TC-FAV-10 | DELETE /favorites/{favoriteId} | Delete own favorite | Customer token | 204, no longer listed | Positive | Yes | - |
| 11 | TC-FAV-11 | DELETE /favorites/{favoriteId} | Delete another customer's favorite | Second customer token | 403 or 404, favorite still exists | Security | Yes | FND-44 |
| 12 | TC-FAV-12 | DELETE /favorites/{favoriteId} | Delete without token | No token | 401, favorite still exists | Security | Yes | - |
| 13 | TC-FAV-13 | DELETE /favorites/{favoriteId} | Delete an unknown favorite | Random id | 404 | Negative | Yes | FND-44 |
 