"""JSON extraction and Pydantic parsing helpers."""
from __future__ import annotations
import json
import re
from typing import Any, TypeVar
from pydantic import BaseModel, ValidationError as PydanticValidationError
from .exceptions import ParseError, ValidationError as AgentValidationError
from .validator import validate

T = TypeVar("T", bound=BaseModel)

def _candidate_strings(text: str):
    """Yield likely JSON candidates, preferring fenced JSON blocks."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    fenced = re.findall(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.IGNORECASE | re.DOTALL)
    for candidate in fenced:
        if candidate.strip():
            yield candidate.strip()
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char not in "[{":
            continue
        try:
            _, end = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        yield text[index:index + end]

def parse_json(text: str) -> Any:
    """Extract and parse the first valid JSON value from text."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    stripped = text.strip()
    if not stripped:
        raise ParseError("Input is empty.")
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass
    seen = set()
    for candidate in _candidate_strings(text):
        if candidate in seen:
            continue
        seen.add(candidate)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            continue
    raise ParseError("No valid JSON value could be extracted from the response.")

def parse(text: str, model: type[T] | None = None, schema: dict | None = None):
    """Parse JSON and optionally validate it against a Pydantic model or schema."""
    if model is not None and schema is not None:
        raise ValueError("Pass either model or schema, not both.")
    data = parse_json(text)
    if model is not None:
        try:
            return model.model_validate(data)
        except PydanticValidationError as exc:
            raise AgentValidationError("Output does not match the Pydantic model.", errors=exc.errors(include_url=False)) from exc
    if schema is not None:
        return validate(data, schema=schema)
    return data
