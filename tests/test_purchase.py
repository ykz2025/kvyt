from helpers import free_seat, new_customer, seat_state


def test_purchase_single_seat():
    """Verify full isolated single-seat purchase lifecycle and seat state transition."""
    with new_customer() as client:
        session_id, seat = free_seat(client)

        r_hold = client.post(
            "/bookings",
            json={"session_id": session_id, "seat_ids": [seat["id"]]},
        )
        assert r_hold.status_code == 201, r_hold.text
        booking = r_hold.json()

        try:
            assert booking["status"] == "HELD"
            assert booking["total_uah"] == seat["price_uah"], (
                f"trace_id: {r_hold.headers.get('X-Trace-Id')}"
            )

            r_confirm = client.post(f"/bookings/{booking['id']}/confirm")
            assert r_confirm.status_code == 200, r_confirm.text
            assert r_confirm.json()["status"] == "CONFIRMED"

            r_bookings = client.get("/bookings")
            assert r_bookings.status_code == 200, r_bookings.text
            assert booking["id"] in [b["id"] for b in r_bookings.json()]
            assert seat_state(client, session_id, seat["id"]) == "sold"
        finally:
            client.post(f"/bookings/{booking['id']}/cancel")
