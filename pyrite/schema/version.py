"""Strict reading of an entry's schema version."""

from collections.abc import Mapping
from typing import Any

from ..exceptions import ValidationError


def read_schema_version(frontmatter: Mapping[str, Any]) -> int:
    """Read a version without coercion; missing means version zero."""
    version = frontmatter.get("_schema_version", 0)
    if isinstance(version, bool) or not isinstance(version, int):
        raise ValidationError(f"invalid _schema_version: {version!r}")
    return version
