# Test Plan: Toolshop REST API

| Item | Value |
|---|---|
| Project | qa-api-pytest |
| Story | PROJECT-54 |
| Application under test | Toolshop API 5.0.0 (testsmith-io/practice-software-testing, sprint5) |
| Specification | OpenAPI 3.2.0, served by the local application |
| Tools | Python 3.14, pytest, requests |
| Status | Completed |

## 1. Objectives

- Verify that each API operation behaves as its specification describes.
- Validate response bodies against the OpenAPI schema and against stricter rules where the schema is loose.
- Verify access control for every protected or sensitive operation.
- Check how the API handles invalid and boundary input.

## 2. Scope

All 88 operations on 57 paths are in scope, delivered in three waves.

| Wave | Area | Operations |
|---|---|---|
| 1 | User | 14 |
| 1 | TOTP | 2 |
| 1 | Product | 10 |
| 1 | Brand | 8 |
| 1 | Category | 10 |
| 1 | Cart | 6 |
| 1 | Invoice | 11 |
| 2 | Contact | 6 |
| 2 | Favorite | 4 |
| 2 | Product Spec | 6 |
| 2 | Report | 7 |
| 3 | Payment | 1 |
| 3 | Postcode | 1 |
| 3 | Image | 1 |
| 3 | Stream (Server-Sent Events) | 1 |
| | **Total** | **88** |

Out of scope: the web user interface, performance testing and penetration testing.

## 3. Test approach

| Type | Description |
|---|---|
| Positive | At least one valid request per operation, checking status code and body |
| Schema | Response body validated against the specification, where a schema is defined |
| Strict contract | Additional required fields and types defined by the tester |
| Access control | Calls as anonymous, customer, another customer and admin |
| Negative | Missing fields, wrong types, unknown identifiers, unsupported methods and media types |
| Boundary | Values at and around documented limits such as maximum length |

The specification declares authentication for 44 of the 88 operations. Operations that change data without declaring authentication are checked explicitly.

The response component schemas define no required properties, so schema validation alone would accept incomplete responses. Strict contract checks cover this gap. A schema mismatch is recorded separately from a functional defect.

## 4. Environment

| Item | Value |
|---|---|
| Application | Docker Compose, local machine and CI |
| Base URL | http://localhost:8091 |

Tests never target the publicly deployed Toolshop site.

## 5. Test data

- Only fake data is used.
- Customer accounts are created at run time with `example.com` email addresses.
- Admin credentials come from environment variables and are not committed.
- Tests create the data they change and do not depend on execution order.
- The database can be re-seeded to restore a known state.

## 6. Entry and exit criteria

Entry: the application is running and `GET /status` returns 200.

Exit:

- Every operation in scope has at least one executed test.
- Every failure is analysed and classified.
- Every confirmed defect has a bug report.

## 7. Deliverables

- Test plan and test cases
- Automated pytest suite
- Bug reports
- HTML test report published by GitHub Actions to GitHub Pages
- README

## 8. Defect classification

| Severity | Definition |
|---|---|
| Major | Wrong data is saved, the server fails, or access control is broken |
| Minor | Unexpected behaviour that does not affect data or permissions |

Confirmed defects are numbered FND-01, FND-02 and so on. Severity is proposed by the tester.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Python libraries may not fully support OpenAPI 3.2.0 | Verify during setup, validate with JSON Schema if needed |
| The specification may differ from real behaviour | Confirm by calling the API before reporting |
| Orders reduce product stock | Pick products that are in stock, re-seed when needed |
| Some operations change shared accounts or catalogue data | Create dedicated test data |
| Scope is large | Deliver in waves, each wave leaves a working suite |

## 10. Confirmed findings

