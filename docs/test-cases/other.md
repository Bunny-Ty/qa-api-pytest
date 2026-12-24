# Test Cases: Payment, Postcode, Image and Stream

21 test cases for 4 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-PAY-01 | POST /payment/check | Each payment method with valid details | Five payment methods | 200 with a success message | Positive | Yes | - |
| 2 | TC-PAY-02 | POST /payment/check | Unknown payment method | payment_method: "cheque" | 422, no 5xx | Negative | Yes | FND-49 |
| 3 | TC-PAY-03 | POST /payment/check | Invalid payment details | Wrong format per payment method | 422, no success message | Negative | Yes | - |
| 4 | TC-PAY-04 | POST /payment/check | Empty body | {} | 422, no success message | Negative | Yes | FND-49 |
| 5 | TC-PAY-05 | POST /payment/check | Invalid installment count | monthly_installments: "0", "5", "abc" | 422, no success message | Boundary | Yes | FND-50 |
| 6 | TC-POST-01 | GET /postcode-lookup | Look up an address | country, postcode, house_number | 200, street, city, state, country, postcode | Positive | Yes | - |
| 7 | TC-POST-02 | GET /postcode-lookup | Same input, same result | Two identical requests | Identical responses | Positive | Yes | - |
| 8 | TC-POST-03 | GET /postcode-lookup | Missing required parameter | Without country or postcode | 422 | Negative | Yes | - |
| 9 | TC-POST-04 | GET /postcode-lookup | Length limits | country 40/41, postcode 10/11, house_number 10/11 characters | Over limit 422 | Boundary | Yes | - |
| 10 | TC-POST-05 | GET /postcode-lookup | Postcode format of another country | country: NL, postcode: 1011 | 422 | Negative | Yes | - |
| 11 | TC-IMG-01 | GET /images | List images | None | 200, array of images | Positive | Yes | - |
| 12 | TC-IMG-02 | GET /images | Every item matches the strict contract | None | Each item has id, file_name and title | Schema | Yes | - |
| 13 | TC-SSE-01 | GET /sales-stream | Default stream | No parameters | 200, text/event-stream, open event first, end event last | Positive | Yes | - |
| 14 | TC-SSE-02 | GET /sales-stream | Limit is respected | limit: 1, 50 | No more sale events than the limit | Boundary | Yes | - |
| 15 | TC-SSE-03 | GET /sales-stream | Limit out of range | limit: 0, 51, abc | Value is clamped or 422, no 5xx | Boundary | Yes | - |
| 16 | TC-SSE-04 | GET /sales-stream | Interval out of range | interval: 99, 3001 | Value is clamped or 422, no 5xx | Boundary | Yes | - |
| 17 | TC-SSE-05 | GET /sales-stream | Same seed, same sequence | seed: 42, twice | Same products and quantities in the same order | Positive | Yes | - |
| 18 | TC-SSE-06 | GET /sales-stream | Event ids increase | limit: 5 | Each sale id is higher than the one before | Positive | Yes | - |
| 19 | TC-SSE-07 | GET /sales-stream | Resume numbering | Last-Event-ID header | Ids continue after the given value | Positive | Yes | - |
| 20 | TC-SSE-08 | GET /sales-stream | Sale payload | limit: 3 | Data is valid JSON, remaining_stock is not negative | Schema | Yes | - |
| 21 | TC-SSE-09 | GET /sales-stream | Sold out product | Long stream with a seed | A sold out product is not sold again | Positive | Yes | - |
 