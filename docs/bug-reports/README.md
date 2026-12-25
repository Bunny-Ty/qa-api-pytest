# Bug reports

54 confirmed defects in the Toolshop API: 30 Major, 24 Minor.

Each defect has an automated test marked `xfail`; `--runxfail` shows the real failure.
Tests that need an administrator or a generated PDF use the environment variables set in
[the CI workflow](../../.github/workflows/api-tests.yml).

| ID | Severity | Endpoint | Summary |
|---|---|---|---|
| [FND-01](FND-01.md) | Minor | GET /users/me, GET /users/{userId} | A customer registered with only the required fields gets `null` for `address.street`, `address.city`, `address.country` and `dob`, but the response schema declares them as `string` |
| [FND-02](FND-02.md) | Minor | QUERY /brands/search | The body field `q` is documented as required, but a request with `{}` returns 200 with every brand instead of being rejected |
| [FND-03](FND-03.md) | Major | POST /categories | An unknown `parent_id` returns 500 instead of a validation error |
| [FND-04](FND-04.md) | Major | PUT /categories/{categoryId} | A category can be saved as its own parent |
| [FND-05](FND-05.md) | Minor | QUERY /categories/search | The body field `q` is documented as required, but a request with `{}` returns 200 with every category |
| [FND-06](FND-06.md) | Major | GET /products | Sorting by an unknown column (`sort=unknown,asc`) returns 500 |
| [FND-07](FND-07.md) | Minor | POST /products | A created product returns status 201, but the document declares 200 |
| [FND-08](FND-08.md) | Major | POST /products, PUT /products/{productId} | A price of -1 is accepted and saved |
| [FND-09](FND-09.md) | Major | POST /products | Unknown `brand_id`, `category_id` and `product_image_id` return 500 instead of a validation error |
| [FND-10](FND-10.md) | Major | GET /products/{productId}/related | An unknown product id returns 500 instead of 404 |
| [FND-11](FND-11.md) | Minor | QUERY /products/search | The body field `q` is documented as required, but a request with `{}` returns 200 with an empty list |
| [FND-12](FND-12.md) | Major | GET /users/search | A customer can search all users and receives their personal data (email, phone, date of birth, address) |
| [FND-13](FND-13.md) | Major | PATCH /users/{userId} | Changing the email to one already in use returns 403 with the raw SQL error, including database details |
| [FND-14](FND-14.md) | Major | GET /users/refresh | A request without a token returns 500 instead of 401 |
| [FND-15](FND-15.md) | Major | POST /users/register | An email without `@` is accepted |
| [FND-16](FND-16.md) | Major | POST /users/register | A date of birth of 76 years ago is accepted, although the document sets an upper limit of 75 |
| [FND-17](FND-17.md) | Minor | POST /users/forgot-password | An unknown email returns 422 and a known one returns 200, so registered emails can be discovered |
| [FND-18](FND-18.md) | Minor | PUT /users/{userId} | Address street, city and country are required, although the document marks none of them as required |
| [FND-19](FND-19.md) | Minor | PUT /carts/{cartId}/product/quantity | The response is `{"result": "item added or updated"}`, but the document describes a `success` flag |
| [FND-20](FND-20.md) | Minor | PUT /carts/{cartId}/product/quantity | For a product that is not in the cart, the response reports success although nothing changes |
| [FND-21](FND-21.md) | Minor | DELETE /carts/{cartId}/product/{productId} | Removing a product that is not in the cart returns 204 instead of 404 |
| [FND-22](FND-22.md) | Minor | POST /invoices, POST /invoices/guest | A created invoice returns status 201, but the document declares 200 |
| [FND-23](FND-23.md) | Major | POST /invoices | An invoice is created when `billing_state` or `billing_postal_code` is left out |
| [FND-24](FND-24.md) | Major | POST /invoices | Invalid payment details are accepted: bank account number `abc!@#`, card number `123`, expiry date `13/2020` and CVV `1` |
| [FND-25](FND-25.md) | Major | POST /invoices | Instalment counts of `0`, `5` and `abc` are accepted |
| [FND-26](FND-26.md) | Major | POST /invoices | An unknown cart id returns 404 but an invoice is still saved |
| [FND-27](FND-27.md) | Minor | PUT /invoices/{invoiceId}/status | Setting the status an invoice already has returns 404 "Invoice not found" |
| [FND-28](FND-28.md) | Major | PUT /invoices/{invoiceId}/status | A customer can change the status of an invoice |
| [FND-29](FND-29.md) | Minor | GET /invoices/{invoice_number}/download-pdf-status | A new invoice returns 400 with status `NOT_INITIATED`, which is not a documented value |
| [FND-30](FND-30.md) | Minor | GET /invoices/{invoice_number}/download-pdf-status | An unknown invoice number returns 400 instead of 404 |
| [FND-31](FND-31.md) | Major | GET /invoices/{invoice_number}/download-pdf | A customer can download the PDF of another customer's invoice |
| [FND-32](FND-32.md) | Minor | QUERY /invoices/search | A request with `{}` returns 200 with an empty list instead of being rejected |
| [FND-33](FND-33.md) | Minor | POST /messages | The created message is returned instead of the documented `success` flag |
| [FND-34](FND-34.md) | Major | POST /messages | A guest message without an email returns 500 with the server stack trace |
| [FND-35](FND-35.md) | Major | POST /messages | A name of 120 characters, which is the documented limit, returns 500 |
| [FND-36](FND-36.md) | Minor | GET /messages/{messageId} | An unknown message, or another customer's message, returns 200 with an empty list instead of 404 |
| [FND-37](FND-37.md) | Minor | POST /messages/{messageId}/attach-file | Attaching a file to an unknown message reports success |
| [FND-38](FND-38.md) | Minor | POST /messages/{messageId}/reply | A reply returns 201 without the user object, but the document declares 200 with the user |
| [FND-39](FND-39.md) | Major | POST /messages/{messageId}/reply | A customer can reply to another customer's message |
| [FND-40](FND-40.md) | Minor | PUT /messages/{messageId}/status | The documented status `ON_HOLD` is rejected with 422 |
| [FND-41](FND-41.md) | Major | PUT /messages/{messageId}/status | A customer can change the status of a message |
| [FND-42](FND-42.md) | Minor | POST /favorites | Adding a favorite returns status 201, but the document declares 200 |
| [FND-43](FND-43.md) | Major | GET /favorites/{favoriteId} | A customer can read another customer's favorite |
| [FND-44](FND-44.md) | Minor | DELETE /favorites/{favoriteId} | Deleting an unknown favorite, or another customer's favorite, returns 204 although nothing is removed |
| [FND-45](FND-45.md) | Major | POST /products/{productId}/specs | A customer can add a spec to a product |
| [FND-46](FND-46.md) | Major | PUT /products/{productId}/specs/{specId} | A customer can change a product spec |
| [FND-47](FND-47.md) | Major | DELETE /products/{productId}/specs/{specId} | A customer can delete a product spec |
| [FND-48](FND-48.md) | Major | GET /reports/total-sales-of-years | A non-numeric `years` value returns 500 with the server stack trace |
| [FND-49](FND-49.md) | Minor | POST /payment/check | An unknown payment method, or an empty body, is reported as a successful payment |
| [FND-50](FND-50.md) | Minor | POST /payment/check | Instalment counts of `0` and `5` are reported as a successful payment |
| [FND-51](FND-51.md) | Major | POST /brands | A list sent as `name` returns 500 with the server stack trace |
| [FND-52](FND-52.md) | Major | POST /messages | A list sent as `message` returns 500 with the server stack trace |
| [FND-53](FND-53.md) | Major | POST /invoices | Text sent as `payment_details` returns 500 with the server stack trace |
| [FND-54](FND-54.md) | Major | PATCH /users/{userId} | An email without `@` is saved |
