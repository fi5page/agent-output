import pytest
from agent_output import RepairError, repair_json

def test_repair_trailing_comma():
    assert repair_json('{"name": "Ada", "skills": ["Python",],}') == {"name": "Ada", "skills": ["Python"]}

def test_repair_missing_closing_brackets():
    assert repair_json('{"items": [1, 2') == {"items": [1, 2]}

def test_repair_fenced_json():
    assert repair_json('```json\n{"ok": true,}\n```') == {"ok": True}

def test_repair_does_not_invent_values():
    with pytest.raises(RepairError): repair_json('{"name": }')
