import requests
import inspect
from src.pipeline import transform, load
from test.test_cleaning import make

def test_load_is_idempotent(tmp_path):
    good, _ = transform(make())
    db = tmp_path / "test.db"
    assert load(good, db) == 1
    assert load(good, db) == 1

def test_retry_recovers(monkeypatch):
    monkeypatch.setattr(inspect.time, "sleep", lambda x: None)
    calls = []

    def fake_post():
        calls.append(1)
        if len(calls) < 3:
            raise requests.connectionError("boom")
        return "ok"
    assert inspect.retry(fake_post, attempts=4, base_delay=1) == "ok"
    assert len(calls) == 3