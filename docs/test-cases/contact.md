# Test Cases: Contact

23 test cases for 6 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-MSG-01 | POST /messages | Send as a guest | name, example.com email, subject, message | 200, success true | Positive | Yes | FND-33 |
| 2 | TC-MSG-02 | POST /messages | Send as a customer | Customer token, subject, message | 200, message is linked to the customer | Positive | Yes | - |
| 3 | TC-MSG-03 | POST /messages | Missing subject or message | One required field removed | 422, nothing created | Negative | Yes | - |
| 4 | TC-MSG-04 | POST /messages | Guest without email | No token, no email | 422, nothing created | Negative | Yes | FND-34 |
| 5 | TC-MSG-05 | POST /messages | Malformed email | email without @ | 422, nothing created | Negative | Yes | - |
| 6 | TC-MSG-06 | POST /messages | Length limits | name 120/121, subject 120/121, message 250/251 characters | Limit accepted, over limit 422 | Boundary | Yes | FND-35 |
| 7 | TC-MSG-07 | GET /messages | List as admin | Admin token | 200, paginated list | Positive | Yes | - |
| 8 | TC-MSG-08 | GET /messages | List own messages | Customer token | 200, only messages of this customer | Security | Yes | - |
| 9 | TC-MSG-09 | GET /messages | Without token | No token | 401 | Security | Yes | - |
| 10 | TC-MSG-10 | GET /messages/{messageId} | Get own message | Customer token | 200, matches the sent values | Positive | Yes | - |
| 11 | TC-MSG-11 | GET /messages/{messageId} | Get another customer's message | Second customer token | 403 or 404, no data | Security | Yes | FND-36 |
| 12 | TC-MSG-12 | GET /messages/{messageId} | Get an unknown message | Admin token, random id | 404 | Negative | Yes | FND-36 |
| 13 | TC-MSG-13 | POST /messages/{messageId}/attach-file | Attach a small file | Empty text file | 200, success true | Positive | Yes | - |
| 14 | TC-MSG-14 | POST /messages/{messageId}/attach-file | Request without a file | Empty form | 400 or 422, no 5xx | Negative | Yes | - |
| 15 | TC-MSG-15 | POST /messages/{messageId}/attach-file | Unknown message | Random id | 404 | Negative | Yes | FND-37 |
| 16 | TC-MSG-16 | POST /messages/{messageId}/attach-file | Attach to another user's message | No token, known message id | Rejected, or recorded as an observation as no authentication is declared | Security | Yes | - |
| 17 | TC-MSG-17 | POST /messages/{messageId}/reply | Reply to a message | Admin token, message | 200, reply has id, message and user | Positive | Yes | FND-38 |
| 18 | TC-MSG-18 | POST /messages/{messageId}/reply | Reply without token | No token | 401, no reply added | Security | Yes | - |
| 19 | TC-MSG-19 | POST /messages/{messageId}/reply | Reply to another customer's message | Second customer token | 403 or 404, no reply added | Security | Yes | FND-39 |
| 20 | TC-MSG-20 | PUT /messages/{messageId}/status | Set each allowed status | NEW, ON_HOLD, IN_PROGRESS, RESOLVED | 200, status updated | Positive | Yes | FND-40 |
| 21 | TC-MSG-21 | PUT /messages/{messageId}/status | Unknown status | status: "LOST" | 422, status unchanged | Negative | Yes | - |
| 22 | TC-MSG-22 | PUT /messages/{messageId}/status | Change status as customer | Customer token | 403, status unchanged | Security | Yes | FND-41 |
| 23 | TC-MSG-23 | PUT /messages/{messageId}/status | Without token | No token | 401, status unchanged | Security | Yes | - |
 