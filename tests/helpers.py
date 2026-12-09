import uuid

import httpx

BASE_URL = "http://localhost:8080/api/v1"


def new_customer() -> httpx.Client:
    """Register a unique customer and return an authenticated HTTPX client."""
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"
    password = "Passw0rd!"
    reg = httpx.post(
        f"{BASE_URL}/auth/register",
        json={"email": email, "password": password, "full_name": "Тест Покупець"},
    )
    assert reg.status_code == 201, f"Failed to register user: {reg.status_code} {reg.text}"

    login = httpx.post(
        f"{BASE_URL}/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200, f"Failed to log in: {login.status_code} {login.text}"

    token = login.json()["access_token"]
    return httpx.Client(
        base_url=BASE_URL,
        headers={"Authorization": f"Bearer {token}"},
    )


def free_seat(client: httpx.Client) -> tuple[str, dict]:
    """Find the first available seat on a bookable session."""
    events_resp = client.get("/events")
    assert events_resp.status_code == 200, events_resp.text
    for event in events_resp.json()["items"]:
        sessions_resp = client.get(f"/events/{event['id']}/sessions")
        assert sessions_resp.status_code == 200, sessions_resp.text
        for session in sessions_resp.json():
            seats_resp = client.get(f"/sessions/{session['id']}/seats")
            assert seats_resp.status_code == 200, seats_resp.text
            for seat in seats_resp.json()["seats"]:
                if seat["state"] == "available":
                    return session["id"], seat
    raise AssertionError("No available seats found in KVYT")


def seat_state(client: httpx.Client, session_id: str, seat_id: str) -> str:
    """Return current seat state for a given session and seat ID."""
    seats_resp = client.get(f"/sessions/{session_id}/seats")
    assert seats_resp.status_code == 200, seats_resp.text
    seats = seats_resp.json()["seats"]
    return next(place for place in seats if place["id"] == seat_id)["state"]
