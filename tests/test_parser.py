import pytest
from pydantic import BaseModel
from agent_output import ParseError, ValidationError, parse, parse_json

def test_parse_plain_json():
    assert parse_json('{"x": 1}') == {"x": 1}

def test_parse_fenced_json():
    assert parse_json('Result:\n```json\n{"x": 1}\n```\nDone.') == {"x": 1}

def test_parse_json_embedded_in_prose():
    assert parse_json('Here: {"x": {"y": 2}} thanks') == {"x": {"y": 2}}

def test_parse_invalid_raises():
    with pytest.raises(ParseError): parse_json("nothing useful")

def test_parse_with_pydantic():
    class Item(BaseModel):
        name: str
        count: int
    item = parse('{"name": "pen", "count": 3}', model=Item)
    assert isinstance(item, Item) and item.count == 3

def test_pydantic_validation_error_is_wrapped():
    class Item(BaseModel):
        count: int
    with pytest.raises(ValidationError) as exc: parse('{"count": "not-an-int"}', model=Item)
    assert exc.value.errors
