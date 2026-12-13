
from datetime import datetime, timedelta

from app.core.clock import utc_now


EVENTS_URL = "/api/events"


def create_test_event(client, admin_headers, **overrides):
    event_data = {
        "event_code": "BOOK-001",
        "name": "Music Night",
        "venue": "Ahmedabad Arena",
        "category": "concert",
        "date_time": (utc_now() + timedelta(days=30)).isoformat(),
        "ticket_price": 1000,
        "seats_available": 50,
    }

    event_data.update(overrides)

    return client.post(
        EVENTS_URL,
        json=event_data,
        headers=admin_headers
    )


def test_booking_requires_login(client, admin_headers):
    event = create_test_event(client, admin_headers).json()

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2}
    )

    assert res.status_code == 401


def test_user_can_book_tickets(client, admin_headers, user_headers):
    event = create_test_event(client, admin_headers).json()

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert res.status_code == 201
    assert res.json()["tickets"] == 2
    assert res.json()["total_price"] == 2000
    assert res.json()["status"] == "confirmed"


def test_booking_decreases_available_seats(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers
    )

    events = client.get(
        EVENTS_URL,
        headers=user_headers
    ).json()

    assert events[0]["seats_available"] == 47


def test_booking_rejects_zero_tickets(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 0},
        headers=user_headers
    )

    assert res.status_code == 422


def test_booking_rejects_more_tickets_than_available(
    client, admin_headers, user_headers
):
    event = create_test_event(
        client, admin_headers, seats_available=2
    ).json()

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Not enough seats available"

    events = client.get(
        EVENTS_URL,
        headers=user_headers
    ).json()

    assert events[0]["seats_available"] == 2


def test_booking_rejects_past_events(
    client, admin_headers, user_headers
):
    event = create_test_event(
        client,
        admin_headers,
        date_time=(utc_now() - timedelta(days=1)).isoformat()
    ).json()

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Cannot book a past event"
