from datetime import date, timedelta

from fastapi.testclient import TestClient

import main
from main import app, current_streak

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


# --- streak -----------------------------------------------------------------

TODAY = date(2026, 9, 22)


def iso(offset_days: int = 0) -> str:
    return (TODAY - timedelta(days=offset_days)).isoformat()


def test_current_streak_counts_run_ending_today():
    assert current_streak({iso(0), iso(1), iso(2)}, TODAY) == 3


def test_current_streak_stops_at_first_gap():
    # today, yesterday, then a gap, then 3 days ago: only the first two count
    assert current_streak({iso(0), iso(1), iso(3)}, TODAY) == 2


def test_current_streak_zero_when_no_checkin_today():
    # yesterday alone does not keep the streak alive once today has no check-in
    assert current_streak({iso(1), iso(2)}, TODAY) == 0


def test_current_streak_zero_with_no_checkins():
    assert current_streak(set(), TODAY) == 0


def test_streak_endpoint_counts_todays_run(monkeypatch):
    # Freeze the server's "today" so the test cannot flip across midnight.
    fixed = date(2026, 9, 22)

    class FixedDate(date):
        @classmethod
        def today(cls):
            return fixed

    monkeypatch.setattr(main, "date", FixedDate)
    hid = client.post("/habits", json={"name": "Meditate"}).json()["id"]
    today = fixed
    for offset in (0, 1):
        day = (today - timedelta(days=offset)).isoformat()
        assert (
            client.post(f"/habits/{hid}/checkin", json={"day": day}).status_code == 200
        )
    r = client.get(f"/habits/{hid}/streak")
    assert r.status_code == 200
    assert r.json() == {"habit_id": hid, "streak": 2}


def test_streak_endpoint_zero_for_new_habit():
    hid = client.post("/habits", json={"name": "Journal"}).json()["id"]
    r = client.get(f"/habits/{hid}/streak")
    assert r.status_code == 200
    assert r.json()["streak"] == 0


def test_streak_endpoint_ignores_duplicate_checkins_same_day():
    hid = client.post("/habits", json={"name": "Water"}).json()["id"]
    today = date.today().isoformat()
    for _ in range(2):
        r = client.post(f"/habits/{hid}/checkin", json={"day": today})
        assert r.status_code == 200
    assert client.get(f"/habits/{hid}/streak").json()["streak"] == 1


def test_streak_unknown_habit_404():
    r = client.get("/habits/99999/streak")
    assert r.status_code == 404
    assert r.json()["detail"] == "unknown habit"
