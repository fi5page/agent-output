from agent_output import parse
schema = {"type": "object", "properties": {"task": {"type": "string"}, "priority": {"type": "integer", "minimum": 1, "maximum": 5}}, "required": ["task", "priority"], "additionalProperties": False}
print(parse('{"task": "review PR", "priority": 2}', schema=schema))
