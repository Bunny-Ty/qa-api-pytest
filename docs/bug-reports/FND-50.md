# FND-50: Instalment counts of `0` and `5` are reported as a successful payment

| Field | Value |
|---|---|
| Severity | Minor |
| Endpoint | POST /payment/check |
| Test case | TC-PAY-05 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

Instalment counts of `0` and `5` are reported as a successful payment.

## Preconditions

None (no token).

## Steps to reproduce

1. `POST /payment/check` with `payment_method` `buy-now-pay-later` and `monthly_installments` `0` or `5`

## Expected result

422.

## Actual result

200 `Payment was successful`.

## Evidence

Output of the automated test run (long lines are cut).

`test_invalid_installment_count[TC-PAY-05 0]`

```text
AssertionError: {"message":"Payment was successful"}
assert 200 == 422
```

`test_invalid_installment_count[TC-PAY-05 5]`

```text
AssertionError: {"message":"Payment was successful"}
assert 200 == 422
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_other.py::test_invalid_installment_count[TC-PAY-05 0]" --runxfail
pytest "tests/test_other.py::test_invalid_installment_count[TC-PAY-05 5]" --runxfail
```

Each test **fails** while the defect still exists. They pass once the defect is fixed.
