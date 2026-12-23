"""User and TOTP test cases (docs/test-cases/user.md). Function names and ids carry the case ID.

Every test that changes an account creates its own, so shared accounts are never locked or altered.
"""
import base64
import hashlib
import hmac
import re
import struct
import time
import uuid
from datetime import date, timedelta

import pytest

from api.schema import assert_matches_schema, load_spec
from conftest import logged_in_client, new_customer_data
from test_products import order_product, page

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"
USER_FIELDS = ["id", "first_name", "last_name", "email"]
NEW_PASSWORD = f"Nw1!{uuid.uuid4().hex}"
ADDRESS = {"street": "Test Street 1", "city": "Test City", "country": "US"}


def register(api, **changes):
    """Register with valid data plus changes. A value of None removes the field."""
    data = {**new_customer_data(), **changes}
    data = {key: value for key, value in data.items() if value is not None}
    return data, api.post("/users/register", json=data)


def create_account(api, **changes):
    data, response = register(api, **changes)
    assert response.status_code == 201, response.text
    return {**data, "id": response.json()["id"]}


def login(api, email, password):
    return api.post("/users/login", json={"email": email, "password": password})


def client_for(account):
    return logged_in_client(account["email"], account["password"])


@pytest.fixture
def account(api):
    return create_account(api)


@pytest.fixture
def client(account):
    return client_for(account)


@pytest.fixture
def other(api):
    return create_account(api)


def profile(client):
    response = client.get("/users/me")
    assert response.status_code == 200, response.text
    return response.json()


def years_ago(years, days=0):
    today = date.today()
    day = 28 if (today.month, today.day) == (2, 29) else today.day
    return (today.replace(year=today.year - years, day=day) + timedelta(days=days)).isoformat()


def totp_code(secret):
    """RFC 6238 code: SHA-1, 30 second step, 6 digits."""
    key = base64.b32decode(secret.upper() + "=" * (-len(secret) % 8))
    digest = hmac.new(key, struct.pack(">Q", int(time.time()) // 30), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    number = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return f"{number % 1_000_000:06d}"


def verify_totp(client, code):
    token = client.session.headers["Authorization"].split()[1]
    return client.post("/totp/verify", json={"access_token": token, "totp": code})


def items(response):
    body = response.json()
    return body["data"] if isinstance(body, dict) else body


def test_tc_user_01_register(api):
    data, response = register(api)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"]
    for field in ("first_name", "last_name", "email"):
        assert body[field] == data[field]


def test_tc_user_02_register_response_hides_password(api):
    _, response = register(api)
    assert not [key for key in response.json() if "password" in key.lower()]


def test_tc_user_03_register_existing_email(api, account):
    _, response = register(api, email=account["email"])
    assert response.status_code in (409, 422), response.text


@pytest.mark.parametrize(
    "field", ["first_name", "last_name", "email", "password"],
    ids=lambda field: f"TC-USER-04 no {field}",
)
def test_register_without_required_field(api, field):
    _, response = register(api, **{field: None})
    assert response.status_code == 422, response.text


@pytest.mark.parametrize(
    "password",
    [
        pytest.param("Zq1!vKx", id="TC-USER-05 7 characters"),
        pytest.param(f"zq1!{uuid.uuid4().hex}", id="TC-USER-05 no uppercase"),
        pytest.param(f"ZQ1!{uuid.uuid4().hex.upper()}", id="TC-USER-05 no lowercase"),
        pytest.param("Zq!vKxWmPtRdLs", id="TC-USER-05 no number"),
        pytest.param(f"Zq1{uuid.uuid4().hex}", id="TC-USER-05 no symbol"),
    ],
)
def test_register_weak_password(api, password):
    data, response = register(api, password=password)
    assert response.status_code == 422, response.text
    assert login(api, data["email"], password).status_code == 401


@pytest.mark.parametrize(
    "field, length, expected",
    [("first_name", 40, 201), ("first_name", 41, 422), ("last_name", 20, 201), ("last_name", 21, 422)],
    ids=["TC-USER-06 first 40", "TC-USER-06 first 41", "TC-USER-06 last 20", "TC-USER-06 last 21"],
)
def test_register_name_length(api, field, length, expected):
    _, response = register(api, **{field: "a" * length})
    assert response.status_code == expected, response.text


@pytest.mark.parametrize(
    "dob, expected",
    [
        pytest.param(years_ago(18, -2), 201, id="TC-USER-07 over 18"),
        pytest.param(years_ago(18, 2), 422, id="TC-USER-07 under 18"),
        pytest.param(years_ago(75, 2), 201, id="TC-USER-07 under 75"),
        pytest.param(
            years_ago(76, -2),
            422,
            id="TC-USER-07 over 76",
            marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-16: a date of birth over the upper age limit is accepted"),
        ),
    ],
)
def test_register_age_limit(api, dob, expected):
    _, response = register(api, dob=dob)
    assert response.status_code == expected, response.text


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"email": f"no-at-sign-{uuid.uuid4().hex}"}, id="TC-USER-08 email", marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-15: an email without @ is accepted")),
        pytest.param({"dob": "31-02-2000"}, id="TC-USER-08 dob"),
    ],
)
def test_register_invalid_format(api, changes):
    _, response = register(api, **changes)
    assert response.status_code == 422, response.text


