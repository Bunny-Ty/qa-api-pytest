# Test Plan: Toolshop REST API

| Item | Value |
|---|---|
| Project | qa-api-pytest |
| Story | PROJECT-54 |
| Application under test | Toolshop API 5.0.0 (testsmith-io/practice-software-testing, sprint5) |
| Specification | OpenAPI 3.2.0, served by the local application |
| Tools | Python 3.14, pytest, requests |
| Status | Draft |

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
| FND-01 | GET /users/me | A customer registered with only the required fields gets `null` for `address.street`, `address.city`, `address.country` and `dob`, but the response schema declares them as `string`. | Minor |