from helpers import free_seat, new_customer


def test_booking_conflict():
    """Verify second customer cannot hold a seat already held by another customer."""
    with new_customer() as client1, new_customer() as client2:
        session_id, seat = free_seat(client1)

        r1 = client1.post(
            "/bookings",
            json={"session_id": session_id, "seat_ids": [seat["id"]]},
        )
        assert r1.status_code == 201, r1.text
        booking1 = r1.json()

        try:
            r2 = client2.post(
                "/bookings",
                json={"session_id": session_id, "seat_ids": [seat["id"]]},
            )
            assert r2.status_code == 409, r2.text
            assert r2.json()["error"]["code"] == "seat_already_held"
        finally:
            client1.post(f"/bookings/{booking1['id']}/cancel")
