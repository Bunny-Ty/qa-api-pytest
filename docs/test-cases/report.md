# Test Cases: Report

27 test cases for 7 operations. Expected results describe what the API **should** do (specification and common REST conventions), not verified behaviour.

| No. | ID | Endpoint | Test case | Input data | Expected result | Type | Auto | Known issue |
|---|---|---|---|---|---|---|---|---|
| 1 | TC-REP-01 | GET /reports/total-sales-per-country | Read as admin | Admin token | 200, items have billing_country and total_sales | Positive | Yes | - |
| 2 | TC-REP-02 | GET /reports/total-sales-per-country | Without token | No token | 401 | Security | Yes | - |
| 3 | TC-REP-03 | GET /reports/total-sales-per-country | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 4 | TC-REP-04 | GET /reports/top10-purchased-products | Read as admin | Admin token | 200, at most 10 items with name and count | Positive | Yes | - |
| 5 | TC-REP-05 | GET /reports/top10-purchased-products | Without token | No token | 401 | Security | Yes | - |
| 6 | TC-REP-06 | GET /reports/top10-purchased-products | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 7 | TC-REP-07 | GET /reports/top10-best-selling-categories | Read as admin | Admin token | 200, at most 10 items with category_name and total_earned | Positive | Yes | - |
| 8 | TC-REP-08 | GET /reports/top10-best-selling-categories | Without token | No token | 401 | Security | Yes | - |
| 9 | TC-REP-09 | GET /reports/top10-best-selling-categories | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 10 | TC-REP-10 | GET /reports/total-sales-of-years | Read as admin | Admin token, years: 2 | 200, items have year and total | Positive | Yes | - |
| 11 | TC-REP-11 | GET /reports/total-sales-of-years | Without token | No token | 401 | Security | Yes | - |
| 12 | TC-REP-12 | GET /reports/total-sales-of-years | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 13 | TC-REP-13 | GET /reports/total-sales-of-years | Invalid years value | years: 0, -1, abc | 200 or 422, no 5xx | Boundary | Yes | FND-48 |
| 14 | TC-REP-14 | GET /reports/average-sales-per-month | Read as admin | Admin token, current year | 200, month from 1 to 12, average and amount are numbers | Positive | Yes | - |
| 15 | TC-REP-15 | GET /reports/average-sales-per-month | Without token | No token | 401 | Security | Yes | - |
| 16 | TC-REP-16 | GET /reports/average-sales-per-month | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 17 | TC-REP-17 | GET /reports/average-sales-per-month | Year without data or invalid | year: 1900, abc | 200 with no sales or 422, no 5xx | Boundary | Yes | - |
| 18 | TC-REP-18 | GET /reports/average-sales-per-week | Read as admin | Admin token, current year | 200, week from 1 to 53, average and amount are numbers | Positive | Yes | - |
| 19 | TC-REP-19 | GET /reports/average-sales-per-week | Without token | No token | 401 | Security | Yes | - |
| 20 | TC-REP-20 | GET /reports/average-sales-per-week | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 21 | TC-REP-21 | GET /reports/average-sales-per-week | Year without data or invalid | year: 1900, abc | 200 with no sales or 422, no 5xx | Boundary | Yes | - |
| 22 | TC-REP-22 | GET /reports/customers-by-country | Read as admin | Admin token | 200, items have country and amount | Positive | Yes | - |
| 23 | TC-REP-23 | GET /reports/customers-by-country | Without token | No token | 401 | Security | Yes | - |
| 24 | TC-REP-24 | GET /reports/customers-by-country | Read as customer | Customer token | 403, no data | Security | Yes | - |
| 25 | TC-REP-25 | GET /reports/total-sales-per-country | New order is counted | Order with a known country and total | Once the order is COMPLETED and the 5-minute report cache is cleared, the total for that country grows by the order total | Positive | Yes | - |
| 26 | TC-REP-26 | GET /reports/top10-purchased-products | Result order | Admin token | Items sorted by count, highest first | Positive | Yes | - |
| 27 | TC-REP-27 | GET /reports/customers-by-country | New customer is counted | Register a customer with a known country | After the report cache is cleared, the amount for that country grows by one | Positive | Yes | - |
 