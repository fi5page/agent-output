from agent_output import parse_json
response = 'Here is the result:\n```json\n{"name": "Ada", "skills": ["Python", "AI"]}\n```'
print(parse_json(response))
