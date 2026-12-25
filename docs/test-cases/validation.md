# Test Cases: Validation

36 test cases for 17 operations that write data: wrong type, empty and over-long values. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-VAL-01 | POST /brands | Empty name | name: "" | 422, nothing created | Negative | Yes | - |
| 2 | TC-VAL-02 | POST /brands | Name as a list | name: ["a", "b"] | 422, nothing created | Negative | Yes | FND-51 |
| 3 | TC-VAL-03 | POST /categories | Name with wrong type | name: 12345 | 422, nothing created | Negative | Yes | - |
| 4 | TC-VAL-04 | POST /categories | Empty name | name: "" | 422, nothing created | Negative | Yes | - |
| 5 | TC-VAL-05 | POST /products | Empty name | name: "" | 422, nothing created | Negative | Yes | - |
| 6 | TC-VAL-06 | POST /products | Name with wrong type | name: 12345 | 422, nothing created | Negative | Yes | - |
| 7 | TC-VAL-07 | POST /products | Very long name | name: 1000 characters | 422, nothing created | Boundary | Yes | - |
| 8 | TC-VAL-08 | POST /products | Boolean with wrong type | is_rental: "yes" | 422, nothing created | Negative | Yes | - |
| 9 | TC-VAL-09 | POST /users/register | Phone over the limit | phone: 25 characters | 422, nothing created | Boundary | Yes | - |
| 10 | TC-VAL-10 | POST /users/register | Email over the limit | email: 257 characters | 422, nothing created | Boundary | Yes | - |
| 11 | TC-VAL-11 | POST /users/register | Name with wrong type | first_name: 12345 | 422, nothing created | Negative | Yes | - |
| 12 | TC-VAL-12 | POST /messages | Empty subject | subject: "" | 422, nothing created | Negative | Yes | - |
| 13 | TC-VAL-13 | POST /messages | Message with wrong type | message: 12345 | 422, nothing created | Negative | Yes | - |
| 14 | TC-VAL-14 | POST /messages | Message as a list | message: ["a", "b"] | 422, nothing created | Negative | Yes | FND-52 |
| 15 | TC-VAL-15 | POST /favorites | Product id with wrong type | product_id: 12345 | 422, nothing created | Negative | Yes | - |
| 16 | TC-VAL-16 | POST /carts/{id} | Product id with wrong type | product_id: 12345 | 422, nothing created | Negative | Yes | - |
| 17 | TC-VAL-17 | POST /products/{productId}/specs | Empty spec name | spec_name: "" | 422, nothing created | Negative | Yes | - |
| 18 | TC-VAL-18 | POST /products/{productId}/specs | Spec value as a list | spec_value: ["a", "b"] | 422, nothing created | Negative | Yes | - |
| 19 | TC-VAL-19 | POST /products/{productId}/specs | Very long spec value | spec_value: 1000 characters | 422, nothing created | Boundary | Yes | - |
| 20 | TC-VAL-20 | POST /invoices | Empty billing street | billing_street: "" | 422, nothing created | Negative | Yes | - |
| 21 | TC-VAL-21 | POST /invoices | City with wrong type | billing_city: 12345 | 422, nothing created | Negative | Yes | - |
| 22 | TC-VAL-22 | POST /invoices | Very long billing street | billing_street: 1000 characters | 422, nothing created | Boundary | Yes | - |
| 23 | TC-VAL-23 | POST /invoices | Payment details as text | payment_details: "text" | 422, nothing created | Negative | Yes | FND-53 |
| 24 | TC-VAL-24 | PUT /brands/{brandId} | Name with wrong type | name: 12345 | 422, value unchanged | Negative | Yes | - |
| 25 | TC-VAL-25 | PUT /brands/{brandId} | Very long name | name: 1000 characters | 422, value unchanged | Boundary | Yes | - |
| 26 | TC-VAL-26 | PATCH /brands/{brandId} | Name with wrong type | name: 12345 | 422, value unchanged | Negative | Yes | - |
| 27 | TC-VAL-27 | PUT /categories/{categoryId} | Empty name | name: "" | 422, value unchanged | Negative | Yes | - |
| 28 | TC-VAL-28 | PATCH /categories/{categoryId} | Very long name | name: 1000 characters | 422, value unchanged | Boundary | Yes | - |
| 29 | TC-VAL-29 | PATCH /products/{productId} | Empty name | name: "" | 422, value unchanged | Negative | Yes | - |
| 30 | TC-VAL-30 | PATCH /products/{productId} | Very long name | name: 1000 characters | 422, value unchanged | Boundary | Yes | - |
| 31 | TC-VAL-31 | PUT /products/{productId} | Name with wrong type | name: 12345 | 422, value unchanged | Negative | Yes | - |
| 32 | TC-VAL-32 | PATCH /users/{userId} | First name over the limit | first_name: 41 characters | 422, value unchanged | Boundary | Yes | - |
| 33 | TC-VAL-33 | PATCH /users/{userId} | Invalid email | email without @ | 422, value unchanged | Negative | Yes | FND-54 |
| 34 | TC-VAL-34 | PATCH /users/{userId} | Phone over the limit | phone: 25 characters | 422, value unchanged | Boundary | Yes | - |
| 35 | TC-VAL-35 | PATCH /invoices/{invoiceId} | Empty billing city | billing_city: "" | 422, value unchanged | Negative | Yes | - |
| 36 | TC-VAL-36 | PATCH /invoices/{invoiceId} | Very long billing street | billing_street: 1000 characters | 422, value unchanged | Boundary | Yes | - |