"""Helpers to translate between public string ids and MongoDB ObjectIds."""

from bson import ObjectId
from bson.errors import InvalidId


def to_object_id(value: str) -> ObjectId | None:
    """Return an ObjectId, or ``None`` when the string is not a valid id."""
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None
