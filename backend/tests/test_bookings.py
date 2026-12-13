
from datetime import timedelta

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


# TICKET BOOKING TESTS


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
    create_test_event(client, admin_headers)

    client.post(
        f"{EVENTS_URL}/1/book",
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
        f"{EVENTS_URL}/{event['id']}/book",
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
        f"{EVENTS_URL}/{event['id']}/book",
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
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Cannot book a past event"


# MY BOOKINGS TESTS


def test_my_bookings_requires_login(client):
    res = client.get("/api/bookings/me")

    assert res.status_code == 401


def test_user_can_view_own_bookings(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    res = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["tickets"] == 2
    assert res.json()[0]["total_price"] == 2000


# BOOKING CANCELLATION TESTS


def test_cancel_booking_requires_login(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    booking = client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    ).json()

    res = client.post(
        f"/api/bookings/{booking['id']}/cancel"
    )

    assert res.status_code == 401


def test_user_can_cancel_own_booking(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    booking = client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    ).json()

    res = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers
    )

    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"


def test_cancellation_restores_available_seats(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    booking = client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers
    ).json()

    client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers
    )

    events = client.get(
        EVENTS_URL,
        headers=user_headers
    ).json()

    assert events[0]["seats_available"] == 50


def test_user_cannot_cancel_booking_twice(
    client, admin_headers, user_headers
):
    event = create_test_event(client, admin_headers).json()

    booking = client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    ).json()

    client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers
    )

    res = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers
    )

    assert res.status_code == 400


def test_user_cannot_cancel_booking_after_event_starts(
    client, db, admin_headers, user_headers
):
    from app.models.event import Event

    event = create_test_event(
        client,
        admin_headers,
        date_time=(utc_now() + timedelta(days=1)).isoformat()
    ).json()

    booking = client.post(
        f"{EVENTS_URL}/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    ).json()

    saved_event = db.get(Event, event["id"])
    saved_event.date_time = utc_now() - timedelta(minutes=1)
    db.commit()

    res = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers
    )

    assert res.status_code == 400