| ID | Endpoint | Finding | Severity |
|---|---|---|---|
| FND-01 | GET /users/me, GET /users/{userId} | A customer registered with only the required fields gets `null` for `address.street`, `address.city`, `address.country` and `dob`, but the response schema declares them as `string`. | Minor |
| FND-02 | QUERY /brands/search | The body field `q` is documented as required, but a request with `{}` returns 200 with every brand instead of being rejected. | Minor |
| FND-03 | POST /categories | An unknown `parent_id` returns 500 instead of a validation error. | Major |
| FND-04 | PUT /categories/{categoryId} | A category can be saved as its own parent. After that, GET /categories/tree/{categoryId} returns 500. | Major |
| FND-05 | QUERY /categories/search | The body field `q` is documented as required, but a request with `{}` returns 200 with every category. | Minor |
| FND-06 | GET /products | Sorting by an unknown column (`sort=unknown,asc`) returns 500. | Major |
| FND-07 | POST /products | A created product returns status 201, but the document declares 200. | Minor |
| FND-08 | POST /products, PUT /products/{productId} | A price of -1 is accepted and saved. POST also accepts a price of 0 (the document declares no minimum). | Major |
| FND-09 | POST /products | Unknown `brand_id`, `category_id` and `product_image_id` return 500 instead of a validation error. | Major |
| FND-10 | GET /products/{productId}/related | An unknown product id returns 500 instead of 404. | Major |
| FND-11 | QUERY /products/search | The body field `q` is documented as required, but a request with `{}` returns 200 with an empty list. | Minor |
| FND-12 | GET /users/search | A customer can search all users and receives their personal data (email, phone, date of birth, address). | Major |
| FND-13 | PATCH /users/{userId} | Changing the email to one already in use returns 403 with the raw SQL error, including database details. | Major |
| FND-14 | GET /users/refresh | A request without a token returns 500 instead of 401. | Major |
| FND-15 | POST /users/register | An email without `@` is accepted. | Major |
| FND-16 | POST /users/register | A date of birth of 76 years ago is accepted, although the document sets an upper limit of 75. | Major |
| FND-17 | POST /users/forgot-password | An unknown email returns 422 and a known one returns 200, so registered emails can be discovered. | Minor |
| FND-18 | PUT /users/{userId} | Address street, city and country are required, although the document marks none of them as required. | Minor |
| FND-19 | PUT /carts/{cartId}/product/quantity | The response is `{"result": "item added or updated"}`, but the document describes a `success` flag. | Minor |
| FND-20 | PUT /carts/{cartId}/product/quantity | For a product that is not in the cart, the response reports success although nothing changes. | Minor |
| FND-21 | DELETE /carts/{cartId}/product/{productId} | Removing a product that is not in the cart returns 204 instead of 404. | Minor |
| FND-22 | POST /invoices, POST /invoices/guest | A created invoice returns status 201, but the document declares 200. | Minor |
| FND-23 | POST /invoices | An invoice is created when `billing_state` or `billing_postal_code` is left out. | Major |
| FND-24 | POST /invoices | Invalid payment details are accepted: bank account number `abc!@#`, card number `123`, expiry date `13/2020` and CVV `1`. | Major |
| FND-25 | POST /invoices | Instalment counts of `0`, `5` and `abc` are accepted. | Major |
| FND-26 | POST /invoices | An unknown cart id returns 404 but an invoice is still saved. An empty cart creates an invoice with a total of 0. | Major |
| FND-27 | PUT /invoices/{invoiceId}/status | Setting the status an invoice already has returns 404 "Invoice not found". | Minor |
| FND-28 | PUT /invoices/{invoiceId}/status | A customer can change the status of an invoice. | Major |
| FND-29 | GET /invoices/{invoice_number}/download-pdf-status | A new invoice returns 400 with status `NOT_INITIATED`, which is not a documented value. | Minor |
| FND-30 | GET /invoices/{invoice_number}/download-pdf-status | An unknown invoice number returns 400 instead of 404. | Minor |
| FND-31 | GET /invoices/{invoice_number}/download-pdf | A customer can download the PDF of another customer's invoice. | Major |
| FND-32 | QUERY /invoices/search | A request with `{}` returns 200 with an empty list instead of being rejected. | Minor |
| FND-33 | POST /messages | The created message is returned instead of the documented `success` flag. | Minor |
| FND-34 | POST /messages | A guest message without an email returns 500 with the server stack trace. | Major |
| FND-35 | POST /messages | A name of 120 characters, which is the documented limit, returns 500. | Major |
| FND-36 | GET /messages/{messageId} | An unknown message, or another customer's message, returns 200 with an empty list instead of 404. | Minor |
| FND-37 | POST /messages/{messageId}/attach-file | Attaching a file to an unknown message reports success. | Minor |
| FND-38 | POST /messages/{messageId}/reply | A reply returns 201 without the user object, but the document declares 200 with the user. | Minor |
| FND-39 | POST /messages/{messageId}/reply | A customer can reply to another customer's message. | Major |
| FND-40 | PUT /messages/{messageId}/status | The documented status `ON_HOLD` is rejected with 422. | Minor |
| FND-41 | PUT /messages/{messageId}/status | A customer can change the status of a message. | Major |
| FND-42 | POST /favorites | Adding a favorite returns status 201, but the document declares 200. | Minor |
| FND-43 | GET /favorites/{favoriteId} | A customer can read another customer's favorite. | Major |
| FND-44 | DELETE /favorites/{favoriteId} | Deleting an unknown favorite, or another customer's favorite, returns 204 although nothing is removed. | Minor |
| FND-45 | POST /products/{productId}/specs | A customer can add a spec to a product. | Major |
| FND-46 | PUT /products/{productId}/specs/{specId} | A customer can change a product spec. | Major |
| FND-47 | DELETE /products/{productId}/specs/{specId} | A customer can delete a product spec. | Major |
| FND-48 | GET /reports/total-sales-of-years | A non-numeric `years` value returns 500 with the server stack trace. | Major |
| FND-49 | POST /payment/check | An unknown payment method, or an empty body, is reported as a successful payment. | Minor |
| FND-50 | POST /payment/check | Instalment counts of `0` and `5` are reported as a successful payment. | Minor |
| FND-51 | POST /brands | A list sent as `name` returns 500 with the server stack trace. | Major |
| FND-52 | POST /messages | A list sent as `message` returns 500 with the server stack trace. | Major |
| FND-53 | POST /invoices | Text sent as `payment_details` returns 500 with the server stack trace. | Major |
| FND-54 | PATCH /users/{userId} | An email without `@` is saved. | Major |
 