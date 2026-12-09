from helpers import free_seat, new_customer


def test_cannot_confirm_booking_twice():
    """Verify confirming an already CONFIRMED booking returns 409 invalid_booking_status."""
    with new_customer() as client:
        session_id, seat = free_seat(client)

        r_hold = client.post(
            "/bookings",
            json={"session_id": session_id, "seat_ids": [seat["id"]]},
        )
        assert r_hold.status_code == 201, r_hold.text
        booking = r_hold.json()

        try:
            r1 = client.post(f"/bookings/{booking['id']}/confirm")
            assert r1.status_code == 200, r1.text
            assert r1.json()["status"] == "CONFIRMED"

            r2 = client.post(f"/bookings/{booking['id']}/confirm")
            assert r2.status_code == 409, r2.text
            assert r2.json()["error"]["code"] == "invalid_booking_status"
        finally:
            client.post(f"/bookings/{booking['id']}/cancel")
