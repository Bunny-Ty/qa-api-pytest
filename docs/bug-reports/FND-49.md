# FND-49: An unknown payment method, or an empty body, is reported as a successful payment

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /payment/check |
| Test case | TC-PAY-02, TC-PAY-04 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

An unknown payment method, or an empty body, is reported as a successful payment.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /payment/check` with `"payment_method": "cheque"`
2. `POST /payment/check` with body `{}`

## Expected result

422.

## Actual result

200 `Payment was successful`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_pay_02_unknown_method`

```text
AssertionError: {"message":"Payment was successful"}
assert 200 == 422
```

`test_tc_pay_04_empty_body`

```text
AssertionError: {"message":"Payment was successful"}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_other.py::test_tc_pay_02_unknown_method" --runxfail
pytest "tests/test_other.py::test_tc_pay_04_empty_body" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
