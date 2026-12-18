import pytest
from agent_output import ValidationError, parse, validate
SCHEMA = {"type": "object", "properties": {"name": {"type": "string"}, "age": {"type": "integer"}}, "required": ["name", "age"], "additionalProperties": False}

def test_validate_success():
    data = {"name": "Ada", "age": 36}
    assert validate(data, SCHEMA) == data

def test_validate_failure_has_structured_errors():
    with pytest.raises(ValidationError) as exc: validate({"name": "Ada", "age": "36"}, SCHEMA)
    assert exc.value.errors and any(item["field"] == "age" for item in exc.value.errors)

def test_parse_with_schema():
    assert parse('{"name": "Ada", "age": 36}', schema=SCHEMA)["age"] == 36
