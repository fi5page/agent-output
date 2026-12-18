# AgentOutput

**Lightweight structured output parsing, validation, and repair for LLM applications.**

AgentOutput is a small, provider-agnostic Python library for extracting JSON from LLM responses and validating it with Pydantic or JSON Schema.

## Features

- Extract JSON from plain text and Markdown code fences
- Validate outputs with Pydantic v2
- Validate outputs with JSON Schema (Draft 2020-12)
- Structured validation errors
- Conservative local JSON syntax repair
- No model-provider dependency
- No server, database, or external service required

## Installation

```bash
pip install agent-output
```

For local development:

```bash
git clone https://github.com/fi5page/agent-output.git
cd agent-output
python -m pip install -e ".[dev]"
pytest
```

## Quick start

```python
from agent_output import parse_json

response = '''\nHere is the result:\n```json\n{"name": "Ada", "skills": ["Python", "AI"]}\n```\n'''
data = parse_json(response)
print(data["name"])  # Ada
```

## Validate with Pydantic

```python
from pydantic import BaseModel, Field
from agent_output import parse

class Product(BaseModel):
    name: str
    price: float = Field(gt=0)
    tags: list[str]

result = parse(
    '{"name": "Keyboard", "price": 79.9, "tags": ["usb", "mechanical"]}',
    model=Product,
)
print(result.name)
```

## Validate with JSON Schema

```python
from agent_output import parse

schema = {
    "type": "object",
    "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
    "required": ["name", "age"],
    "additionalProperties": False,
}
data = parse('{"name": "Ada", "age": 36}', schema=schema)
```

## Conservative JSON repair

```python
from agent_output import repair_json

data = repair_json('{"name": "Ada", "skills": ["Python",],}')
```

Repair only removes trailing commas and appends missing closing brackets when safe. It does **not** invent values or correct semantic/type errors. Unsafe or ambiguous input raises `RepairError`.

## API

| Function | Description |
|---|---|
| `parse_json(text)` | Extract and parse a JSON value |
| `parse(text, model=...)` | Parse and validate using a Pydantic model |
| `parse(text, schema=...)` | Parse and validate using JSON Schema |
| `validate(data, schema)` | Validate an existing Python value |
| `repair_json(text)` | Apply conservative syntax repair |

## Error handling

```python
from agent_output import parse, ParseError, ValidationError

try:
    result = parse(response, model=Product)
except ParseError as exc:
    print("Could not parse JSON:", exc)
except ValidationError as exc:
    print("Schema mismatch:", exc.errors)
```

## Security and limitations

- AgentOutput does not call an LLM or send data over the network.
- Avoid logging or exposing secrets contained in model responses.
- Parsing selects the first valid JSON value it finds. Disambiguate multiple objects upstream.
- JSON parsing is not a substitute for business-rule validation or authorization checks.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).
