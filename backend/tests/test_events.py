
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


def test_list_events_requires_login(client):
    assert client.get(EVENTS_URL).status_code == 401


def test_list_shows_only_upcoming_events_sorted_by_date(
    client, admin_headers, user_headers
):
    create_event(
        client, admin_headers,
        event_code="LATER",
        date_time="2031-05-01T10:00:00"
    )
    create_event(
        client, admin_headers,
        event_code="SOONER",
        date_time="2030-02-01T10:00:00"
    )
    create_event(
        client, admin_headers,
        event_code="PAST",
        date_time="2020-01-01T10:00:00"
    )

    res = client.get(EVENTS_URL, headers=user_headers)

    assert res.status_code == 200
    assert [e["event_code"] for e in res.json()] == [
        "SOONER", "LATER"
    ]


def test_admin_can_update_event(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    res = client.put(
        f"{EVENTS_URL}/{event_id}",
        json={"name": "Updated Name", "ticket_price": 999},
        headers=admin_headers
    )

    assert res.status_code == 200
    assert res.json()["name"] == "Updated Name"
    assert res.json()["ticket_price"] == 999
    assert res.json()["event_code"] == "CONC-001"


def test_update_rejects_code_used_by_another_event(
    client, admin_headers
):
    create_event(client, admin_headers, event_code="TAKEN")
    event_id = create_event(
        client, admin_headers, event_code="MINE"
    ).json()["id"]

    res = client.put(
        f"{EVENTS_URL}/{event_id}",
        json={"event_code": "TAKEN"},
        headers=admin_headers
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Event code already exists"


def test_update_allows_keeping_same_code(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    res = client.put(
        f"{EVENTS_URL}/{event_id}",
        json={"event_code": "CONC-001"},
        headers=admin_headers
    )

    assert res.status_code == 200


def test_update_missing_event_returns_404(client, admin_headers):
    res = client.put(
        f"{EVENTS_URL}/999",
        json={"name": "X"},
        headers=admin_headers
    )

    assert res.status_code == 404


def test_non_admin_cannot_update_event(
    client, admin_headers, user_headers
):
    event_id = create_event(client, admin_headers).json()["id"]

    res = client.put(
        f"{EVENTS_URL}/{event_id}",
        json={"name": "Hack"},
        headers=user_headers
    )

    assert res.status_code == 403


def test_admin_can_delete_event(client, admin_headers):
    event_id = create_event(client, admin_headers).json()["id"]

    res = client.delete(
        f"{EVENTS_URL}/{event_id}",
        headers=admin_headers
    )

    assert res.status_code == 204
    assert client.get(
        EVENTS_URL, headers=admin_headers
    ).json() == []


def test_delete_missing_event_returns_404(client, admin_headers):
    res = client.delete(
        f"{EVENTS_URL}/999",
        headers=admin_headers
    )

    assert res.status_code == 404


def test_search_events_requires_login(client):
    res = client.get("/api/events/search?name=Sufi")
    assert res.status_code == 401


def test_search_events_by_name(client, admin_headers):
    create_event(client, admin_headers)
    create_event(
        client,
        admin_headers,
        event_code="CONF-001",
        name="Python Conference",
        category="conference"
    )

    res = client.get(
        "/api/events/search?name=Sufi",
        headers=admin_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["name"] == "Sufi Night Live"


def test_search_events_by_venue(client, admin_headers):
    create_event(client, admin_headers)
    create_event(
        client,
        admin_headers,
        event_code="CONF-001",
        name="Tech Conference",
        venue="Delhi Convention Centre",
        category="conference"
    )

    res = client.get(
        "/api/events/search?venue=Ahmedabad",
        headers=admin_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["venue"] == "Ahmedabad Arena"


def test_search_events_by_category(client, admin_headers):
    create_event(client, admin_headers)
    create_event(
        client,
        admin_headers,
        event_code="CONF-001",
        name="Tech Conference",
        category="conference"
    )

    res = client.get(
        "/api/events/search?category=conference",
        headers=admin_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["category"] == "conference"


def test_search_events_by_price_range(client, admin_headers):
    create_event(client, admin_headers)
    create_event(
        client,
        admin_headers,
        event_code="CONF-001",
        ticket_price=500,
        category="conference"
    )

    res = client.get(
        "/api/events/search?min_price=100&max_price=1000",
        headers=admin_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["ticket_price"] == 500


def test_search_events_by_date_range(client, admin_headers):
    create_event(client, admin_headers)
    create_event(
        client,
        admin_headers,
        event_code="CONF-001",
        date_time="2030-06-15T18:00:00",
        category="conference"
    )

    res = client.get(
        "/api/events/search?start_date=2030-06-01T00:00:00&end_date=2030-06-30T23:59:59",
        headers=admin_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["event_code"] == "CONF-001"


# Add Seats tests


def test_admin_can_add_seats(client, admin_headers):
    event = create_event(client, admin_headers).json()

    res = client.post(
        f"{EVENTS_URL}/{event['id']}/add-seats",
        json={"seats": 50},
        headers=admin_headers
    )

    assert res.status_code == 200
    assert res.json()["seats_available"] == event["seats_available"] + 50


def test_regular_user_cannot_add_seats(
    client, admin_headers, user_headers
):
    event = create_event(client, admin_headers).json()

    res = client.post(
        f"{EVENTS_URL}/{event['id']}/add-seats",
        json={"seats": 50},
        headers=user_headers
    )

    assert res.status_code == 403


def test_unauthenticated_user_cannot_add_seats(
    client, admin_headers
):
    event = create_event(client, admin_headers).json()

    res = client.post(
        f"{EVENTS_URL}/{event['id']}/add-seats",
        json={"seats": 50}
    )

    assert res.status_code == 401


def test_admin_cannot_add_zero_seats(client, admin_headers):
    event = create_event(client, admin_headers).json()

    res = client.post(
        f"{EVENTS_URL}/{event['id']}/add-seats",
        json={"seats": 0},
        headers=admin_headers
    )

    assert res.status_code == 422


def test_add_seats_returns_404_for_missing_event(
    client, admin_headers
):
    res = client.post(
        f"{EVENTS_URL}/9999/add-seats",
        json={"seats": 50},
        headers=admin_headers
    )

    assert res.status_code == 404
