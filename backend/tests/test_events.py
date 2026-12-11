
EVENTS_URL = "/api/events"

FUTURE_EVENT = {
    "event_code": "CONC-001",
    "name": "Sufi Night Live",
    "venue": "Ahmedabad Arena",
    "category": "concert",
    "date_time": "2030-01-15T18:00:00",
    "ticket_price": 1500,
    "seats_available": 100,
}


def create_event(client, headers, **overrides):
    return client.post(
        EVENTS_URL,
        json={**FUTURE_EVENT, **overrides},
        headers=headers
    )


def test_create_event_requires_login(client):
    res = client.post(EVENTS_URL, json=FUTURE_EVENT)
    assert res.status_code == 401


def test_non_admin_cannot_create_event(client, user_headers):
    res = create_event(client, user_headers)
    assert res.status_code == 403


def test_admin_can_create_event(client, admin_headers):
    res = create_event(client, admin_headers)

    assert res.status_code == 201
    body = res.json()
    assert body["id"]
    assert body["event_code"] == "CONC-001"
    assert body["category"] == "concert"
    assert body["seats_available"] == 100


def test_create_event_rejects_duplicate_code(client, admin_headers):
    create_event(client, admin_headers)
    res = create_event(client, admin_headers, name="Another Event")

    assert res.status_code == 400
    assert res.json()["detail"] == "Event code already exists"


def test_create_event_rejects_invalid_category(client, admin_headers):
    res = create_event(client, admin_headers, category="party")
    assert res.status_code == 422


def test_create_event_rejects_negative_price(client, admin_headers):
    res = create_event(client, admin_headers, ticket_price=-10)
    assert res.status_code == 422
