"""Conservative, local JSON syntax repair."""
from __future__ import annotations

import json
import re

from .exceptions import RepairError
from .parser import parse_json


def _strip_trailing_commas(text: str) -> str:
    out: list[str] = []
    in_string = False
    escaped = False
    i = 0
    while i < len(text):
        ch = text[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == ",":
            j = i + 1
            while j < len(text) and text[j].isspace():
                j += 1
            if j < len(text) and text[j] in "}]":
                i += 1
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def _close_unclosed_containers(text: str) -> str:
    stack: list[str] = []
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            stack.append("}")
        elif ch == "[":
            stack.append("]")
        elif ch in "}]":
            if not stack or stack[-1] != ch:
                raise RepairError("Cannot safely repair mismatched JSON brackets.")
            stack.pop()
    if in_string:
        raise RepairError("Cannot safely repair an unterminated JSON string.")
    return text + "".join(reversed(stack))


def repair_json(text: str):
    """Try conservative syntax repairs; never invent missing field values."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    try:
        return parse_json(text)
    except Exception:
        pass

    fenced = re.findall(
        r"```(?:json)?\s*(.*?)\s*```",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    for candidate in fenced + [text]:
        candidate = candidate.strip()
        for start, char in enumerate(candidate):
            if char not in "[{":
                continue
            repaired = _strip_trailing_commas(candidate[start:])
            try:
                repaired = _close_unclosed_containers(repaired)
                return json.loads(repaired)
            except (json.JSONDecodeError, RepairError):
                continue
    raise RepairError(
        "Could not safely repair JSON. No values were invented; inspect the original response."
    )