def test_tc_user_09_register_with_admin_role(api):
    account = create_account(api, role="admin")
    assert client_for(account).get("/users").status_code in (401, 403)


def test_tc_user_10_login(api, account):
    response = login(api, account["email"], account["password"])
    assert response.status_code == 200
    body = response.json()
    assert body["access_token"] and body["token_type"] and body["expires_in"]


def test_tc_user_11_login_wrong_password(api, account):
    response = login(api, account["email"], NEW_PASSWORD)
    assert response.status_code == 401, response.text
    assert "access_token" not in response.json()


def test_tc_user_12_login_unknown_email(api, account):
    wrong = login(api, account["email"], NEW_PASSWORD)
    unknown = login(api, f"qa-{uuid.uuid4().hex}@example.com", NEW_PASSWORD)
    assert unknown.status_code == 401, unknown.text
    assert unknown.json() == wrong.json()


def test_tc_user_13_login_without_fields(api):
    response = api.post("/users/login", json={})
    assert response.status_code in (401, 422), response.text


def test_tc_user_14_current_user(account, client):
    body = profile(client)
    assert (body["id"], body["email"]) == (account["id"], account["email"])


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({}, id="TC-USER-15 no token"),
        pytest.param({"Authorization": "Bearer not-a-token"}, id="TC-USER-15 malformed"),
    ],
)
def test_current_user_without_valid_token(api, headers):
    assert api.get("/users/me", headers=headers).status_code == 401


def test_tc_user_16_refresh(client):
    response = client.get("/users/refresh")
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    client.session.headers["Authorization"] = f"Bearer {token}"
    assert client.get("/users/me").status_code == 200


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-14: refresh without a token returns 500")
def test_tc_user_17_refresh_without_token(api):
    assert api.get("/users/refresh").status_code == 401


def test_tc_user_18_logout(client):
    assert client.get("/users/logout").status_code == 200
    assert client.get("/users/me").status_code == 401


def change_password(client, current, new, confirmation=None):
    return client.post(
        "/users/change-password",
        json={
            "current_password": current,
            "new_password": new,
            "new_password_confirmation": confirmation or new,
        },
    )


def test_tc_user_19_change_password(api, account, client):
    response = change_password(client, account["password"], NEW_PASSWORD)
    assert response.status_code == 200, response.text
    assert login(api, account["email"], NEW_PASSWORD).status_code == 200
    assert login(api, account["email"], account["password"]).status_code == 401


def test_tc_user_20_change_password_wrong_current(api, account, client):
    response = change_password(client, "Wrong-current-1!", NEW_PASSWORD)
    assert response.status_code in (400, 422), response.text
    assert login(api, account["email"], account["password"]).status_code == 200


@pytest.mark.parametrize(
    "new, confirmation",
    [("Zq1!", "Zq1!"), (NEW_PASSWORD, NEW_PASSWORD + "x")],
    ids=["TC-USER-21 short", "TC-USER-21 mismatch"],
)
def test_change_password_invalid_new(api, account, client, new, confirmation):
    response = change_password(client, account["password"], new, confirmation)
    assert response.status_code == 422, response.text
    assert login(api, account["email"], account["password"]).status_code == 200


def test_tc_user_22_change_password_without_token(api):
    assert change_password(api, "a", NEW_PASSWORD).status_code == 401


def test_tc_user_23_forgot_password(api, account):
    response = api.post("/users/forgot-password", json={"email": account["email"]})
    assert response.status_code == 200, response.text

    # The document names the password that a reset sets.
    text = load_spec(api)["paths"]["/users/forgot-password"]["post"]["description"]
    reset_password = re.search(r"`([^`]+)`", text).group(1)
    assert login(api, account["email"], reset_password).status_code == 200


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-17: the response reveals whether an email is registered")
def test_tc_user_24_forgot_password_unknown_email(api, account):
    known = api.post("/users/forgot-password", json={"email": account["email"]})
    unknown = api.post("/users/forgot-password", json={"email": f"qa-{uuid.uuid4().hex}@example.com"})
    assert (unknown.status_code, unknown.json()) == (known.status_code, known.json())


def test_tc_user_25_list_as_admin(admin_api):
    response = admin_api.get("/users")
    assert response.status_code == 200
    assert response.json()["data"]


def test_tc_user_26_list_as_customer(client):
    response = client.get("/users")
    assert response.status_code == 403, response.text
    assert "data" not in response.json()


def test_tc_user_27_list_without_token(api):
    assert api.get("/users").status_code == 401


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-01: optional address fields and dob are null but documented as string")
def test_tc_user_28_own_profile_by_id(account, client):
    response = client.get(f"/users/{account['id']}")
    assert response.status_code == 200, response.text
    assert_matches_schema(client, response, "/users/{userId}", USER_FIELDS)


def test_tc_user_29_read_another_user(client, other):
    response = client.get(f"/users/{other['id']}")
    assert response.status_code in (403, 404), response.text
    assert other["email"] not in response.text


