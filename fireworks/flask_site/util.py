import datetime
import json

from bson.objectid import ObjectId
from flask.globals import current_app


class MongoJsonEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.isoformat()
        if isinstance(obj, ObjectId):
            return str(obj)
        return json.JSONEncoder.default(self, obj)


def jsonify(*args, **kwargs):
    """Return a JSON Flask response serialized with MongoJsonEncoder.

    Uses ``json.dumps`` directly rather than ``flask.json.dumps`` because
    Flask >= 2.2 injects its own ``default`` handler via ``DefaultJSONProvider``,
    which overrides ``MongoJsonEncoder.default``.
    """
    indent = None
    separators = (",", ":")
    if current_app.config.get("JSONIFY_PRETTYPRINT_REGULAR") or current_app.debug:
        indent = 2
        separators = (", ", ": ")

    if args and kwargs:
        raise TypeError("jsonify() behavior undefined when passed both args and kwargs")
    # single args are passed directly to dumps()
    data = args[0] if len(args) == 1 else args or kwargs

    mimetype = current_app.config.get("JSONIFY_MIMETYPE") or getattr(
        getattr(current_app, "json", None), "mimetype", "application/json"
    )
    return current_app.response_class(
        json.dumps(data, indent=indent, separators=separators, cls=MongoJsonEncoder) + "\n",
        mimetype=mimetype,
    )
