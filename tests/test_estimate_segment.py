"""estimate_app must calibrate against the chart the rank was observed in.

Regression: the app's store category (e.g. "Music & Audio") was used to look up
the calibration segment instead of the chart category (e.g. "all"), so any app
ranked in a chart outside its own store category came back ``no_anchor``.
"""
from appscope.db import Database
from appscope.estimate import estimate_app


def _db(tmp_path):
    db = Database(tmp_path / "t.db")
    db.bootstrap()
    db.upsert_app({
        "app_id": "com.example.music",
        "platform": "android",
        "name": "Example Music",
        "category": "Music & Audio",  # store category: no calibration segment
        "country": "us",
        "price_usd": 0.0,
        "is_free": 1,
        "captured_on": "2026-12-04",
    })
    db.insert_rank({
        "app_id": "com.example.music",
        "country": "us",
        "list_type": "top-free",
        "category": "all",  # observed in the overall chart
        "rank": 14,
        "captured_on": "2026-12-04",
    })
    db.upsert_calibration({
        "platform": "android",
        "list_type": "top-free",
        "category": "all",
        "country": "us",
        "shape_a": 0.95,
        "scale_b": 36_000_000.0,
        "n_anchors": 50,
        "updated_on": "2026-12-04",
    })
    return db


def test_uses_chart_category_not_store_category(tmp_path):
    out = estimate_app(_db(tmp_path), "com.example.music", country="us")
    assert "no_anchor" not in out["flags"]
    assert out["value"] is not None
    assert out["confidence"] == "MEDIUM"  # never HIGH (P2)
