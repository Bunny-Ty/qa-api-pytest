# FND-39: A customer can reply to another customer's message

| Field | Value |
|---|---|
| Severity | Major |
| Endpoint | POST /messages/{messageId}/reply |
| Test case | TC-MSG-19 |
| Environment | Toolshop sprint 5 in local Docker (`http://localhost:8091`), freshly seeded database |
| Status | Open, reproduced on 2026-12-25 |

## Description

A customer can reply to another customer's message.

## Preconditions

A message sent by one customer; logged in as a second customer.

## Steps to reproduce

1. `POST /messages/{messageId}/reply` with the second customer's token

## Expected result

403 or 404 and the message does not change.

## Actual result

201, the reply is added and the status changes to `IN_PROGRESS`.

## Evidence

Output of the automated test run (long lines are cut).

`test_tc_msg_19_reply_to_another_customers_message`

```text
AssertionError: assert {'id': '01map...l': None, ...} == {'id': '01map...l': None, ...}
Differing items:
{'status': 'IN_PROGRESS'} != {'status': 'NEW'}
{'replies': [{'id': '01mapstz4ea4px092jggkyhvw5', 'message': 'Thank you for your message.', 'created_at': '2026-12-25 ..., 'user': {'id': '01mapstyz44hr9yvg3e8dxwrpf', 'provider': None, 'first_name':  ...
```

## How to reproduce with the automated test

With Toolshop running locally, run from the project root:

```text
pytest "tests/test_contacts.py::test_tc_msg_19_reply_to_another_customers_message" --runxfail
```

The test **fails** while the defect still exists. It passes once the defect is fixed.
