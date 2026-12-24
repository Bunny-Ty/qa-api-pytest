"""Contact test cases (docs/test-cases/contact.md). Function names and ids carry the case ID."""
import uuid

import pytest

from conftest import logged_in_client, new_customer_data

UNKNOWN_ID = "01UNKNOWNUNKNOWNUNKNOWN000"
STATUSES = ["NEW", "ON_HOLD", "IN_PROGRESS", "RESOLVED"]
NO_DEFAULT_TYPE = {"Content-Type": None}


def known(reason):
    """Mark a confirmed defect: the test must keep failing until it is fixed."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


def new_customer(api):
    """Register a customer and return a logged in client with its user id."""
    data = new_customer_data()
    response = api.post("/users/register", json=data)
    assert response.status_code == 201, response.text
    client = logged_in_client(data["email"], data["password"])
    client.user_id = response.json()["id"]
    return client


def content(**changes):
    """Subject and message, with a subject that identifies this message."""
    body = {"subject": f"Subject {uuid.uuid4().hex}", "message": "A question about an order."}
    body.update(changes)
    return body


def guest_content(**changes):
    guest = {"name": "Guest Sender", "email": f"guest-{uuid.uuid4().hex[:12]}@example.com"}
    body = content(**{**guest, **changes})
    return {key: value for key, value in body.items() if value is not None}


def own_messages(client):
    response = client.get("/messages")
    assert response.status_code == 200, response.text
    return response.json()["data"]


def total(client):
    return client.get("/messages").json()["total"]


def read(client, message_id):
    return client.get(f"/messages/{message_id}")


def attach(client, message_id, files=None):
    return client.post(f"/messages/{message_id}/attach-file", files=files, headers=NO_DEFAULT_TYPE)


def reply(client, message_id):
    body = {"subject": "Reply", "message": "Thank you for your message."}
    return client.post(f"/messages/{message_id}/reply", json=body)


def set_status(client, message_id, status):
    return client.put(f"/messages/{message_id}/status", json={"status": status})


@pytest.fixture
def owner(api):
    return new_customer(api)


@pytest.fixture
def other(api):
    return new_customer(api)


@pytest.fixture
def sent(owner):
    """A message sent by the owner, as listed for that customer."""
    body = content()
    response = owner.post("/messages", json=body)
    assert response.status_code in (200, 201), response.text
    found = [item for item in own_messages(owner) if item["subject"] == body["subject"]]
    assert found, "The new message is not in the sender's list"
    return found[0]


def test_tc_msg_01_send_as_guest(api):
    response = api.post("/messages", json=guest_content())
    assert response.status_code == 200, response.text
    assert response.json()["id"] and response.json()["status"] == "NEW"


@known("FND-33: the created message is returned instead of the documented success flag")
def test_tc_msg_01_documented_response(api):
    response = api.post("/messages", json=guest_content())
    assert response.json().get("success") is True, response.text


def test_tc_msg_02_send_as_customer(owner, sent):
    assert sent.get("user_id") == owner.user_id, sent


@pytest.mark.parametrize("field", ["subject", "message"], ids=lambda field: f"TC-MSG-03 no {field}")
def test_missing_required_field(owner, field):
    body = content()
    del body[field]
    response = owner.post("/messages", json=body)
    assert response.status_code == 422, response.text
    assert total(owner) == 0


@known("FND-34: a guest message without email returns 500 with a stack trace")
def test_tc_msg_04_guest_without_email(api, admin_api):
    before = total(admin_api)
    response = api.post("/messages", json=guest_content(email=None))
    assert response.status_code == 422, response.text
    assert total(admin_api) == before


def test_tc_msg_05_malformed_email(api, admin_api):
    before = total(admin_api)
    response = api.post("/messages", json=guest_content(email="not-an-email"))
    assert response.status_code == 422, response.text
    assert total(admin_api) == before


@pytest.mark.parametrize(
    "field, length, accepted",
    [
        pytest.param("name", 120, True, marks=known("FND-35: a name of 120 characters returns 500")),
        ("name", 121, False),
        ("subject", 120, True),
        ("subject", 121, False),
        ("message", 250, True),
        ("message", 251, False),
    ],
    ids=["TC-MSG-06 name 120", "TC-MSG-06 name 121", "TC-MSG-06 subject 120",
         "TC-MSG-06 subject 121", "TC-MSG-06 message 250", "TC-MSG-06 message 251"],
)
def test_length_limits(api, field, length, accepted):
    response = api.post("/messages", json=guest_content(**{field: "a" * length}))
    if accepted:
        assert response.status_code in (200, 201), response.text
    else:
        assert response.status_code == 422, response.text


def test_tc_msg_07_list_as_admin(admin_api, sent):
    response = admin_api.get("/messages")
    assert response.status_code == 200, response.text
    assert response.json()["current_page"] == 1
    assert response.json()["total"] >= 1


def test_tc_msg_08_list_own(owner, sent, other):
    other.post("/messages", json=content())
    assert [item["id"] for item in own_messages(owner)] == [sent["id"]]


def test_tc_msg_09_list_without_token(api):
    assert api.get("/messages").status_code == 401


def test_tc_msg_10_get_own(owner, sent):
    response = read(owner, sent["id"])
    assert response.status_code == 200, response.text
    for field in ["subject", "message"]:
        assert response.json()[field] == sent[field], field


@known("FND-36: an inaccessible or unknown message returns 200, not 404")
def test_tc_msg_11_get_another_customers(sent, other):
    response = read(other, sent["id"])
    assert response.status_code in (403, 404), response.text
    assert sent["subject"] not in response.text


@known("FND-36: an inaccessible or unknown message returns 200, not 404")
def test_tc_msg_12_get_unknown(admin_api):
    response = read(admin_api, UNKNOWN_ID)
    assert response.status_code == 404, response.text


def test_tc_msg_13_attach_empty_text_file(owner, sent):
    response = attach(owner, sent["id"], {"file": ("note.txt", b"", "text/plain")})
    assert response.status_code == 200, response.text
    assert response.json()["success"] is True


def test_tc_msg_14_attach_without_file(owner, sent):
    response = attach(owner, sent["id"])
    assert response.status_code in (400, 422), response.text


@known("FND-37: attaching to an unknown message reports success")
def test_tc_msg_15_attach_to_unknown_message(owner):
    response = attach(owner, UNKNOWN_ID, {"file": ("note.txt", b"", "text/plain")})
    assert response.status_code == 404, response.text


def test_tc_msg_16_attach_without_token(api, sent):
    """The document declares no authentication here, so 200 is noted and not failed."""
    response = attach(api, sent["id"], {"file": ("note.txt", b"", "text/plain")})
    assert response.status_code in (200, 401, 403, 404), response.text


def test_tc_msg_17_reply_as_admin(admin_api, sent):
    response = reply(admin_api, sent["id"])
    assert response.status_code in (200, 201), response.text
    body = response.json()
    assert body["id"] and body["message"]
    replies = read(admin_api, sent["id"]).json()["replies"]
    assert body["id"] in [item["id"] for item in replies]


@known("FND-38: a reply returns 201 without the user object, documented 200 with user")
def test_tc_msg_17_documented_response(admin_api, sent):
    response = reply(admin_api, sent["id"])
    assert response.status_code == 200, response.text
    assert response.json()["user"]


def test_tc_msg_18_reply_without_token(api, admin_api, sent):
    before = read(admin_api, sent["id"]).json()
    response = reply(api, sent["id"])
    assert read(admin_api, sent["id"]).json() == before
    assert response.status_code == 401, response.text


@known("FND-39: a customer can reply to another customer's message")
def test_tc_msg_19_reply_to_another_customers_message(admin_api, sent, other):
    before = read(admin_api, sent["id"]).json()
    response = reply(other, sent["id"])
    assert read(admin_api, sent["id"]).json() == before
    assert response.status_code in (403, 404), response.text


@pytest.mark.parametrize(
    "status",
    [
        pytest.param(
            status,
            id=f"TC-MSG-20 {status}",
            marks=[known("FND-40: the documented status ON_HOLD is rejected")] if status == "ON_HOLD" else [],
        )
        for status in STATUSES
    ],
)
def test_set_status(admin_api, sent, status):
    response = set_status(admin_api, sent["id"], status)
    assert response.status_code == 200, response.text
    assert read(admin_api, sent["id"]).json()["status"] == status


def test_tc_msg_21_unknown_status(admin_api, sent):
    response = set_status(admin_api, sent["id"], "LOST")
    assert response.status_code == 422, response.text
    assert read(admin_api, sent["id"]).json()["status"] == "NEW"


@known("FND-41: a customer can change the status of a message")
def test_tc_msg_22_set_status_as_customer(owner, sent):
    response = set_status(owner, sent["id"], "RESOLVED")
    assert read(owner, sent["id"]).json()["status"] == "NEW"
    assert response.status_code == 403, response.text


def test_tc_msg_23_set_status_without_token(api, owner, sent):
    response = set_status(api, sent["id"], "RESOLVED")
    assert read(owner, sent["id"]).json()["status"] == "NEW"
    assert response.status_code == 401, response.text
