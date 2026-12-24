# Test Cases: Invoice

38 test cases for 11 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-INV-01 | POST /invoices | Create an invoice | Customer token, filled cart, address from postcode lookup, bank-transfer | 200 as specified, body has id and invoice_number | Positive | Yes | FND-22 |
| 2 | TC-INV-02 | POST /invoices | Each payment method | cash-on-delivery, credit-card, buy-now-pay-later, gift-card with valid details | 200 as specified, invoice created | Positive | Yes | FND-22 |
| 3 | TC-INV-03 | POST /invoices | Totals match the cart | Cart with two products | Lines and total match prices and quantities | Positive | Yes | - |
| 4 | TC-INV-04 | POST /invoices | Without token | No token | 401, nothing created | Security | Yes | - |
| 5 | TC-INV-05 | POST /invoices | Missing required field | One required field removed at a time | 422, nothing created | Negative | Yes | FND-23 |
| 6 | TC-INV-06 | POST /invoices | Unknown payment method | payment_method: "cheque" | 422, nothing created | Negative | Yes | - |
| 7 | TC-INV-07 | POST /invoices | Invalid payment details | Wrong format per payment method | 422, nothing created | Negative | Yes | FND-24 |
| 8 | TC-INV-08 | POST /invoices | Invalid installment count | monthly_installments: "0", "5", "abc" | 422, nothing created | Boundary | Yes | FND-25 |
| 9 | TC-INV-09 | POST /invoices | Unknown or empty cart | Random cart id, empty cart | 404 or 422, nothing created | Negative | Yes | FND-26 |
| 10 | TC-INV-10 | POST /invoices/guest | Guest checkout | Filled cart, guest name and example.com email | 200 as specified, invoice created | Positive | Yes | FND-22 |
| 11 | TC-INV-11 | POST /invoices/guest | Invalid guest data | Missing name, malformed email | 422, nothing created | Negative | Yes | - |
| 12 | TC-INV-12 | GET /invoices | List own invoices | Customer token | 200, only invoices of this customer | Security | Yes | - |
| 13 | TC-INV-13 | GET /invoices | List as admin | Admin token | 200, invoices of several customers | Positive | Yes | - |
| 14 | TC-INV-14 | GET /invoices | Without token | No token | 401 | Security | Yes | - |
| 15 | TC-INV-15 | GET /invoices/{invoiceId} | Get own invoice | Customer token | 200, values match the created invoice | Positive | Yes | - |
| 16 | TC-INV-16 | GET /invoices/{invoiceId} | Get another customer's invoice | Second customer token | 404 or 403, no data returned | Security | Yes | - |
| 17 | TC-INV-17 | GET /invoices/{invoiceId} | Get an unknown invoice | Random id | 404 | Negative | Yes | - |
| 18 | TC-INV-18 | PUT /invoices/{invoiceId} | Replace as owner or admin | New billing values | 200, success true, new values returned by GET | Positive | Yes | - |
| 19 | TC-INV-19 | PUT /invoices/{invoiceId} | Replace another customer's invoice | Second customer token | 403 or 404, invoice unchanged | Security | Yes | - |
| 20 | TC-INV-20 | PATCH /invoices/{invoiceId} | Change one billing field | billing_city | 200, only that field changed | Positive | Yes | - |
| 21 | TC-INV-21 | PATCH /invoices/{invoiceId} | Patch another customer's invoice | Second customer token | 403 or 404, invoice unchanged | Security | Yes | - |
| 22 | TC-INV-22 | PUT /invoices/{invoiceId}/status | Set each allowed status | Admin token, five enum values | 200, status updated | Positive | Yes | FND-27 |
| 23 | TC-INV-23 | PUT /invoices/{invoiceId}/status | Unknown status | status: "LOST" | 422, status unchanged | Negative | Yes | - |
| 24 | TC-INV-24 | PUT /invoices/{invoiceId}/status | Status message length | 4, 5, 50 and 51 characters | 5 and 50 accepted, 4 and 51 rejected with 422 | Boundary | Yes | - |
| 25 | TC-INV-25 | PUT /invoices/{invoiceId}/status | Change status as customer | Customer token | 403, status unchanged | Security | Yes | FND-28 |
| 26 | TC-INV-26 | GET /invoices/{invoice_number}/download-pdf-status | Status of own invoice | Customer token | 200, status is INITIATED, IN_PROGRESS or COMPLETED | Positive | Yes | FND-29 |
| 27 | TC-INV-27 | GET /invoices/{invoice_number}/download-pdf-status | Unknown invoice number | Random number | 404 | Negative | Yes | FND-30 |
| 28 | TC-INV-28 | GET /invoices/{invoice_number}/download-pdf | Download a finished PDF | Own invoice, status COMPLETED | 200, a PDF file | Positive | Yes | - |
| 29 | TC-INV-29 | GET /invoices/{invoice_number}/download-pdf | Download another customer's PDF | Second customer token | 403 or 404, no file | Security | Yes | FND-31 |
| 30 | TC-INV-30 | GET /invoices/{invoice_number}/download-pdf | Without token | No token | 401 | Security | Yes | - |
| 31 | TC-INV-31 | GET /invoices/search | Search by invoice number | q: own invoice number | 200, result contains that invoice | Positive | Yes | - |
| 32 | TC-INV-32 | GET /invoices/search | Search for another customer's invoice | Second customer token | 200, invoice not included | Security | Yes | - |
| 33 | TC-INV-33 | GET /invoices/search | Search with no match | q: random text | 200, empty data | Negative | Yes | - |
| 34 | TC-INV-34 | GET /invoices/search | Without token | No token | 401 | Security | Yes | - |
| 35 | TC-INV-35 | QUERY /invoices/search | Search with a JSON body | {"q": "..."} | 200, same result as GET | Positive | Yes | - |
| 36 | TC-INV-36 | QUERY /invoices/search | Wrong media type | Content-Type: text/plain | 415 | Negative | Yes | - |
| 37 | TC-INV-37 | QUERY /invoices/search | Body without q | {} | 422, no 5xx | Negative | Yes | FND-32 |
| 38 | TC-INV-38 | QUERY /invoices/search | Without token | No token | 401 | Security | Yes | - |