"""JSON Schema validation."""
from __future__ import annotations
from typing import Any
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from .exceptions import ValidationError as AgentValidationError

def validate(data: Any, schema: dict):
    """Validate data against a JSON Schema; return data or raise ValidationError."""
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise ValueError(f"Invalid JSON Schema: {exc.message}") from exc
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
    if errors:
        details = []
        for error in errors:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            details.append({"field": path, "message": error.message, "validator": error.validator})
        summary = "; ".join(f"{item['field']}: {item['message']}" for item in details)
        raise AgentValidationError(f"JSON Schema validation failed: {summary}", errors=details)
    return data