def test_tc_user_30_read_unknown_user(admin_api):
    response = admin_api.get(f"/users/{UNKNOWN_ID}")
    assert response.status_code == 404, response.text


def test_tc_user_31_replace_own_profile(account, client):
    data = {
        "first_name": "Replaced",
        "last_name": "Person",
        "email": account["email"],
        "password": account["password"],
        "address": ADDRESS,
    }
    response = client.put(f"/users/{account['id']}", json=data)
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True
    body = profile(client)
    assert (body["first_name"], body["last_name"]) == ("Replaced", "Person")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-18: address fields are required although the document marks them optional")
def test_tc_user_31_replace_with_required_fields_only(account, client):
    data = {key: account[key] for key in ("first_name", "last_name", "email", "password")}
    response = client.put(f"/users/{account['id']}", json=data)
    assert response.status_code == 200, response.text


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT", id="TC-USER-32"), pytest.param("PATCH", id="TC-USER-34")],
)
def test_change_another_user(client, other, method):
    data = {**new_customer_data(), "address": ADDRESS, "first_name": "Intruder", "email": other["email"]}
    response = client.request(method, f"/users/{other['id']}", json=data)
    assert response.status_code == 403, response.text
    assert profile(client_for(other))["first_name"] == other["first_name"]


def test_tc_user_33_patch_first_name(account, client):
    before = profile(client)
    response = client.patch(f"/users/{account['id']}", json={"first_name": "Patched"})
    assert response.status_code == 200, response.text
    assert profile(client) == {**before, "first_name": "Patched"}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-13: a duplicate email returns 403 with the SQL error")
def test_tc_user_35_patch_email_of_another_account(account, client, other):
    response = client.patch(f"/users/{account['id']}", json={"email": other["email"]})
    assert response.status_code in (409, 422), response.text
    assert profile(client)["email"] == account["email"]


def test_tc_user_36_delete_as_admin(api, admin_api, account):
    assert admin_api.delete(f"/users/{account['id']}").status_code == 204
    assert login(api, account["email"], account["password"]).status_code == 401


def test_tc_user_37_delete_as_customer(api, client, other):
    response = client.delete(f"/users/{other['id']}")
    assert response.status_code == 403, response.text
    assert login(api, other["email"], other["password"]).status_code == 200


def test_tc_user_38_delete_without_token(api, account):
    assert api.delete(f"/users/{account['id']}").status_code == 401
    assert login(api, account["email"], account["password"]).status_code == 200


def test_tc_user_39_delete_user_with_invoice(api, admin_api, account, client):
    products = page(api)["data"]
    product_id = next(item["id"] for item in products if item["in_stock"] and not item["is_rental"])
    order_product(client, product_id)

    response = admin_api.delete(f"/users/{account['id']}")

    assert response.status_code == 409, response.text
    assert login(api, account["email"], account["password"]).status_code == 200


def test_tc_user_40_search_as_admin(api, admin_api):
    account = create_account(api, first_name=f"Find{uuid.uuid4().hex[:12]}")
    response = admin_api.get("/users/search", params={"q": account["first_name"]})
    assert response.status_code == 200, response.text
    assert account["id"] in [item["id"] for item in items(response)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="FND-12: a customer can search all users")
def test_tc_user_41_search_as_customer(client, other):
    response = client.get("/users/search", params={"q": other["first_name"]})
    assert response.status_code == 403, response.text
    assert other["email"] not in response.text


def test_tc_user_42_query_search(api, admin_api):
    account = create_account(api, first_name=f"Find{uuid.uuid4().hex[:12]}")
    words = {"q": account["first_name"]}
    response = admin_api.query("/users/search", json=words)
    assert response.status_code == 200, response.text
    assert items(response) == items(admin_api.get("/users/search", params=words))


def test_tc_user_43_query_search_wrong_media_type(admin_api):
    response = admin_api.query("/users/search", data="q=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415, response.text


def test_tc_user_44_query_search_without_token(api):
    assert api.query("/users/search", json={"q": "a"}).status_code == 401


def test_tc_user_45_totp_setup(client):
    response = client.post("/totp/setup")
    assert response.status_code == 200, response.text
    assert response.json()["secret"] and response.json()["qrCodeUrl"]


def test_tc_user_46_totp_setup_after_enabling(client):
    secret = client.post("/totp/setup").json()["secret"]
    assert verify_totp(client, totp_code(secret)).status_code == 200
    response = client.post("/totp/setup")
    assert response.status_code == 400, response.text


def test_tc_user_47_totp_setup_without_token(api):
    assert api.post("/totp/setup").status_code == 401


def test_tc_user_48_totp_verify_correct_code(client):
    secret = client.post("/totp/setup").json()["secret"]
    response = verify_totp(client, totp_code(secret))
    assert response.status_code == 200, response.text
    assert profile(client)["totp_enabled"] is True


def test_tc_user_49_totp_verify_wrong_code(client):
    assert client.post("/totp/setup").status_code == 200
    response = verify_totp(client, "000000")
    assert response.status_code == 400, response.text
    assert not profile(client).get("totp_enabled")
