# Test Cases: User and TOTP

49 test cases for 16 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.
| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-USER-01 | POST /users/register | Register a customer | Valid values, unique example.com email | 201, body returns id and the sent values | Positive | Yes | - |
| 2 | TC-USER-02 | POST /users/register | Response hides secrets | Valid registration | Body has no password or password hash | Security | Yes | - |
| 3 | TC-USER-03 | POST /users/register | Existing email | Same email twice | 409 or 422, no second account | Negative | Yes | - |
| 4 | TC-USER-04 | POST /users/register | Missing required field | first_name, last_name, email or password removed | 422, nothing created | Negative | Yes | - |
| 5 | TC-USER-05 | POST /users/register | Weak password | 7 characters, no uppercase, no lowercase, no number, no symbol | 422, nothing created | Boundary | Yes | - |
| 6 | TC-USER-06 | POST /users/register | Name length limits | first_name 40 and 41, last_name 20 and 21 characters | Limit accepted, over limit 422 | Boundary | Yes | - |
| 7 | TC-USER-07 | POST /users/register | Age limits | dob just inside and just outside 18 and 75 years | Inside accepted, outside 422 | Boundary | Yes | FND-16 |
| 8 | TC-USER-08 | POST /users/register | Invalid email or date format | Email without @, dob "31-02-2000" | 422, nothing created | Negative | Yes | FND-15 |
| 9 | TC-USER-09 | POST /users/register | Privileged field in body | role: "admin" | Account is a normal customer | Security | Yes | - |
| 10 | TC-USER-10 | POST /users/login | Login with valid credentials | Created customer | 200, access_token, token_type, expires_in | Positive | Yes | - |
| 11 | TC-USER-11 | POST /users/login | Wrong password | Created customer | 401, no token | Security | Yes | - |
| 12 | TC-USER-12 | POST /users/login | Unknown email | Random example.com email | 401, same message as wrong password | Security | Yes | - |
| 13 | TC-USER-13 | POST /users/login | Missing fields | Empty body | 401 or 422, no 5xx | Negative | Yes | - |
| 14 | TC-USER-14 | GET /users/me | Current user | Customer token | 200, own data | Positive | Yes | FND-01 |
| 15 | TC-USER-15 | GET /users/me | Missing or invalid token | No token, malformed token | 401 | Security | Yes | - |
| 16 | TC-USER-16 | GET /users/refresh | Refresh a token | Customer token | 200, new token works | Positive | Yes | - |
| 17 | TC-USER-17 | GET /users/refresh | Refresh without token | No token | 401 | Security | Yes | FND-14 |
| 18 | TC-USER-18 | GET /users/logout | Logout | Customer token | 200, the same token then gets 401 | Security | Yes | - |
| 19 | TC-USER-19 | POST /users/change-password | Change own password | Current and new password | 200, new password works, old one does not | Positive | Yes | - |
| 20 | TC-USER-20 | POST /users/change-password | Wrong current password | Wrong current_password | 400 or 422, password unchanged | Negative | Yes | - |
| 21 | TC-USER-21 | POST /users/change-password | Weak or mismatched new password | Short password, different confirmation | 422, password unchanged | Negative | Yes | - |
| 22 | TC-USER-22 | POST /users/change-password | Without token | No token | 401 | Security | Yes | - |
| 23 | TC-USER-23 | POST /users/forgot-password | Reset an account | Dedicated test account | 200, password is reset as the specification describes | Positive | Yes | - |
| 24 | TC-USER-24 | POST /users/forgot-password | Unknown email | Random example.com email | Same response as for a known email | Security | Yes | FND-17 |
| 25 | TC-USER-25 | GET /users | List users as admin | Admin token | 200, paginated list | Positive | Yes | - |
| 26 | TC-USER-26 | GET /users | List users as customer | Customer token | 403, no user data | Security | Yes | - |
| 27 | TC-USER-27 | GET /users | Without token | No token | 401 | Security | Yes | - |
| 28 | TC-USER-28 | GET /users/{userId} | Get own profile | Customer token | 200, matches the strict contract | Schema | Yes | FND-01 |
| 29 | TC-USER-29 | GET /users/{userId} | Get another user | Second customer token | 403 or 404, no data | Security | Yes | - |
| 30 | TC-USER-30 | GET /users/{userId} | Get an unknown user | Admin token, random id | 404 | Negative | Yes | - |
| 31 | TC-USER-31 | PUT /users/{userId} | Replace own profile | New valid values | 200, success true, new values returned by GET | Positive | Yes | FND-18 |
| 32 | TC-USER-32 | PUT /users/{userId} | Replace another user | Second customer token | 403, data unchanged | Security | Yes | - |
| 33 | TC-USER-33 | PATCH /users/{userId} | Change one field | first_name | 200, only that field changed | Positive | Yes | - |
| 34 | TC-USER-34 | PATCH /users/{userId} | Patch another user | Second customer token | 403, data unchanged | Security | Yes | - |
| 35 | TC-USER-35 | PATCH /users/{userId} | Email of another account | Existing email | 409 or 422, email unchanged | Negative | Yes | FND-13 |
| 36 | TC-USER-36 | DELETE /users/{userId} | Delete as admin | Admin token, new test account | 204, login then fails | Positive | Yes | - |
| 37 | TC-USER-37 | DELETE /users/{userId} | Delete as customer | Customer token | 403, account still exists | Security | Yes | - |
| 38 | TC-USER-38 | DELETE /users/{userId} | Delete without token | No token | 401, account still exists | Security | Yes | - |
| 39 | TC-USER-39 | DELETE /users/{userId} | Delete a user with invoices | Admin token | 409, account still exists | Negative | Yes | - |
| 40 | TC-USER-40 | GET /users/search | Search as admin | q: name of a test account | 200, result contains that account | Positive | Yes | - |
| 41 | TC-USER-41 | GET /users/search | Search as customer | Customer token | 403, no user data | Security | Yes | FND-12 |
| 42 | TC-USER-42 | QUERY /users/search | Search with a JSON body | {"q": "..."} | 200, same result as GET | Positive | Yes | - |
| 43 | TC-USER-43 | QUERY /users/search | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 44 | TC-USER-44 | QUERY /users/search | Without token | No token | 401 | Security | Yes | - |
| 45 | TC-USER-45 | POST /totp/setup | Set up TOTP | New test account | 200, secret and qrCodeUrl | Positive | Yes | - |
| 46 | TC-USER-46 | POST /totp/setup | Set up again after enabling | Account with TOTP enabled | 400 with error | Negative | Yes | - |
| 47 | TC-USER-47 | POST /totp/setup | Without token | No token | 401 | Security | Yes | - |
| 48 | TC-USER-48 | POST /totp/verify | Verify a correct code | Code generated from the secret | 200, TOTP enabled | Positive | Yes | - |
| 49 | TC-USER-49 | POST /totp/verify | Verify a wrong code | totp: "000000" | 400 with error, TOTP not enabled | Negative | Yes | - |
 