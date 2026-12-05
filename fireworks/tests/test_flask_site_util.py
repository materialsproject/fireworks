from __future__ import annotations

import datetime as dt
import json

import pytest
from bson.objectid import ObjectId
from flask import Flask

from fireworks.flask_site.util import jsonify


def test_jsonify_serializes_objectid_and_dates() -> None:
    app = Flask(__name__)
    oid = ObjectId("507f1f77bcf86cd799439011")
    created_dt = dt.datetime(2025, 1, 2, 3, 4, 5)
    created_date = dt.date(2025, 1, 2)

    with app.app_context():
        resp = jsonify({"_id": oid, "nested": {"ref": oid}, "dt": created_dt, "date": created_date})

    assert resp.mimetype == "application/json"
    payload = json.loads(resp.get_data(as_text=True))
    assert payload == {
        "_id": str(oid),
        "nested": {"ref": str(oid)},
        "dt": "2025-01-02T03:04:05",
        "date": "2025-01-02",
    }


def test_jsonify_kwargs_and_prettyprint() -> None:
    app = Flask(__name__)
    app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True
    oid = ObjectId("507f1f77bcf86cd799439012")

    with app.app_context():
        resp = jsonify(fw_id=445, oid=oid)

    body = resp.get_data(as_text=True)
    assert "\n  " in body
    assert json.loads(body) == {"fw_id": 445, "oid": str(oid)}


def test_jsonify_rejects_unserializable_and_mixed_args() -> None:
    app = Flask(__name__)

    with app.app_context():
        with pytest.raises(TypeError, match="not JSON serializable"):
            jsonify({"bad": object()})

        with pytest.raises(TypeError, match="both args and kwargs"):
            jsonify({"a": 1}, b=2)
